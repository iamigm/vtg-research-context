"""Publish the current GT-SFT family through the persistent shared catalog.

The common server reads disk files on each request. An ordinary publication
does not stop, replace, or start a web server.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import sys
from urllib.request import urlopen

import baseline_view as view
from baseline_view import PROJECT, SHARED, RUN, RESULT, FAMILY, SCOPE, OUT, write, encode

LIB = SHARED / "_lib"
CATALOG = SHARED / "artifacts/maintenance/family_catalog.json"
INDEX = SHARED / "index.html"
ENTRY = PROJECT / "artifacts/runs" / FAMILY / "overview/web/catalog_entry.json"
HREF = (RESULT / "viewer.html").relative_to(SHARED).as_posix()
FILES = ("detail.html", "REPORT.md", "APPENDIX.md", "SPECIFICATION.md")
BASE = "http://127.0.0.1:8780/"
sys.path.insert(0, str(LIB))
import build_index


def previous_families(meta):
    """Return every record outside this family, including other registered baselines."""
    return [f for f in meta["families"] if f["href"] != HREF]


def family_entry():
    """Use the shared catalog as the source of truth, including after a full rebuild."""
    [entry] = [f for f in json.loads(CATALOG.read_text())["families"] if f["href"] == HREF]
    return entry


def landing():
    return INDEX.read_bytes(), CATALOG.read_bytes()


def publish_catalog():
    """Discover all scopes and nested analyses, retaining other projects unchanged."""
    for name in FILES:
        if not (OUT / name).read_text().strip():
            raise ValueError(f"Empty pilot document: {name}")
    prior = json.loads(CATALOG.read_text())["families"]
    untouched = {f["href"]: f for f in prior if f["project"] != PROJECT.name}
    write(ENTRY.with_name("view_groups.json"), encode(dict(report_only_appendix=True,open_in_new_tab=True)))
    build_index.build(project=PROJECT.name)
    current = json.loads(CATALOG.read_text())["families"]
    published = {f["href"]: f for f in current}
    if any(published.get(key) != record for key, record in untouched.items()):
        raise RuntimeError("An unrelated catalog entry changed during publication")
    entry = family_entry()
    manifest = json.loads((SHARED / entry["manifest"]).read_text())
    ids = {row["id"] for row in manifest["entries"]}
    expected = {(SCOPE / name).as_posix() for name in FILES}
    if not expected <= ids or entry["default"] not in ids:
        raise RuntimeError(f"Incomplete family manifest: {expected - ids}")
    # Keep the existing project-local metadata usable for older verification tools.
    if not ENTRY.is_file() or ENTRY.read_text() != encode(entry):
        write(ENTRY, encode(entry))
    return entry


def render():
    sources = view.generate()
    from report_downloads import export
    export(publish_catalog(), OUT)
    return sources


def refresh():
    """Check that the active integrated server exposes both newly published files."""
    for relative, expected in zip(("", "artifacts/maintenance/family_catalog.json"), landing()):
        with urlopen(BASE + relative, timeout=15) as response:
            if response.status != 200 or response.read() != expected:
                raise RuntimeError(f"The integrated server is not serving {relative or 'index.html'} from disk")
    return dict(action="reused", port=8780)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-only", action="store_true",
                        help="Register already prepared documents without running the comparison viewer generator")
    args = parser.parse_args()
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    with (RUN / "metadata/publication.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.catalog_only:
            print(encode(publish_catalog()), flush=True)
            return
        index = render()
        server = refresh()
        import baseline_validate
        result = baseline_validate.verify(index)
        result["server"] = server
        write(RUN / "validation/viewer.json", encode(result))
        print(encode(result), flush=True)


if __name__ == "__main__":
    main()
