import hashlib, json
from pathlib import Path

CHUNK_SIZE = 1024 * 1024

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()

def build_manifest(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    entries = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        entries[path.relative_to(root).as_posix()] = sha256_file(path)
    return {"algorithm": "sha256", "files": entries}

def verify_manifest(root, manifest):
    if manifest.get("algorithm") != "sha256" or not isinstance(manifest.get("files"), dict):
        raise ValueError("Unsupported or malformed manifest")
    root = Path(root)
    results = {"ok": [], "modified": [], "missing": [], "invalid": []}
    for rel, expected in manifest["files"].items():
        candidate = root / rel
        try:
            candidate.resolve().relative_to(root.resolve())
        except (ValueError, OSError):
            results["invalid"].append(rel); continue
        if not candidate.is_file():
            results["missing"].append(rel)
        elif sha256_file(candidate) == expected:
            results["ok"].append(rel)
        else:
            results["modified"].append(rel)
    return results

def save_manifest(manifest, path):
    Path(path).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

def read_manifest(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
