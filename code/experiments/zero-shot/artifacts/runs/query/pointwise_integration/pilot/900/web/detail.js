window.pointwisePrompts = {"A": "Please find the visual event described by the sentence '{query}', determining its starting and ending times. The format should be: 'The event happens in <start time> - <end time> seconds'.", "B": "Is the event described by '{query}' in progress at {t} seconds of the video? Answer with one word: yes, no, or unclear.", "C-single": "Is the event described by '{query}' in progress in this image? Answer with one word: yes, no, or unclear.", "C-grid": "This image is a 3 by 3 grid of consecutive video frames in time order from top left to bottom right. Is the event described by '{query}' in progress at the moment shown in the center cell? Answer with one word: yes, no, or unclear."};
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

(async()=>{
'use strict';
const $=id=>document.getElementById(id),root=$('app').dataset.root;
const get=async p=>{const r=await fetch(root+'/'+p,{cache:'no-store'});if(!r.ok)throw Error(p+' · HTTP '+r.status);return r.json()};
const fill=(el,arr)=>el.replaceChildren(...arr.map(([value,label])=>new Option(label,value)));
const txt=(id,t)=>{$(id).textContent=t};
const fmt=x=>x==null?'—':Number(x).toFixed(3),pp=x=>(x>=0?'+':'')+(x*100).toFixed(2);
const span=p=>p?p.map(x=>Number(x).toFixed(2).replace(/(\.\d)0$/, '$1')).join('–'):'—';
const keyOf=q=>q.sample_key;
function iou(a,b){return a&&b?Math.max(0,Math.min(a[1],b[1])-Math.max(a[0],b[0]))/Math.max(1e-12,Math.max(a[1],b[1])-Math.min(a[0],b[0])):0}
const [data,config,st,cur,readable]=await Promise.all([get('metadata/queries.json'),get('metadata/config.json'),get('metadata/status.json'),get('web/choices.json'),get('web/readable.json')]);
const final=cur.final, methods=config.methods;
const args=new URLSearchParams(location.hash.slice(1));let active=args.get('key')||(!final&&st.stage==='main'&&!st.smoke_included?keyOf(data[0]):cur.first)||keyOf(data[0]),serial=0,shown=[],memo=new Map();
const mode=()=>$('method').value;
const rows=new Map(data.map(q=>[keyOf(q),q]));
$('state').textContent=final?'평가 완료 · 17,100개 응답':'검증·실행 중 · '+st.completed.toLocaleString()+' / 17,100개 평가 응답';
for(const ds of [...new Set(data.map(x=>x.dataset))])$('dataset').add(new Option(ds,ds));
function sourceName(c){
 switch(c){
  case 'none': return 'A 재실행';
  case 'truth': return 'GT label';
  case 'own-single': return 'C-single label';
  case 'own-B': return 'B label';
  case 'own-single-prob': return 'C-single P(yes)';
  case 'decoy': return '가짜 span의 label';
  default: return 'GT label 반전 확률 '+c.slice(4)+'%';
 }
}
function methodName(m){
 const [type,c]=m.split('+');
 if(c==='none')return 'V+none · 영상과 query만 (A 재실행)';
 return (type==='V'?'V · 영상':'T · 길이')+' + '+sourceName(c)+' ('+m+')';
}
fill($('method'),methods.map(m=>[m,methodName(m)]));
$('method').value=methods.includes(args.get('method'))?args.get('method'):'V+own-single';
$('sort').disabled=$('filter').disabled=!final;
function pick(){
 const ds=$('dataset').value,filter=$('filter').value,order=$('sort').value,t=$('search').value.toLowerCase().trim();
 const mi=methods.indexOf(mode());
 const compare=q=>cur.scores[keyOf(q)][mi],delta=q=>compare(q)[0]-cur.scores[keyOf(q)][0][0];
 shown=data.filter(q=>(!ds||ds===q.dataset)&&[q.query,keyOf(q),q.video_path.split('/').pop()].join(' ').toLowerCase().includes(t));
 if(final){
  if(filter)shown=shown.filter(q=>({up:delta(q)>=.05-1e-12,down:delta(q)<=-.05+1e-12,near:Math.abs(delta(q))<.05-1e-12,fail:!compare(q)[1],parse:!compare(q)[2]})[filter]);
  if(order!=='order'){const score=q=>({gain:-delta(q),loss:delta(q),low:compare(q)[0],high:-compare(q)[0]})[order];shown.sort((a,b)=>score(a)-score(b))}
 }
 fill($('sample'),shown.map(q=>[keyOf(q),keyOf(q)+' · '+q.query]));
 if(!shown.some(q=>keyOf(q)===active))active=shown.length?keyOf(shown[0]):'';
 $('sample').value=active;show();
}
function jump(step){const i=$('sample').selectedIndex+step;if(i<0||i>=shown.length)return;active=keyOf(shown[i]);$('sample').value=active;show()}
$('prev').onclick=()=>jump(-1);$('next').onclick=()=>jump(1);
$('sample').onchange=()=>{active=$('sample').value;show()};
for(const id of ['dataset','filter','sort','method'])$(id).onchange=pick;
let timer;$('search').oninput=()=>{clearTimeout(timer);timer=setTimeout(pick,150)};
const video=$('video');
async function fetchAnswers(key){
 if(memo.has(key))return memo.get(key);
 const path=final?'checkpoints':(cur.smoke.includes(key)&&!st.completed&&st.stage!=='main'?'validation/smoke_1':'checkpoints');
 const pairs=await Promise.all(methods.map(async m=>{
  const r=await fetch(root+'/'+path+'/'+m+'/'+key+'.json',{cache:'no-store'});
  if(!r.ok){if(!final&&r.status===404)return [m,null];throw Error('응답을 읽지 못했습니다. '+m+' (HTTP '+r.status+')')}
  const row=await r.json(),recovered=readable[key]?.[m];
  if(path==='checkpoints'&&recovered){row.pair=recovered;row.valid=true}
  return [m,row];
 }));
 const result=Object.fromEntries(pairs);if(final)memo.set(key,result);
 return result;
}
// Read the selected timestamps from the recorded R1 span, including boundary runs.
function explainGrouping(block,rule,isScore){
 const intro='Temporal grouping (R1) · '+(isScore?'decision threshold는 50%입니다. 초과는 yes, 미만은 no, 정확히 50%는 unclear입니다. ':'');
 if(!rule.pair)return intro+'합이 양수인 연속 구간이 없어 span 없이 tIoU 0으로 채점했습니다.';
 const items=block.trimEnd().split('\n').slice(1).map((line,i)=>{
   const [time,value]=line.split('s: ');
   const weight=isScore?Math.sign(parseInt(value,10)-50):({yes:1,no:-1,unclear:0})[value];
   return {index:i+1,t:Number(time),weight};
 });
 const chosen=items.filter(x=>x.t>=rule.pair[0]&&x.t<=rule.pair[1]);
 const total=chosen.reduce((v,x)=>v+x.weight,0);
 const from=chosen[0].index,to=chosen[chosen.length-1].index;
 return intro+'yes +1, no −1, unclear 0을 더해 합이 가장 큰 '+(from===to?from:from+'~'+to)+'번 timestamp를 선택했습니다. 합은 '+total+', span은 '+span(rule.pair)+'초입니다.';
}
function updateLink(){
 const params=new URLSearchParams({key:active,method:mode()});
 if($('first-stage').open){
   params.set('stage','1');
   const time=$('fs-time');
   if(time)params.set('timestamp',time.selectedIndex+1);
 }
 const hash='#'+params.toString();
 history.replaceState(null,'',location.pathname+location.search+hash);
 $('permalink').href='../../viewer.html?view=pilot%2F900%2Fdetail.html'+hash;
 window.dispatchEvent(new Event('rollout:context'));
}
$('first-stage').addEventListener('toggle',updateLink);
$('first-stage').addEventListener('first-stage-time',updateLink);
async function show(){
 const id=++serial,key=active,q=rows.get(key),m=mode(),c=m.split('+')[1],idx=$('sample').selectedIndex;
 $('prev').disabled=idx<=0;$('next').disabled=idx+1>=shown.length;
 $('record').hidden=true;txt('count',(idx+1)+' / '+shown.length);video.pause();
 $('permalink').hidden=true;
 if(!q){txt('message','조건에 맞는 query가 없습니다. 검색어나 비교 필터를 조정하세요.');return}
 txt('message','응답을 읽고 있습니다.');
 try{
 const [ans,notes]=await Promise.all([fetchAnswers(key),c==='none'?Promise.resolve(''):fetch(root+'/notes/'+c+'/'+key+'.txt').then(r=>{if(!r.ok)throw Error('prompt에 넣은 frame-level label 또는 score를 불러오지 못했습니다.');return r.text()})]);
 if(serial!==id)return;
 window.showFirstStage(q);
 updateLink();
 const r=ans[m],a=ans['V+none'],rule=q.rules[c],score=x=>x?iou(x.pair,q.gt):null;
 txt('message',final?'':(st.stage==='main'||st.completed?'본 실행 진행 중입니다. 완료한 응답을 표시합니다.':'검증 중입니다. 아래는 smoke 응답이며 최종 결과는 아직 없습니다.'));
 txt('query',q.query);txt('identity',key+' · '+q.video_path.split('/').pop()+' · '+q.duration.toFixed(2)+'초');
 if(video.dataset.key!==key){video.src=q.media;video.dataset.key=key}
 const isScore=c==='own-single-prob',type=m[0],kind=isScore?'frame-level score':'frame-level label';
 const fromVideo=type==='V', info=fromVideo?'영상 전체':'영상 없이 길이 '+q.duration.toFixed(1)+'초';
 const source={
   'none':'영상 전체와 query',
   'own-single':'C-single · 각 timestamp에 가장 가까운 frame 1장으로 분류',
   'own-B':'B · 영상 전체와 timestamp를 보고 각 시점의 사건 진행 여부를 분류',
   'own-single-prob':'C-single · frame 1장마다 첫 token의 P(yes)를 계산',
   'truth':'GT 안의 timestamp는 yes, 나머지는 no',
   'decoy':'GT와 길이가 같고 겹침을 최소화한 가짜 span으로 label 생성',
 }[c]||'각 timestamp의 GT label을 '+c.slice(4)+'% 확률로 반전';
 txt('source',source);
 txt('processTitle',rule?'2차 prompt':'A 재실행');
 txt('process',rule?info+' + '+kind+' 64개를 담은 text + query':'추가 label이나 score 없이 시작과 끝을 직접 질문');
 txt('outputTitle',m+' · 모델 출력');
 txt('output',!r?'응답 대기':(r.pair?'응답에서 읽은 span '+span(r.pair)+'초':r.parse_ok?'유효하지 않은 span':'응답에서 span을 찾지 못함')+' · tIoU '+fmt(score(r)));
 txt('videoInfo','A와 V · 목표 2 FPS · '+q.hw.join(' × ')+' px · 두 frame씩 병합 / T · 영상 없음');
 get('compute_cost/inputs/'+key+'.json').then(v=>{if(id===serial)txt('videoInfo','원본 '+v.fps.toFixed(2)+' FPS · A와 V는 균등 sampling, 목표 2 FPS · 실제 입력 '+(v.packed/q.duration).toFixed(2)+' FPS ('+v.packed+'장, 반복 '+(v.packed-v.unique)+'장) · '+v.hw.join(' × ')+' px · 두 frame씩 병합 · T는 영상 없음')}).catch(()=>{});
 $('lanes').replaceChildren();
 const lane=(name,p,color)=>{
   const b=document.createElement('button');b.className='lane';b.disabled=!p;
   const label=document.createElement('span');label.textContent='● '+name;label.style.color=color;
   const bg=document.createElement('span');bg.className='track';const val=document.createElement('span');val.textContent=span(p);
   if(p){const bar=document.createElement('span');bar.className='bar';bar.style.cssText='left:'+100*p[0]/q.duration+'%;width:'+100*(p[1]-p[0])/q.duration+'%;background:'+color;bg.append(bar);b.onclick=()=>{video.currentTime=Math.min(q.duration,p[0]);video.play().catch(()=>{})}}
   b.append(label,bg,val);$('lanes').append(b);
 };
 lane('GT',q.gt,'#11755e');lane('A · 저장 결과',q.greedy,'#586779');lane('V+none · 재실행',a?.pair,'#394958');
 if(rule){
   if(c==='decoy')lane('가짜 span',q.decoy,'#923c88');
   lane('R1 · temporal grouping',rule.pair,'#7650a0');
   lane('V · 영상 포함',ans['V+'+c]?.pair,'#155b9a');
   lane('T · text만',ans['T+'+c]?.pair,'#a54c10');
 }
 $('ticks').replaceChildren(...[0,.5,1].map(v=>{const s=document.createElement('span');s.textContent=(v*q.duration).toFixed(1);return s}));
 txt('laneKey','A와 V+none은 Direct span generation입니다.'+(rule?' R1, V, T는 같은 '+sourceName(c)+' 64개를 사용합니다.':''));
 txt('difference',r&&a?m+' · tIoU '+fmt(score(r))+' · V+none 대비 '+pp(score(r)-score(a))+' pp'+(rule?' · R1의 tIoU '+fmt(rule.iou)+' · 모델과 R1의 span 간 tIoU '+fmt(iou(r.pair,rule.pair)):'')+(c==='decoy'?' · 모델과 가짜 span 간 tIoU '+fmt(iou(r.pair,q.decoy)):''):'아직 생성되지 않은 응답입니다.');
 txt('grouping',rule?explainGrouping(notes,rule,isScore):'');
 const tbody=$('scores');tbody.replaceChildren();
 for(const name of methods){
   const v=ans[name],tr=document.createElement('tr');
   tr.setAttribute('aria-selected',String(name===m));tr.tabIndex=0;
   tr.onclick=()=>{$('method').value=name;pick()};tr.onkeydown=e=>{if(e.key==='Enter')tr.click()};
   const reason=!v?'대기':!v.parse_ok?'파싱 실패':!v.valid?'구간 무효':!v.eos?'미종료 · 채점':v.pair[1]>q.duration?'길이 초과':'유효';
   for(const text of [name,span(v?.pair),fmt(score(v)),v&&a?pp(score(v)-score(a)):'—',reason]){const td=document.createElement('td');td.textContent=text;
     if(text===name){
       const detail=document.createElement('small');detail.textContent=sourceName(name.split('+')[1]);td.append(detail);
     }
     tr.append(td)}
   tbody.append(tr);
 }
 txt('parseHint',r?.valid?'아래 응답에서 채점에 사용한 span은 '+span(r.pair)+'초입니다. 명시된 구간이 없으면 파서가 설명에 나온 첫 두 시각을 사용합니다.':'');
 txt('selected',m+' · 모델 응답 원문');txt('answer',r?.raw??'생성 대기');
 txt('evidence',r?'입력 '+r.input_tokens.toLocaleString()+' token · 출력 '+r.ids.length+' token · 응답에 배분한 forward 시간 '+r.seconds.toFixed(3)+'초':'');
 $('notePanel').hidden=!rule;
 txt('noteTitle','prompt에 text로 넣은 '+kind+' 64개');
 txt('noteHint',rule?(isScore?'P(yes)를 정수 %로 반올림했습니다. R1을 위해 변환한 label 중 ':'64개 label 중 ')+rule.errors+'개가 GT label과 다릅니다.':'');
 txt('notes',notes);
 const prompt=config.prompts[type].replace('{D:.1f}',q.duration.toFixed(1)).replace('{block}',()=>notes).replace(fromVideo?'{}':'{query}',()=>q.query);
 txt('promptText',prompt);
 txt('baseline','A · 저장 결과 · tIoU '+fmt(q.greedy_iou)+'\n'+q.greedy_answer+'\n\nV+none · 재실행 · tIoU '+fmt(score(a))+'\n'+(a?.raw??'대기'));
 $('permalink').hidden=false;
 $('record').hidden=false;
 }catch(err){if(serial===id)txt('message',err.message)}
}
pick();
})().catch(err=>{document.getElementById('message').textContent=err.message});

