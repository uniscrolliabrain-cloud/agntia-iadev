"""In-process port for a trusted parent adapter; not a public authorization endpoint."""
from dataclasses import dataclass, asdict
from typing import Protocol
import re
from .engineering_context import engineering_context

@dataclass(frozen=True)
class ContextRequest:
    tenant_id: str
    actor_id: str
    repository: str
    revision: str
    correlation_id: str
    query: str
    max_bytes: int = 32768

@dataclass(frozen=True)
class BoundSources:
    tenant_id: str
    repository: str
    revision: str
    db: object
    graph: dict

class ParentAuthority(Protocol):
    def authorized_sources(self, request: ContextRequest) -> BoundSources | None: ...

def retrieve(request: ContextRequest, authority: ParentAuthority) -> dict:
    for value in (request.tenant_id, request.actor_id, request.correlation_id):
        if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}",value):
            raise ValueError("Invalid request identity")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",request.repository) or any(p in {".",".."} for p in request.repository.split("/")):
        raise ValueError("Invalid repository")
    if not re.fullmatch(r"[a-f0-9]{40}",request.revision) or not isinstance(request.query,str) or not request.query.strip() or len(request.query)>4096 or not 4096<=request.max_bytes<=65536:
        raise ValueError("Invalid request scope")
    sources=authority.authorized_sources(request)
    if sources is None or (sources.tenant_id,sources.repository,sources.revision)!=(request.tenant_id,request.repository,request.revision):
        raise PermissionError("Context unavailable")
    context=engineering_context(sources.db,sources.graph,request.revision,request.query,request.max_bytes)
    return {"schema_version":1,"tenant_id":request.tenant_id,"actor_id":request.actor_id,
            "repository":request.repository,"revision":request.revision,
            "correlation_id":request.correlation_id,"context":context}
