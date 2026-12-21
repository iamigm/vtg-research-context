"""Integrated index for localhost:8780 with a read-only catalog overlay."""
import io
import sys
import threading
from urllib.parse import urlsplit
from baseline_publish import CATALOG, ENTRY, LIB, landing

# The shared handler enforces root confinement, Markdown UTF-8 and byte ranges.
import serve_index as shared
assert (LIB / "serve_index.py").samefile(shared.__file__)
lock = threading.Lock()
cache = {}


def documents():
    with lock:
        key = tuple(p.stat().st_mtime_ns for p in (ENTRY,CATALOG))
        if cache.get("key") != key:
            index, catalog = landing()
            cache.update(key=key,index=index,catalog=catalog)
        return cache


class Handler(shared.IndexHandler):
    def send_head(self):
        path = urlsplit(self.path).path
        if path not in ("/", "/index.html", "/artifacts/maintenance/family_catalog.json"):
            return super().send_head()
        is_json = path.endswith(".json")
        body = documents()["catalog" if is_json else "index"]
        self.byte_count = None
        self.send_response(200)
        self.send_header("Content-Type",("application/json" if is_json else "text/html") + "; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        return io.BytesIO(body)


if __name__ == "__main__":
    documents()
    shared.server.ROOT = shared.ROOT
    shared.server.LANDING = "/index.html"
    shared.server.GalleryHandler = Handler
    sys.argv = [sys.argv[0],"--port","8780"]
    shared.server.main()
