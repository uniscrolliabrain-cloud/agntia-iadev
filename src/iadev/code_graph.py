"""Static navigation graph; candidate resolution is not runtime dependency proof."""
import posixpath
import re

def build_graph(revision: str, reports: list[dict]) -> dict:
    if not re.fullmatch(r"[a-f0-9]{40}", revision) or len(reports)>10000:
        raise ValueError("Invalid graph scope")
    by_path = {}
    for report in reports:
        path = report["path"]
        if (report["revision"] != revision or path in by_path or
            not re.fullmatch(r"[a-f0-9]{64}", report["source_sha256"]) or
            not path or "\\" in path or any(p in {"", ".", ".."} for p in path.split("/"))):
            raise ValueError("Invalid report binding")
        by_path[path] = report
    nodes, edges, unresolved = [], [], []
    def add_edge(edge):
        if len(edges)+len(unresolved)>=100000:
            raise ValueError("Graph edge limit")
        edges.append(edge)
    for path, report in sorted(by_path.items()):
        nodes.append({"id":path,"kind":"file","state":report["state"],"source_sha256":report["source_sha256"]})
        if report["state"]!="complete":
            continue
        for i,symbol in enumerate(report["symbols"]):
            if len(nodes)>=100000:
                raise ValueError("Graph node limit")
            ident=f"{path}#{i}"
            nodes.append({"id":ident,"kind":"symbol","name":symbol["name"],"symbol_kind":symbol["kind"],
                          "path":path,"line_start":symbol["line_start"],"line_end":symbol["line_end"]})
            add_edge({"from":path,"to":ident,"kind":"contains"})
        for imp in report["imports"]:
            module=imp["module"]
            candidates=[]
            if path.endswith(".py") and imp.get("level",0)>0:
                base=posixpath.dirname(path)
                for _ in range(imp["level"]-1):
                    base=posixpath.dirname(base) if base else ".."
                stem=posixpath.join(base,module.replace(".","/"))
                if not module and imp.get("name"):
                    stem=posixpath.join(base,imp["name"])
                candidates=[stem+".py",posixpath.join(stem,"__init__.py")]
            elif not path.endswith(".py") and module.startswith(("./","../")):
                stem=posixpath.normpath(posixpath.join(posixpath.dirname(path),module))
                candidates=[stem]+[stem+ext for ext in (".ts",".tsx",".js",".jsx",".mts",".cts")]+[posixpath.join(stem,"index"+ext) for ext in (".ts",".tsx",".js",".jsx")]
            matches=sorted(set(candidates).intersection(by_path))
            evidence={"from":path,"module":module,"line_start":imp["line_start"],"line_end":imp["line_end"]}
            if len(matches)==1:
                add_edge({**evidence,"to":matches[0],"kind":"import_candidate"})
            else:
                if len(edges)+len(unresolved)>=100000:
                    raise ValueError("Graph edge limit")
                unresolved.append({**evidence,"state":"ambiguous" if matches else "unresolved","candidates":matches})
    return {"revision":revision,"nodes":nodes,"edges":edges,"unresolved":unresolved}
