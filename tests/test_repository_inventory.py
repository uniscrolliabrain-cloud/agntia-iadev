import subprocess
import pytest
from iadev.repository_inventory import inventory

def test_pinned_inventory(tmp_path):
    def git(*args):
        return subprocess.check_output(["git","-C",str(tmp_path),"-c","user.name=Fixture","-c","user.email=fixture@example.invalid","-c","commit.gpgsign=false",*args]).decode().strip()
    git("init")
    (tmp_path/"app.py").write_text("print(1)")
    (tmp_path/".env").write_text("fixture")
    (tmp_path/"package.json").write_text("{}")
    git("add",".")
    git("commit","-m","fixture")
    sha=git("rev-parse","HEAD")
    (tmp_path/"later.ts").write_text("later")
    result=inventory(tmp_path,sha)
    assert [f["path"] for f in result["files"]] == ["app.py","package.json"]
    assert result["files"][0]["language"] == "Python"
    assert result["files"][1]["manifest"]
    assert result["omitted"] == 1
    with pytest.raises(ValueError):
        inventory(tmp_path,"HEAD")
