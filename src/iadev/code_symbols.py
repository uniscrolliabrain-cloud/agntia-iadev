"""Static Python extraction; never imports or executes analyzed code."""
import ast
import hashlib
import re
from pathlib import PurePosixPath

MAX_SOURCE_BYTES = 262144
MAX_NODES = 20000

def extract_python(path: str, revision: str, raw: bytes) -> dict:
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Exact revision required")
    if not path or path.startswith("/") or any(p in {"", ".", ".."} for p in path.split("/")) or "\\" in path:
        raise ValueError("Invalid source path")
    if PurePosixPath(path).suffix != ".py" or len(raw) > MAX_SOURCE_BYTES:
        raise ValueError("Unsupported source")
    digest = hashlib.sha256(raw).hexdigest()
    result = {"revision": revision, "path": path, "source_sha256": digest,
              "symbols": [], "imports": [], "state": "complete"}
    try:
        tree = ast.parse(raw)
        if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
            result["state"] = "limit"
            return result
    except (SyntaxError, UnicodeError, RecursionError, ValueError):
        result["state"] = "parse_failed"
        return result

    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.scope = []
        def evidence(self, node):
            return {"line_start": node.lineno, "line_end": node.end_lineno or node.lineno}
        def definition(self, node, kind):
            name = ".".join([*self.scope, node.name])
            result["symbols"].append({"name": name, "kind": kind, **self.evidence(node)})
            self.scope.append(node.name)
            try:
                self.generic_visit(node)
            finally:
                self.scope.pop()
        def visit_ClassDef(self, node):
            self.definition(node, "class")
        def visit_FunctionDef(self, node):
            self.definition(node, "function")
        def visit_AsyncFunctionDef(self, node):
            self.definition(node, "async_function")
        def visit_Import(self, node):
            for alias in node.names:
                result["imports"].append({"module": alias.name, "name": None,
                    "alias": alias.asname, "level": 0, "scope": ".".join(self.scope), **self.evidence(node)})
        def visit_ImportFrom(self, node):
            for alias in node.names:
                result["imports"].append({"module": node.module or "", "name": alias.name,
                    "alias": alias.asname, "level": node.level, "scope": ".".join(self.scope), **self.evidence(node)})
    try:
        Visitor().visit(tree)
    except RecursionError:
        result.update(state="limit", symbols=[], imports=[])
    return result
