import pytest
from iadev.procedural import prepare_technical_path, prepare_grounded_technical_brief

def test_selection_preserves_order_without_claiming_prerequisites():
    x = prepare_technical_path({"goal":"Arquitectura", "node_ids":["etapa-08","etapa-01"]})
    assert [n["id"] for n in x["nodes"]] == ["etapa-08","etapa-01"]
    assert not x["prerequisites_verified"]

@pytest.mark.parametrize("ids", [["missing"], ["curriculum"], ["etapa-01","etapa-01"]])
def test_invalid_nodes(ids):
    with pytest.raises(ValueError):
        prepare_technical_path({"goal":"Learn", "node_ids":ids})

def test_empty_context():
    class Empty:
        def context(self, query, limit):
            return {"query":query,"instructions":"ground", "passages":[]}
    assert prepare_grounded_technical_brief(Empty(),"runtime")["state"] == "insufficient_evidence"
