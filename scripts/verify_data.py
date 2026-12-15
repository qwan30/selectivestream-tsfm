"""Check the acquisition manifest and prepared data. --restore fetches missing upstream files."""
import argparse
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(restore=False):
    manifests = ["sources", "prepared"]
    count = 0
    for name in manifests:
        rows = json.loads((ROOT / f"manifests/{name}.json").read_text(encoding="utf-8"))
        for row in rows:
            path = ROOT / row["path"]
            if restore and not path.exists() and "url" in row:
                with urllib.request.urlopen(row["url"], timeout=90) as response:
                    content = response.read()
                if hashlib.sha256(content).hexdigest() != row["sha256"]:
                    raise ValueError(f"Source mismatch: {path}")
                path.parent.mkdir(exist_ok=True, parents=True)
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as dest:
                    dest.write(content)
                Path(dest.name).replace(path)
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Integrity check failed: {path}")
            count += 1
    print(f"Verified {count} snapshot entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restore", action="store_true")
    verify(parser.parse_args().restore)

