"""Serve the existing VTG checkout. No network fetch, file generation or repo writes."""
import argparse
import hashlib
import importlib.util
import io
import json
import mimetypes
import os
import re
import stat
from contextlib import contextmanager
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from catalog import build, TABLE, companion_links

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INDEX = "report-site/report-index.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(name, expected=None):
    if not name or "\\" in name or any(not part or part.startswith(".") for part in name.split("/")):
        raise ValueError("Invalid path")
    path = ROOT / name
    if path.resolve(strict=True) != path:
        raise ValueError("Unexpected symlink")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        st = os.fstat(stream.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > 100*1024*1024:
            raise ValueError("Invalid input "+name)
        data = stream.read()
    if expected and expected != (len(data), digest(data)):
        raise ValueError("Changed file "+name)
    return data


class Portable:
    """Expose an allowlist, with the same open/files interface as Qwen Studio."""
    def __init__(self):
        self.files, self.sources, self.generated = {}, {}, {}
        manifest = json.loads(read("EXPERIMENTS.json"))
        raw_index = read(INDEX)
        if digest(raw_index) != manifest["integrated_backup"]["report_site"]["sha256"]:
            raise ValueError("Report index does not match current experiment snapshot")
        site = json.loads(raw_index)
        if site["schema_version"] != 1 or not site["documents"]:
            raise ValueError("Unsupported report index")
        self.count = len(site["documents"])
        self.add("report-index.json", raw_index)
        for row in site["files"]:
            p = row["path"]
            self.map(p, "report-site/"+p, (row["bytes"],row["sha256"]))
        for doc in site["documents"]:
            for p in [doc["md"],doc["pdf"],doc["viewer"],doc.get("original") or doc["md"],*doc["assets"]]:
                if p not in self.files:
                    raise ValueError("Missing report dependency "+p)

        approved = {x["path"]:(x["bytes"], x["sha256"]) for x in manifest["files"]
                    if x["path"].startswith(("evidence/experiments/","reports/experiments/","code/experiments/"))}
        sums = {}
        for line in read("supplement/SHA256SUMS").decode().splitlines():
            key,name = line.split("  ",1)
            if name in sums or not re.fullmatch("[0-9a-f]{64}",key):
                raise ValueError("Invalid supplement list")
            sums[name] = key

        def registered(name):
            data = read(name)
            if digest(data) != sums[name]:
                raise ValueError("Changed supplement "+name)
            return data

        current = {x["archive"] for x in manifest["compressed_tables"]}
        for row in json.loads(registered("supplement/server-tables.json"))["files"]:
            p = row["archive"]
            if p in current and row.get("state") != "retained" and p.startswith("supplement/server-tables/experiments/"):
                if sums[p] != row["gzip_sha256"]:
                    raise ValueError("Mismatched table hash")
                approved[p] = (row["gzip_bytes"],row["gzip_sha256"])

        @lru_cache(maxsize=None)
        def has_table(p):
            return bool(TABLE.search(self.data(p).decode()))

        views, extra, links, routes = build(self.data("archive/links.js").decode(),
                                            site["documents"], approved, has_table)
        links, companions = companion_links(links,routes,approved,self.files)
        extra.update(unquote(url[len("archive/files/"):]) for _,url in companions.values()
                     if url.startswith("archive/files/"))
        self.add("archive/companions.json",json.dumps(companions,ensure_ascii=False).encode())
        for row in site["files"]:
            if row["path"].startswith("archive/linked/") and row["path"].endswith((".csv",".csv.gz")):
                approved["report-site/"+row["path"]] = (row["bytes"],row["sha256"])
        all_tables = sorted(k for k in approved if k.endswith((".csv",".csv.gz")))
        extra.update(all_tables)
        self.add("archive/tables.json",json.dumps(all_tables).encode())
        self.add("archive/views.json",json.dumps(views,ensure_ascii=False).encode())
        self.add("archive/links.js",links.encode(),replace=True)
        self.add("archive/view.js",read("portable/view.js"))
        self.add("archive/view.html",read("portable/view.html"))
        self.add("archive/pending.json",json.dumps(sorted(k for k,v in routes.items() if v is None)).encode())
        marker = '<nav class="chat-links"'
        page = self.data("index.html").decode()
        if page.count(marker) != 1:
            raise ValueError("Unrecognized catalogue header")
        link = '<a href="archive/view.html" style="font-weight:600;color:inherit;margin-inline:12px">결과 탐색</a>'
        self.add("index.html",page.replace(marker,link+marker).encode(),replace=True)

        for name in sorted(sums):
            if not name.startswith("examples/") or name in ("examples/README.md","examples/render_replay.py","examples/branch.html"):
                continue
            if not name.endswith((".html",".js",".css",".json",".png",".svg",".npz",".mp4")):
                continue
            data = registered(name)
            if name in ("examples/index.html","examples/attention.html","examples/consistency.html"):
                text = data.decode()
                def sibling(m):
                    dest = m[1]
                    if dest not in approved:
                        return 'data-unavailable="true"'
                    extra.add(dest)
                    return 'href="../files/'+dest+'"'
                text = re.sub(r'href="\.\./([^"#?]+)"',sibling,text)
                text = text.replace('<a href="branch.html">시작 시각 분기 비교</a>',
                                    '<a href="../view.html">결과 탐색</a>')
                self.add("archive/"+name,text.encode())
            else:
                self.map("archive/"+name,name,(len(data),sums[name]))
        for name in sorted(extra):
            self.map("archive/files/"+name,name,approved[name])
        for dest in routes.values():
            if dest and unquote(urlsplit(dest).path) not in self.files:
                raise ValueError("Unmapped internal link "+dest)
        for key in self.sources:
            self.data(key)
        self.stats = dict(reports=self.count,views=len(views),companions=len(companions),pending=sum(v is None for v in routes.values()),
                          csv=len(all_tables), linked_csv=len({p for v in views.values() for p in v["csv"]}),
                          served=len(self.files),observed_at=manifest.get("observed_at"))

    def map(self, key, name, check):
        if key in self.files:
            raise ValueError("Duplicated file "+key)
        self.files[key] = check
        self.sources[key] = name

    def add(self, key, data, replace=False):
        if (key in self.files) != replace:
            raise ValueError("Unexpected overlay "+key)
        self.sources.pop(key,None)
        self.generated[key] = data
        self.files[key] = len(data), digest(data)

    def data(self, key):
        if key in self.generated:
            return self.generated[key]
        return read(self.sources[key],self.files[key])

    @contextmanager
    def open(self, key):
        with io.BytesIO(self.data(key)) as stream:
            yield stream


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.respond(True)

    def do_HEAD(self):
        self.respond(False)

    def respond(self, send):
        try:
            path = unquote(urlsplit(self.path).path,errors="strict").removeprefix("/") or "index.html"
            data = self.server.site.data(path)
        except (OSError,KeyError,ValueError):
            self.send_error(404)
            return
        mime = {".js":"text/javascript",".md":"text/plain; charset=utf-8",".gz":"application/gzip",
                ".npz":"application/octet-stream",".mp4":"video/mp4"}.get(Path(path).suffix.lower())
        start, end = 0, len(data)-1
        partial = False
        if self.headers.get("Range") and path.endswith(".mp4"):
            match = re.fullmatch(r"bytes=(\d+)-(\d*)",self.headers["Range"])
            if match:
                start = int(match[1])
                end = min(end,int(match[2] or end))
                if start > end:
                    self.send_error(416)
                    return
                partial = True
        self.send_response(206 if partial else 200)
        self.send_header("Content-Type",mime or mimetypes.guess_type(path)[0] or "application/octet-stream")
        self.send_header("Content-Length",str(end-start+1))
        if path.endswith(".mp4"):
            self.send_header("Accept-Ranges","bytes")
        if partial:
            self.send_header("Content-Range",f"bytes {start}-{end}/{len(data)}")
        self.send_header("Cache-Control","no-cache")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        if send:
            self.wfile.write(data[start:end+1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--studio",type=Path,help="Local AI Studio checkout containing qwen/deploy/reports.py")
    p.add_argument("--check",action="store_true")
    args = p.parse_args()
    site = Portable()
    handler = Handler
    if args.studio:
        path = args.studio.resolve()/"qwen/deploy/reports.py"
        spec = importlib.util.spec_from_file_location("qwen_reports",path)
        qwen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(qwen)
        if qwen.Site(ROOT).count != site.count:
            raise ValueError("Inconsistent Qwen Studio catalog")
        handler = qwen.Reports
    print(json.dumps(site.stats,ensure_ascii=False),flush=True)
    if not args.check:
        with ThreadingHTTPServer(("127.0.0.1",8780),handler) as server:
            server.site = site
            print("http://127.0.0.1:8780/index.html",flush=True)
            server.serve_forever()


if __name__ == "__main__":
    main()
