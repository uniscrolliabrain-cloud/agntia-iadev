import hashlib
from pathlib import Path
from iadev.ingest import parse_snapshot, audit_export

def test_snapshot_provenance(tmp_path):
    path = tmp_path / "export.md"
    raw = b"## Prompt:\r\n11/29/2026, 1:00:00 PM\r\n\r\nhello\r\n"
    path.write_bytes(b"changed")
    turns = parse_snapshot(path, raw)
    assert len(turns) == 1
    assert turns[0].content == "hello"
    assert turns[0].source.sha256 == hashlib.sha256(raw).hexdigest()
    assert turns[0].source.line_start == 4
    assert turns[0].source.line_end == 4

def test_audit_reads_once(tmp_path, monkeypatch):
    path = tmp_path / "export.md"
    raw = b"## Prompt:\n11/29/2026, 1:00:00 PM\nhello\n"
    calls = []
    def read(self):
        calls.append(self)
        return raw
    monkeypatch.setattr(Path, "read_bytes", read)
    report = audit_export(path)
    assert calls == [path]
    assert report["sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["turns_detected"] == 1
