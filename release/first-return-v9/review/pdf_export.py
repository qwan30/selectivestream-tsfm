"""Expose the Tectonic PDF object dictionaries to the venue audit parser."""

from pathlib import Path
import fitz


def export(source):
    with fitz.open(source) as raw:
        buf = raw.tobytes(
            pretty=True, garbage=2, deflate=True, no_new_id=True, use_objstms=0
        )
        with fitz.open(stream=buf, filetype="pdf") as dest:
            assert raw.metadata == dest.metadata
            assert len(raw) == len(dest)
            for a, b in zip(raw, dest, strict=True):
                assert a.get_text() == b.get_text()
                assert a.get_pixmap(dpi=144).samples == b.get_pixmap(dpi=144).samples
            print(
                "PDF text and rendered pages identical at 144 dpi",
                len(raw),
                fitz.VersionBind,
            )
    return buf


if __name__ == "__main__":
    import sys

    source = Path(sys.argv[1])
    source.write_bytes(export(source))
