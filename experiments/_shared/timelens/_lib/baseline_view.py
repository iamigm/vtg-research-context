from pathlib import Path
MEDIA=Path(__file__).resolve().parents[3]/"similarity/artifacts/runs/frame_query/cosine_2fps/full/9404"
HTML = r'''<!doctype html>
<html lang="ko" data-experiment-detail data-family-default>
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Charades-TimeLens · pilot @count@ query · 구간 비교</title>
<link rel="stylesheet" href="@baseline.css@">
<script defer src="@baseline.js@"></script></head>
<body>
<main id="comparison" data-sources="@sources.json@">
<div class="title">
  <h1>Charades-TimeLens <span>pilot @count@ query</span></h1>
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
      <thead><tr><th>전체 @count@</th><th>mIoU</th><th>R@0.3</th><th>R@0.5</th><th>R@0.7</th></tr></thead>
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
