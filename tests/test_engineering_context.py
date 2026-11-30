import json
from types import SimpleNamespace
from iadev import engineering_context as ec

def test_documentary_attribution(monkeypatch):
    def hit(role, digest):
        return SimpleNamespace(to_dict=lambda: {"id":role,"path":"export.md","source_sha256":digest,"role":role,"line_start":1,"line_end":2,"text":"Historical recommendation"})
    monkeypatch.setattr(ec,"search",lambda *a,**kw:[hit("assistant","a"*64),hit("user","")])
    graph={"revision":"b"*40,"nodes":[],"edges":[]}
    result=ec.engineering_context(None,graph,"b"*40,"runtime",4096)
    assert result["technical"]["state"]=="no_match"
    assert result["documentary"][0]["role"]=="assistant"
    assert result["documentary"][0]["kind"]=="historical_excerpt"
    assert result["documentary_omitted"]==1
    assert len(json.dumps(result,separators=(",",":")).encode())<=4096
