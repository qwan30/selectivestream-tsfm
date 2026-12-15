"""Package the anonymous paper and verify its archive against local evidence."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
INDEX = "SHA256SUMS.json"
REVISED = {INDEX, "README.md", "REPLAY.md", "analysis-audit.json", "analysis-receipt.json"}


def digest(content):
    return hashlib.sha256(content).hexdigest()


def write_zip(destination, entries):
    with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".zip", delete=False) as file:
        temporary = Path(file.name)
    try:
        with ZipFile(temporary, "w") as archive:
            for name, content in sorted(entries.items()):
                member = ZipInfo(name, (2026, 12, 12, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, content, compress_type=ZIP_DEFLATED, compresslevel=8)
        with ZipFile(temporary) as archive:
            if archive.testzip() is not None:
                raise ValueError("Archive CRC verification failed")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def package(base, output, source_output):
    with ZipFile(base) as archive:
        previous = json.loads(archive.read(INDEX))
    copied = {
        name: (ROOT / name).read_bytes() for name in previous
        if name not in REVISED and not name.startswith("paper/") and name != "study/clipping/package_release.py"
    }
    for name, data in copied.items():
        if digest(data) != previous[name]:
            raise ValueError(f"A historical evidence file changed: {name}")

    tex_files = {"manuscript.tex", "resolution.pdf", "tmlr.sty", "tmlr.bst", "tmlr-LICENSE", "fancyhdr.sty",
                 "sign-bound.tex", "symmetric-novel.tex", "ordering-diagnostic.tex", "amplitude-results.tex",
                 "matched-budget.tex", "clipping-method.tex", "clipping-results.tex"}
    tex_files.update(path.name for path in (ROOT/"paper").glob("resolution-*.tex"))
    paper = {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for path in (ROOT / "paper").iterdir()
        if path.is_file() and (path.name in tex_files or path.name in {"clipping-abstract.tex", "manuscript.pdf", "build_resolution.py", "build_clipping.py"})
    }
    added = set(REVISED) - {INDEX}
    added.update({"resolution-freeze.json", "replication-freeze.json", "clipping-freeze.json", "analysis-audit-v3.json", "analysis-receipt-v3.json"})
    for folder in ("study/clipping", "results/resolution", "results/clipping-v1", "results/clipping-replication"):
        added.update(path.relative_to(ROOT).as_posix() for path in (ROOT / folder).iterdir() if path.is_file())
    entries = {**copied, **paper, **{name: (ROOT / name).read_bytes() for name in sorted(added)}}
    bound = json.loads(entries["analysis-receipt.json"])["artifact_sha256s"]
    for name, expected in bound.items():
        if name not in entries or digest(entries[name]) != expected:
            raise ValueError(f"Unbound analysis artifact {name}")
    index = (json.dumps({name: digest(entries[name]) for name in sorted(entries)}, indent=2) + "\n").encode()
    (ROOT / INDEX).write_bytes(index)
    entries[INDEX] = index
    write_zip(output, entries)
    check(output)
    upload = {
        Path(name).name: content for name, content in paper.items()
        if Path(name).name in tex_files
    }
    write_zip(source_output, upload)
    print(f"{digest(source_output.read_bytes())}  {source_output.name}")


def check(output):
    with ZipFile(output) as archive:
        index = json.loads(archive.read(INDEX))
        names = archive.namelist()
        if sorted(names) != sorted([*index, INDEX]):
            raise ValueError("Archive membership disagrees with its index")
        for name, expected in index.items():
            if digest(archive.read(name)) != expected or digest((ROOT / name).read_bytes()) != expected:
                raise ValueError(f"Evidence digest mismatch: {name}")
    print(f"Verified {len(index)} file digests. {digest(output.read_bytes())}  {output.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--source", type=Path)
    options = parser.parse_args()
    if options.base and options.source:
        package(options.base, options.archive, options.source)
    else:
        check(options.archive)
