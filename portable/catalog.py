"""Build an in-memory catalogue from the current verified Git snapshot."""
import json
import re
from pathlib import PurePosixPath
from urllib.parse import quote, unquote

BLOB = "https://github.com/iamigm/vtg-research-context/blob/main/"
TABLE = re.compile(r"^\s*\|.*\|\s*\n\s*\|[ :|\t-]*--[ :|\t-]*\|?\s*$", re.M)


def route_map(script):
    marker = "const routes="
    start = script.index(marker) + len(marker)
    data, size = json.JSONDecoder().raw_decode(script[start:])
    if not isinstance(data, dict) or script[start+size:start+size+1] != ";":
        raise ValueError("Unexpected link index")
    return data, script[:start], script[start+size:]


def choose(key, documents, has_table):
    """Stay within this run. A detail page can fall back to its parent report."""
    directory = key.rsplit("/", 1)[0].replace("/artifacts/runs/", "/results/") + "/"
    root = directory
    while "/results/" in root and not root.endswith("/results/"):
        choices = [d for d in documents if d["md"].rsplit("/", 1)[0]+"/" == root]
        choices.sort(key=lambda d: (PurePosixPath(d["md"]).name.lower() not in
                                  {"report.md","final_report.md","findings.md"}, d["md"]))
        for doc in choices:
            if has_table(doc["md"]):
                if "/artifacts/runs/" in key:
                    directory = root
                return doc, directory
        if re.search(r"/(?:pilot|full)/[^/]+/$", root):
            break
        root = root.rstrip("/").rsplit("/", 1)[0] + "/"
    return None, None


def build(script, documents, paths, has_table):
    routes, before, after = route_map(script)
    views, serve = {}, set()
    tables = sorted(p for p in paths if p.endswith((".csv", ".csv.gz")))
    for key, target in sorted(routes.items()):
        if key.endswith(".html") and (not target or target.startswith(BLOB)):
            doc, directory = choose(key, documents, has_table)
            if doc:
                run = directory.replace("/results/", "/artifacts/runs/")
                csv = [p for p in tables if "/experiments/"+run in p or "/experiments/"+directory in p]
                images = dict.fromkeys(a for d in documents if d["md"].startswith(directory)
                                       for a in d["assets"] if a.lower().endswith((".jpg",".jpeg",".png",".webp",".svg")))
                views[key] = dict(title=doc["title"], md=doc["md"], pdf=doc["pdf"],
                    report=doc["viewer"]+"?view="+quote(doc["id"],safe=""),
                    csv=csv, images=list(images))
                serve.update(csv)
                routes[key] = "archive/view.html?id="+quote(key,safe="")
                continue
        if target and target.startswith(BLOB):
            name = unquote(target[len(BLOB):])
            if name in paths and not name.endswith((".html",".htm")):
                serve.add(name)
                routes[key] = "archive/files/"+quote(name)
            else:
                routes[key] = None
    body = json.dumps(routes, ensure_ascii=True).replace("<", "\\u003c")
    links = (before + body + after).replace("원본 서버 전용 자료", "원본 경로 미확인").replace(
        " (서버 전용)", " (원본 미연결)")
    return views, serve, links, routes


def companion_links(script, routes, paths, asset_names):
    """Keep the missing JSON explicit. Link to matching artifacts separately."""
    choices = {}
    for key, target in routes.items():
        if target is not None or not key.endswith(".json"):
            continue
        stem = key[:-5]
        if "/data/cases/" in stem and stem+".jpg" in asset_names:
            choices[key] = ["같은 사례의 그림",quote(stem+".jpg")]
        elif stem.endswith("/sample_metrics"):
            for p in ("evidence/experiments/"+stem+".csv",
                      "supplement/server-tables/experiments/"+stem+".csv.gz"):
                if p in paths:
                    choices[key] = ["같은 실험의 CSV","archive/files/"+quote(p)]
                    break
    if not choices:
        return script, choices
    insert = "if(route===null){"
    if script.count(insert)!=1:
        raise ValueError("Unexpected link handler")
    index = json.dumps(choices).replace("<","\\u003c")
    code = """
     const alternatives=__CHOICES__;
     if(Object.hasOwn(alternatives,path)){
        const [label,url]=alternatives[path], a=document.createElement("a");
        a.textContent=" ["+label+"]";a.dataset.archive="companion";
        a.href=new URL(url,root).href;link.after(a);
     }
    """.replace("__CHOICES__",index)
    return script.replace(insert,insert+code), choices
