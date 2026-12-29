(() => {
  'use strict';

  const initial = new URLSearchParams(location.hash.slice(1));
  let openLinkedSample = initial.get('stage') === '1';
  let linkedTime = null;
  const el = id => document.getElementById(id);
  const panel = el('first-stage');
  const body = el('first-stage-body');
  const source = new URL(el('app').dataset.root + '/../../../pointwise_probe/pilot/900/probes/', document.baseURI);
  const methods = [
    ['B', 'Frame-level classification, full-video context'],
    ['C-single', 'Frame-level classification, single-frame context'],
    ['C-grid', 'Frame-level classification, local-grid context']
  ];
  const size = 64;
  const weight = label => label === 'yes' ? 1 : label === 'no' ? -1 : 0;
  const seconds = x => Number(x.toFixed(3)).toString();
  const span = pair => pair ? pair.map(seconds).join('–') + '초' : 'span 없음';
  const contains = (pair, t) => pair[0] <= t && t <= pair[1];

  function iou(pair, gt) {
    if (!pair) return 0;
    const overlap = Math.max(0, Math.min(pair[1], gt[1]) - Math.max(pair[0], gt[0]));
    return overlap / (Math.max(pair[1], gt[1]) - Math.min(pair[0], gt[0]));
  }

  // Match pointwise_probe_core.best_run and run_interval on the saved, rounded timestamps.
  function group({times, answer, duration}) {
    let best = null;
    for (let start = 0; start < size; start++) {
      let sum = 0;
      for (let end = start; end < size; end++) {
        sum += weight(answer[end]);
        if (sum > 0 && (!best || sum > best.sum ||
            (sum === best.sum && end - start > best.end - best.start))) {
          best = {start, end, sum};
        }
      }
    }
    if (!best) return null;
    const {start, end} = best;
    const midpoint = i => (times[i] + times[i + 1]) / 2;
    const formula = i => '(' + times[i].toFixed(1) + ' + ' + times[i+1].toFixed(1) + ') ÷ 2';
    best.pair = [start === 0 ? 0 : midpoint(start - 1), end === size - 1 ? duration : midpoint(end)];
    best.left = start === 0 ? '영상 시작' : formula(start - 1);
    best.right = end === size - 1 ? '영상 끝' : formula(end);
    return best;
  }

  function explanation(run) {
    if (!run) return '합이 양수인 연속 구간이 없어 tIoU를 0으로 채점했습니다.';
    const indices = run.start === run.end ? String(run.start + 1) : (run.start + 1) + '–' + (run.end + 1);
    return indices + '번 · 합 +' + run.sum +
      '\n시작 ' + run.left + ' = ' + seconds(run.pair[0]) + '초' +
      '\n끝 ' + run.right + ' = ' + seconds(run.pair[1]) + '초';
  }

  // The two PNGs are the original model inputs, including padding and any empty cells.
  function inputInspector(q, pick, times) {
    const box = el('fs-inputs');
    const root = new URL('../', source);
    let observations, revision = 0;
    const inputs = [['C-single', 'single'], ['C-grid', 'grid']];
    async function readObservations() {
      const response = await fetch(new URL('observations/' + encodeURIComponent(q.sample_key) + '.json', root));
      if (!response.ok) throw Error();
      const data = await response.json();
      if (data.sample_key !== q.sample_key || !times.every((t, i) => data.times[i] === t)) throw Error();
      return data.observations;
    }
    function showImage(slot, obs, id, name, t) {
      const error = () => { slot.textContent = id + '의 입력 이미지를 불러올 수 없습니다.'; };
      if (obs?.seconds !== t || !/^media\/observations\/[0-9a-f]{2}\/[0-9a-f]{64}\.png$/.test(obs.image)) {
        error();
        return;
      }
      const url = new URL(obs.image, root);
      const link = document.createElement('a');
      link.href = url.href;
      link.target = '_blank';
      link.rel = 'noopener';
      const img = document.createElement('img');
      img.id = 'fs-' + name + '-image';
      img.alt = id + ' · ' + t.toFixed(1) + '초 실제 입력 이미지 원본 열기';
      img.onerror = () => { if (slot.contains(img)) error(); };
      link.append(img);
      const caption = document.createElement('div');
      caption.className = 'key';
      const center = obs.center_pts == null ? '중앙 frame 없음' :
        (name === 'grid' ? '가운데 칸 ' : '원본 frame ') + seconds(obs.center_pts) + '초';
      caption.textContent = center + ' · ' + obs.hw[1] + ' × ' + obs.hw[0] + ' px' +
        (name === 'grid' ? ' · ' + obs.filled + '/9칸 사용' : '');
      slot.replaceChildren(link, caption);
      img.src = url.href;
    }
    async function refresh() {
      if (!box.open || !box.isConnected) return;
      const ticket = ++revision;
      const i = pick.selectedIndex, t = times[i];
      for (const [id, name] of [['A', 'a'], ['B', 'b'], ...inputs]) {
        const template = window.pointwisePrompts?.[id];
        el('fs-prompt-' + name).textContent = template
          ? template.replace(/\{query\}|\{t\}/g, key => key === '{query}' ? q.query : t.toFixed(1))
          : '질문 원문을 불러올 수 없습니다.';
      }
      const slots = inputs.map(([, name]) => el('fs-' + name + '-preview'));
      for (const slot of slots) slot.textContent = '입력 이미지를 읽고 있습니다.';
      let data;
      try {
        observations ??= readObservations();
        data = await observations;
      } catch {
        if (ticket !== revision || !box.isConnected) return;
        observations = null;
        for (const slot of slots) slot.textContent = '이미지 정보를 불러올 수 없습니다. 다시 펼쳐 주세요.';
        return;
      }
      if (ticket !== revision || !box.isConnected || !box.open) return;
      inputs.forEach(([id, name], k) => showImage(slots[k], data?.[id]?.[i], id, name, t));
    }
    box.addEventListener('toggle', refresh);
    return refresh;
  }

  function render(q, records) {
    const times = records[0].times;
    body.innerHTML = `
      <p class="key">A는 영상과 query로 span을 한 번에 생성합니다. B와 두 C 조건은 timestamp마다 독립적으로 질문합니다. 첫 token으로 정한 label 64개에 temporal grouping(R1)을 적용합니다. C-grid는 1차에서만 비교합니다.</p>
      <div class="fs-pick">
        <label for="fs-time">Timestamp</label>
        <button type="button" id="fs-prev" aria-label="이전 timestamp">←</button>
        <select id="fs-time"></select>
        <button type="button" id="fs-next" aria-label="다음 timestamp">→</button>
        <span id="fs-gt" role="status"></span>
      </div>
      <table id="fs-results" aria-label="1차 조건별 선택 시각의 label과 score, 전체 예측 span">
        <thead><tr>
          <th scope="col">1차 조건</th>
          <th scope="col">선택 시각의 label</th>
          <th scope="col">P(yes)</th>
          <th scope="col">최종 span</th>
          <th scope="col">tIoU</th>
          <th scope="col">Span을 만든 과정</th>
        </tr></thead>
        <tbody></tbody>
      </table>
      <p class="key">선택한 시각의 frame-level score는 P(yes)입니다. R1은 label을 yes +1, no −1, unclear 0으로 바꿔 합이 가장 큰 연속 구간을 고릅니다. 합이 같으면 더 길고, 길이도 같으면 더 이른 구간을 고릅니다. 양끝은 이웃한 timestamp의 중간값이며 단위는 초입니다.</p>
      <details id="fs-inputs">
        <summary>이 시각의 실제 입력과 질문</summary>
        <p class="key">C-single과 C-grid의 가운데 칸은 같은 원본 frame입니다. 이미지를 누르면 모델에 제공한 크기로 열립니다. 회색 빈 칸은 중복되거나 영상 범위를 벗어난 frame 등 사용할 수 없는 위치입니다.</p>
        <div class="fs-input-grid">
          <div><strong>C-single · frame 한 장</strong>
            <div id="fs-single-preview"></div><p id="fs-prompt-single" lang="en"></p></div>
          <div><strong>C-grid · 앞뒤 ±0.5초의 3×3 grid</strong>
            <div id="fs-grid-preview"></div><p id="fs-prompt-grid" lang="en"></p></div>
          <div><strong>A · 영상 전체와 span 질문</strong><p id="fs-prompt-a" lang="en"></p></div>
          <div><strong>B · A와 같은 영상과 선택 시각의 질문</strong><p id="fs-prompt-b" lang="en"></p></div>
        </div>
      </details>`;
    const table = el('fs-results');
    const headers = [...table.tHead.rows[0].cells].map(cell => cell.textContent);
    function addRow(id, name, pair, score, process) {
      const row = table.tBodies[0].insertRow();
      const title = document.createElement('th');
      title.scope = 'row';
      const tag = document.createElement('strong');
      tag.textContent = id;
      title.append(tag, document.createTextNode(name));
      row.append(title);
      for (const text of ['해당 없음', '—', span(pair), score.toFixed(3), process]) {
        const cell = row.insertCell();
        cell.dataset.field = headers[cell.cellIndex];
        cell.textContent = text;
      }
      return row;
    }
    addRow('A', 'Direct span generation', q.greedy, q.greedy_iou,
      '저장한 응답 문장에서 시작과 끝을 읽습니다.\n' + q.greedy_answer);
    const entries = records.map((record, i) => {
      const run = group(record);
      const row = addRow(...methods[i], run?.pair, iou(run?.pair, q.gt), explanation(run));
      return {record, run, row};
    });

    const pick = el('fs-time');
    times.forEach((t, i) => pick.add(new Option((i + 1) + ' / 64 · ' + t.toFixed(1) + '초', i)));
    // Start close to the event even when no sampled timestamp falls inside GT.
    const first = times.findIndex(t => contains(q.gt, t));
    pick.selectedIndex = first >= 0 ? first : times.reduce((best, t, i) =>
      Math.abs(t - q.gt[0]) < Math.abs(times[best] - q.gt[0]) ? i : best, 0);
    if (linkedTime?.key === q.sample_key) {
      pick.selectedIndex = linkedTime.number - 1;
      linkedTime = null;
      requestAnimationFrame(() => panel.scrollIntoView({block: 'start'}));
    }
    const refreshInputs = inputInspector(q, pick, times);
    function update() {
      const i = pick.selectedIndex, t = times[i];
      panel.dispatchEvent(new Event('first-stage-time'));
      refreshInputs();
      el('fs-prev').disabled = i === 0;
      el('fs-next').disabled = i === size - 1;
      el('fs-gt').textContent = 'GT ' + span(q.gt) + ' · ' + t.toFixed(1) + '초의 GT label ' +
        (contains(q.gt, t) ? 'yes' : 'no');
      for (const {record, run, row} of entries) {
        const selected = run && run.start <= i && i <= run.end;
        row.cells[1].textContent = record.answer[i] + (selected ? ' · R1 포함' : ' · R1 제외');
        row.cells[2].textContent = (record.p_yes[i] * 100).toFixed(2) + '%';
      }
    }
    pick.onchange = update;
    el('fs-prev').onclick = () => { pick.selectedIndex--; update(); };
    el('fs-next').onclick = () => { pick.selectedIndex++; update(); };
    update();
  }

  let current = null, request = null, displayed = null;
  async function load() {
    if (!panel.open || !current || request || displayed === current.sample_key) return;
    const q = current;
    const controller = new AbortController();
    request = controller;
    body.textContent = '1차 결과를 읽고 있습니다.';
    body.setAttribute('aria-busy', 'true');
    try {
      const records = await Promise.all(methods.map(async ([id]) => {
        const url = new URL(id + '/' + encodeURIComponent(q.sample_key) + '.json', source);
        const response = await fetch(url, {signal: controller.signal});
        if (!response.ok) throw Error();
        const record = await response.json();
        if (record.sample_key !== q.sample_key || record.condition !== id || record.duration !== q.duration ||
            ![record.times, record.answer, record.p_yes].every(a => Array.isArray(a) && a.length === size) ||
            record.times.some((t, i) => !Number.isFinite(t) || (i > 0 && t <= record.times[i - 1])) ||
            record.answer.some(v => !['yes', 'no', 'unclear'].includes(v)) ||
            record.p_yes.some(v => !Number.isFinite(v) || v < 0 || v > 1)) throw Error();
        return record;
      }));
      if (request !== controller) return;
      if (records.some(r => r.times.some((t, i) => t !== records[0].times[i]))) throw Error();
      render(q, records);
      displayed = q.sample_key;
    } catch {
      if (request !== controller) return;
      body.textContent = '같은 query의 1차 결과 세 개를 확인할 수 없습니다. ';
      const retry = document.createElement('button');
      retry.type = 'button';
      retry.textContent = '다시 불러오기';
      retry.onclick = load;
      body.append(retry);
    } finally {
      if (request === controller) {
        request = null;
        body.removeAttribute('aria-busy');
      }
    }
  }

  window.showFirstStage = q => {
    if (current?.sample_key !== q?.sample_key) {
      request?.abort();
      request = displayed = null;
      body.replaceChildren();
      body.removeAttribute('aria-busy');
    }
    current = q;
    if (openLinkedSample && q) {
      openLinkedSample = false;
      if (!initial.has('key') || initial.get('key') === q.sample_key) {
        const n = Number(initial.get('timestamp'));
        if (Number.isInteger(n) && n >= 1 && n <= size) linkedTime = {key: q.sample_key, number: n};
        panel.open = true;
      }
    }
    load();
  };
  panel.addEventListener('toggle', load);
})();
