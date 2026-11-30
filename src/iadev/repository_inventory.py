"""Read-only inventory of a trusted local Git object database."""
import re
import subprocess
from pathlib import Path, PurePosixPath

LANGUAGES = {".py":"Python", ".ts":"TypeScript", ".tsx":"TypeScript",
             ".js":"JavaScript", ".jsx":"JavaScript", ".go":"Go",
             ".rs":"Rust", ".java":"Java", ".sql":"SQL", ".md":"Markdown"}
MANIFESTS = {"package.json", "pyproject.toml", "Cargo.toml", "go.mod",
             "pnpm-workspace.yaml", "Dockerfile", "tsconfig.json"}
DENIED = {".git", ".env", "secrets", "credentials", "node_modules", ".ssh"}

def inventory(root: Path, revision: str, limit: int = 10000) -> dict:
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Exact commit SHA required")
    if not 1 <= limit <= 10000:
        raise ValueError("Invalid inventory limit")
    root = root.resolve(strict=True)
    env = {"PATH":"/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM":"1",
           "GIT_CONFIG_GLOBAL":"/dev/null", "GIT_TERMINAL_PROMPT":"0",
           "GIT_NO_REPLACE_OBJECTS":"1", "GIT_OPTIONAL_LOCKS":"0"}
    def git(*args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(root), *args],
                                       env=env, timeout=30, stderr=subprocess.DEVNULL)
    if git("cat-file", "-t", revision).strip() != b"commit":
        raise ValueError("Not a commit")
    files = []
    omitted = 0
    with subprocess.Popen(["/usr/bin/git","-C",str(root),"ls-tree","-r","-z","--full-tree",revision],
                          env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            # Bound total tree output before decoding; no blob content is read.
            raw = proc.stdout.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError("Tree output limit")
            if proc.wait(timeout=30) != 0:
                raise ValueError("Tree read failed")
        finally:
            if proc.poll() is None:
                proc.kill()
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        try:
            path = name.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            omitted += 1
            continue
        parts = PurePosixPath(path).parts
        if (kind != "blob" or mode not in {"100644","100755"} or
            any(p.lower() in DENIED or p.lower().startswith(".env.") for p in parts) or
            any(ord(c) < 32 or ord(c) == 127 for c in path)):
            omitted += 1
            continue
        if len(files) >= limit:
            omitted += 1
            continue
        p = PurePosixPath(path)
        files.append({"path":path,"blob_oid":oid,"language":LANGUAGES.get(p.suffix.lower()),
                      "manifest":p.name in MANIFESTS})
    return {"revision":revision,"files":files,"omitted":omitted,
            "complete":omitted == 0}
