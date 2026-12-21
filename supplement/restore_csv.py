"""Verify the current CSV inventory and optionally restore it to a new folder."""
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


def inventory(manifest):
    # previous_manifest describes a historical snapshot, which may have different files.
    tables = manifest["files"]
    verify(isinstance(tables, list), "Expected a list of CSVs")
    totals = {"file_count": len(tables), "bytes": 0, "gzip_bytes": 0}
    paths = set()
    for table in tables:
        path = table["path"]
        rel = Path(path)
        verify(path == rel.as_posix() and "\\" not in path and ".." not in rel.parts and
               rel.parts[:1] == ("experiments",) and rel.suffix.lower() == ".csv",
               f"Unexpected CSV path: {path}")
        verify(path not in paths, f"Duplicate CSV path: {path}")
        paths.add(path)
        verify(table["archive"] == f"supplement/server-tables/{path}.gz",
               f"Mismatched archive path: {path}")
        for key in ("bytes", "gzip_bytes", "columns", "rows"):
            value = table[key]
            verify(type(value) is int and value >= (0 if key == "rows" else 1),
                   f"Invalid {key}: {path}")
        totals["bytes"] += table["bytes"]
        totals["gzip_bytes"] += table["gzip_bytes"]
    for key, total in totals.items():
        verify(type(manifest[key]) is int and manifest[key] == total,
               f"Inventory mismatch for {key}: expected {manifest[key]}, found {total}")
    return tables


def checked(table):
    rel = Path(table["path"])
    expected = table["archive"]
    archive = ROOT / expected
    verify(archive.resolve(strict=True) == archive, f"Unexpected archive link: {expected}")
    blob = archive.read_bytes()
    verify(len(blob) == table["gzip_bytes"] and
           hashlib.sha256(blob).hexdigest() == table["gzip_sha256"], expected)
    with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
        raw = stream.read(table["bytes"] + 1)
    verify(len(raw) == table["bytes"] and
           hashlib.sha256(raw).hexdigest() == table["sha256"], str(rel))
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    width = len(next(rows, []))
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
    tables = inventory(manifest)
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
