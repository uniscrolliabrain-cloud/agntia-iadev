import pytest
from iadev.code_graph import build_graph
from iadev.code_symbols import extract_python

def test_relative_python_graph():
    rev="a"*40
    a=extract_python("pkg/a.py",rev,b"from .b import run\nfrom .missing import x")
    b=extract_python("pkg/b.py",rev,b"def run(): pass")
    graph=build_graph(rev,[b,a])
    assert any(e["kind"]=="import_candidate" and e["to"]=="pkg/b.py" for e in graph["edges"])
    assert graph["unresolved"][0]["module"]=="missing"
    assert graph==build_graph(rev,[a,b])
    with pytest.raises(ValueError):
        build_graph("b"*40,[a,b])

def test_ambiguous_typescript():
    rev="a"*40
    def report(path,imports=()):
        return {"path":path,"revision":rev,"source_sha256":"b"*64,"state":"complete","symbols":[],"imports":list(imports)}
    a=report("a.ts",[{"module":"./b","line_start":1,"line_end":1}])
    graph=build_graph(rev,[a,report("b.ts"),report("b.js")])
    assert graph["unresolved"][0]["state"]=="ambiguous"
    assert not graph["edges"]
