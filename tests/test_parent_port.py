from dataclasses import replace
import pytest
from iadev import parent_port as p

def test_scope(monkeypatch):
    req=p.ContextRequest("tenant","actor","org/repo","a"*40,"corr","runtime")
    class Authority:
        sources=None
        def authorized_sources(self,request):
            return self.sources
    auth=Authority()
    monkeypatch.setattr(p,"engineering_context",lambda *a: {"fixture":True})
    with pytest.raises(PermissionError):
        p.retrieve(req,auth)
    auth.sources=p.BoundSources("other",req.repository,req.revision,None,{})
    with pytest.raises(PermissionError):
        p.retrieve(req,auth)
    auth.sources=replace(auth.sources,tenant_id="tenant")
    assert p.retrieve(req,auth)["correlation_id"]=="corr"
    with pytest.raises(ValueError):
        p.retrieve(replace(req,revision="HEAD"),auth)
