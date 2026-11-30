import hashlib
import pytest
from iadev.code_symbols import extract_python

def test_symbols_and_imports():
    raw = b"from .core import run as execute\nclass Worker:\n    async def work(self):\n        import os\n"
    result = extract_python("pkg/worker.py", "a"*40, raw)
    assert result["source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert result["state"] == "complete"
    assert [s["name"] for s in result["symbols"]] == ["Worker", "Worker.work"]
    assert result["symbols"][1]["line_start"] == 3
    assert result["imports"][0]["level"] == 1
    assert result["imports"][1]["scope"] == "Worker.work"

def test_invalid_source():
    assert extract_python("a.py", "a"*40, b"def :")["state"] == "parse_failed"
    with pytest.raises(ValueError):
        extract_python("../a.py", "a"*40, b"pass")
    with pytest.raises(ValueError):
        extract_python("a.py", "HEAD", b"pass")
