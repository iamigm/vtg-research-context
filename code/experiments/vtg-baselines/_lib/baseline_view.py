"""Render the fixed Charades-TimeLens cohort from verified, in-place evaluation files."""
from __future__ import annotations

import json
import math
import itertools
import os
import re
from pathlib import Path
from urllib.parse import quote

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent
FAMILY = Path("grounding/gt_sft")
SCOPE = Path("pilot/96")
RESULT = PROJECT / "results" / FAMILY
OUT = RESULT / SCOPE
RUN = PROJECT / "artifacts/runs" / FAMILY / SCOPE
MEDIA = SHARED / "similarity/artifacts/runs/frame_query/cosine_2fps/full/9404"
LIB = Path(__file__).resolve().parent


def write(path, data):
    if not path.resolve().is_relative_to(PROJECT):
        raise ValueError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.pending")
    try:
        tmp.write_bytes(data if isinstance(data,bytes) else data.encode())
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def href(path):
    if not path.resolve().is_relative_to(SHARED):
        raise ValueError(path)
    return quote(os.path.relpath(path, OUT), safe="/")


def load_rows(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    assert len(rows) == len(set(r["sample_key"] for r in rows)) == 96, path
    for r in rows:
        assert math.isfinite(r["duration"]) and r["duration"] > 0
        assert len(r["gt"]) == 2 and r["gt"][0] < r["gt"][1], r["sample_key"]
        assert 0 <= r["free"]["iou"] <= 1
    return rows


def comparison(methods):
    """Use the report scorer, rounding and video-level bootstrap for every pair."""
    from baseline_report import digest, fmt, paired_metrics, pc, score_response, summarize
    sources, observations, pairs = [], [], []
    for m in methods:
        obs = []
        for r in m["rows"]:
            v = score_response(r["free"], r["gt"], r["duration"], r["sample_key"])
            obs.append(dict(v, sample_key=r["sample_key"], video_id=r["video_id"]))
        stats = summarize(m["id"], obs)
        sources.append(dict(id=m["id"], label=m["label"], file=href(m["path"]),
                            sha256=digest(m["path"]),
                            values=[pc(stats[k]) for k in ("miou","r03","r05","r07")]))
        observations.append(obs)
    for i,j in itertools.combinations(range(len(methods)),2):
        changes, _, _ = paired_metrics(observations[i], observations[j])
        for a,b,sign in ((i,j,1),(j,i,-1)):
            ends = sorted(sign*changes[0][k] for k in ("ci_low","ci_high"))
            pairs.append(dict(left=a, right=b, delta=[fmt(sign*x["delta"],signed=True)
                              for x in changes[:4]], ci=[fmt(n,3) for n in ends]))
    return sources, pairs


def sources():
    from baseline_pairs import validated_methods
    methods = validated_methods()
    models, pairs = comparison(methods)
    base = methods[0]["rows"]
    catalog = json.loads((MEDIA / "media_manifest.json").read_text())
    media = {}
    for r in base:
        video_id = r["video_id"]
        assert re.fullmatch(r"[A-Za-z0-9_-]+", video_id)
        source = "/data/video/MR/TimeLens/TimeLens-Bench/videos/charades/" + video_id + ".mp4"
        ref = catalog[source]
        name = Path(ref["media"]).name
        mp4 = MEDIA / "media" / name
        assert re.fullmatch(r"[0-9a-f]+\.mp4", name) and ref["source"] == source
        assert ref["codec"] == "h264" and ref["conversion"].startswith("stream copy")
        assert abs(r["duration"] - ref["duration"]) <= .01, video_id
        assert mp4.is_file() and mp4.stat().st_size == ref["size"], video_id
        media[video_id] = href(mp4)
    return dict(methods=models, pairs=pairs, media=media, queries=len(base))


def generate():
    index = sources()
    web = RUN / "web"
    page = HTML
    for name, data in (("baseline.css", (LIB/"baseline_view.css").read_text()),
                       ("baseline.js", (LIB/"baseline_view.js").read_text()), ("sources.json", encode(index))):
        write(web / name, data)
        page = page.replace("@" + name + "@", href(web / name))
    write(OUT / "detail.html", page)
    return index


HTML = r'''<!doctype html>
<html lang="ko" data-experiment-detail data-family-default>
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Charades-TimeLens · pilot 96 query · 구간 비교</title>
<link rel="stylesheet" href="@baseline.css@">
<script defer src="@baseline.js@"></script></head>
<body>
<main id="comparison" data-sources="@sources.json@">
<div class="title">
  <h1>Charades-TimeLens <span>pilot 96 query</span></h1>
  <div id="scope"></div>
</div>
<p id="status" role="status">평가 결과를 확인하고 있습니다.</p>
<div id="layout" hidden>
<aside>
  <section class="overview">
    <div class="pair">
      <label><span class="key ref">기준</span><select id="reference" aria-label="기준 방법"></select></label>
      <button id="swap" title="기준과 비교 방법 바꾸기" aria-label="기준과 비교 방법 바꾸기">⇄</button>
      <label><span class="key test">비교</span><select id="candidate" aria-label="비교 방법"></select></label>
    </div>
    <table id="scores" aria-label="pilot 전체 지표와 차이">
      <thead><tr><th>전체 96</th><th>mIoU</th><th>R@0.3</th><th>R@0.5</th><th>R@0.7</th></tr></thead>
      <tbody></tbody>
    </table>
    <div class="row small"><span>Δ = 비교 − 기준</span><span id="ci"></span></div>
  </section>
  <section class="selection" aria-label="query 탐색">
    <div class="row finder">
      <input type="search" aria-label="query 검색" id="search" placeholder="query, video ID 검색" autocomplete="off">
      <select id="sort" aria-label="정렬"><option value="original">평가 순서</option><option value="desc">상승 폭 순</option>
      <option value="asc">하락 폭 순</option><option value="video">video ID 순</option></select>
      <button id="reset" type="button" title="검색과 정렬, 필터 초기화">초기화</button>
    </div>
    <div class="filters" aria-label="IoU 변화로 필터링">
      <div id="quick"></div>
      <select id="filter" aria-label="변화 필터">
        <option value="all">전체</option><option value="gain">상승</option><option value="loss">하락</option>
        <option value="tie">동률</option><option value="correct">@0.5 교정</option><option value="damage">@0.5 훼손</option>
        <option value="invalid">무효 응답</option><option value="over">영상 길이 초과</option>
      </select>
    </div>
    <div class="list-head row"><span id="count" aria-live="polite"></span><span>ΔIoU</span></div>
    <div id="samples" aria-label="query 목록"></div>
    <div class="pager">
      <select id="picker" aria-label="query 선택"></select>
      <button id="prev" aria-label="이전 query">←</button><strong id="position"></strong>
      <button id="next" aria-label="다음 query">→</button>
    </div>
  </section>
</aside>
<section id="detail">
  <div class="row small"><span id="id"></span><span id="delta"></span></div>
  <h2 id="query" lang="en"></h2>
  <video id="video" controls playsinline muted preload="metadata" aria-label="평가 영상"></video>
  <div id="videoError" role="alert" hidden>영상을 열 수 없습니다. 아래 영상 링크를 확인하세요.</div>
  <div class="row small guide"><span>막대를 누르면 해당 구간이 재생됩니다.</span><span id="clock"></span></div>
  <div id="lanes"></div>
  <p class="small" id="hint"></p>
  <div id="answers"></div>
  <div class="footer row"><nav id="links" aria-label="원자료"></nav><button id="export">선택한 query CSV</button></div>
</section>
<section id="empty" hidden>조건과 일치하는 query가 없습니다.</section>
</div>
</main>
</body></html>'''
