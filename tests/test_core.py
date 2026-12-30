import pytest
from file_integrity_checker.core import build_manifest, verify_manifest

def test_manifest_detects_change(tmp_path):
    root = tmp_path / "data"
    root.mkdir()
    f = root / "a.txt"
    f.write_text("one")
    manifest = build_manifest(root)
    assert verify_manifest(root, manifest)["ok"] == ["a.txt"]
    f.write_text("two")
    assert verify_manifest(root, manifest)["modified"] == ["a.txt"]

def test_missing_file(tmp_path):
    root = tmp_path / "data"
    root.mkdir()
    manifest = {"algorithm": "sha256", "files": {"gone.txt": "abc"}}
    assert verify_manifest(root, manifest)["missing"] == ["gone.txt"]

def test_reject_path_escape(tmp_path):
    root = tmp_path / "data"
    root.mkdir()
    manifest = {"algorithm": "sha256", "files": {"../outside.txt": "abc"}}
    assert verify_manifest(root, manifest)["invalid"] == ["../outside.txt"]

def test_reject_bad_manifest(tmp_path):
    with pytest.raises(ValueError):
        verify_manifest(tmp_path, {"algorithm": "md5", "files": {}})
