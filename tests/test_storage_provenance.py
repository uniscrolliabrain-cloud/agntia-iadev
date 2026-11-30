import pytest
from iadev.models import Turn, SourceSpan
from iadev.storage import replace_turns, search

def test_stable_hits_and_rollback(tmp_path):
    db = tmp_path / "index.sqlite"
    span = SourceSpan("source.md", "a" * 64, 1, 1)
    a = Turn("a", "user", None, "kernel", span)
    b = Turn("b", "assistant", None, "kernel", span)
    replace_turns(db, [b, a])
    hits = search(db, "kernel")
    assert [h.id for h in hits] == ["a", "b"]
    assert [h.role for h in hits] == ["user", "assistant"]
    assert all(h.source_sha256 == span.sha256 for h in hits)
    with pytest.raises(Exception):
        replace_turns(db, [a, a])
    assert [h.id for h in search(db, "kernel")] == ["a", "b"]
