"""Check all 32 compressed tables, optionally restoring them under a new folder."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(ok, msg):
    if not ok:
        raise ValueError(msg)


def checked(table):
    rel = Path(table["path"])
    verify(not rel.is_absolute() and ".." not in rel.parts and
           rel.parts[0] == "experiments" and rel.suffix == ".csv", "Unexpected path")
    expected = "supplement/server-tables/" + rel.as_posix() + ".gz"
    verify(table["archive"] == expected, "Mismatched archive path")
    blob = (ROOT / expected).read_bytes()
    verify(len(blob) == table["gzip_bytes"] and
           hashlib.sha256(blob).hexdigest() == table["gzip_sha256"], expected)
    raw = gzip.decompress(blob)
    verify(len(raw) == table["bytes"] and
           hashlib.sha256(raw).hexdigest() == table["sha256"], str(rel))
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    width = len(next(rows))
    verify(width == table["columns"], str(rel))
    count = 0
    for row in rows:
        if row:
            verify(len(row) == width, str(rel))
            count += 1
    verify(count == table["rows"], str(rel))
    return rel, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", help="New output folder")
    dest = parser.parse_args().destination
    csv.field_size_limit(64 * 1024 * 1024)
    manifest = json.loads((ROOT / "supplement/server-tables.json").read_text(encoding="utf-8"))
    tables = manifest["files"]
    expected = manifest["previous_manifest"]["files"]
    verify(len(tables) == len({t["path"] for t in tables}) == 32, "Wrong number of files")
    verify([(f["path"], f["bytes"]) for f in expected] ==
           [(f["path"], f["bytes"]) for f in tables], "Original inventory mismatch")
    if dest is not None:
        dest.mkdir(parents=True, exist_ok=False)
    for table in tables:
        path, data = checked(table)
        if dest is not None:
            file = dest / path
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open("xb") as output:
                output.write(data)
    print(f"Verified {len(tables)} CSVs, {sum(f['rows'] for f in tables):,} records")
    if dest is not None:
        print(f"Restored under {dest.resolve()}")


if __name__ == "__main__":
    main()
