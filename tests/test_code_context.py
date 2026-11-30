import json
import pytest
from iadev.code_symbols import extract_python
from iadev.code_graph import build_graph
from iadev.code_context import technical_context

def test_context():
    rev="a"*40
    report=extract_python("worker.py",rev,b"class Worker:\n    def run(self): pass")
    graph=build_graph(rev,[report])
    result=technical_context(graph,rev,"run",1024)
    assert result["state"]=="matched"
    assert result["evidence"][0]["name"]=="Worker.run"
    assert result["evidence"][0]["source_sha256"]==report["source_sha256"]
    assert len(json.dumps(result,separators=(",",":")).encode())<=1024
    assert technical_context(graph,rev,"unrelated")["state"]=="no_match"
    with pytest.raises(ValueError):
        technical_context(graph,"b"*40,"run")

def test_budget():
    rev="a"*40
    report=extract_python("worker.py",rev,("\n".join(f"def run_{i}(): pass" for i in range(100))).encode())
    result=technical_context(build_graph(rev,[report]),rev,"run",1024)
    assert result["truncated"]
    assert len(json.dumps(result,separators=(",",":")).encode())<=1024
