"""Deterministic curricular selection, without inferred mastery or prerequisites."""
from .catalog import curriculum_nodes

def prepare_technical_path(raw: dict) -> dict:
    if type(raw) is not dict or set(raw) != {"goal", "node_ids"}:
        raise ValueError("INVALID_PATH_REQUEST")
    goal, ids = raw["goal"], raw["node_ids"]
    if type(goal) is not str or not goal.strip() or len(goal) > 2000:
        raise ValueError("INVALID_GOAL")
    if type(ids) is not list or not 1 <= len(ids) <= 100 or any(type(i) is not str or not i or len(i) > 256 for i in ids):
        raise ValueError("INVALID_NODE_IDS")
    if len(set(ids)) != len(ids):
        raise ValueError("DUPLICATE_NODE")
    catalog = {n.id: n for n in curriculum_nodes()}
    if any(i not in catalog for i in ids):
        raise ValueError("UNKNOWN_NODE")
    if any(catalog[i].kind not in ("stage", "day") for i in ids):
        raise ValueError("NON_LESSON_NODE")
    return {"goal": goal.strip(), "nodes": [catalog[i].to_dict() for i in ids],
            "state": "review_required", "order_origin": "caller_selection",
            "prerequisites_verified": False, "mastery_verified": False}

def prepare_grounded_technical_brief(service, query: str, limit: int = 6) -> dict:
    if type(query) is not str or not query.strip() or len(query) > 2000:
        raise ValueError("INVALID_QUERY")
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError("INVALID_LIMIT")
    context = service.context(query.strip(), limit)
    passages = context["passages"]
    return {"query": query.strip(), "context": context,
            "state": "review_required" if passages else "insufficient_evidence",
            "claims_verified": False, "authorizes_execution": False}
