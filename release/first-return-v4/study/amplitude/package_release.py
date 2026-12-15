"""Build and verify the deterministic first-return revision archive."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "SHA256SUMS.json"
HOST_RECEIPT = "results/lora-h100-v1/receipt.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def make_archive(destination, base_archive):
    with ZipFile(base_archive) as original:
        historical = json.loads(original.read(MANIFEST))
        public_receipt = json.loads(original.read(HOST_RECEIPT))
    public_receipt["checkpoint_dir"] = "[local path omitted]"
    files = set(historical)
    files.update(("amplitude-freeze.json", "analysis-audit.json", "analysis-receipt.json", "README.md", "REPLAY.md", "KET_QUA.md"))
    for pattern in ("paper/*.tex", "paper/*.pdf", "paper/*.py", "study/amplitude/**/*", "results/amplitude-v1/*"):
        files.update(path.relative_to(ROOT).as_posix() for path in ROOT.glob(pattern)
                     if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".log", ".pyc"})
    entries = {name: (ROOT / name).read_bytes() for name in sorted(files)}
    for name, expected in historical.items():
        if name == HOST_RECEIPT:
            if json.loads(entries[name]) != public_receipt:
                raise ValueError("The historical receipt changed beyond the host path")
        elif not name.startswith("paper/") and digest(entries[name]) != expected:
            raise ValueError(f"Historical evidence changed: {name}")
    entries[MANIFEST] = (json.dumps({name: digest(data) for name, data in entries.items()}, indent=2) + "\n").encode()
    destination = destination.resolve()
    with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".zip", delete=False) as target:
        staged = Path(target.name)
    try:
        with ZipFile(staged, "w") as archive:
            for name, data in sorted(entries.items()):
                item = ZipInfo(name, (2026, 12, 9, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                archive.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(staged) as archive:
            if archive.testzip() or set(archive.namelist()) != set(entries):
                raise ValueError("ZIP integrity failure")
        staged.replace(destination)
    finally:
        staged.unlink(missing_ok=True)
    print(f"{digest(destination.read_bytes())}  {destination.name} ({len(entries)} members)")


def check():
    files = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    for name, expected in files.items():
        if digest((ROOT / name).read_bytes()) != expected:
            raise ValueError(f"Digest mismatch: {name}")
    print(f"Verified {len(files)} extracted member digests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--historical-base", type=Path)
    args = parser.parse_args()
    if args.check:
        check()
    elif args.archive and args.historical_base:
        make_archive(args.archive, args.historical_base)
    else:
        parser.error("use --check or provide both --archive and --historical-base")



