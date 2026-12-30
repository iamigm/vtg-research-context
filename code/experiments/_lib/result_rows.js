/* Reorder predictions in the view only. No assumptions about the model's ranking. */
(() => {
  'use strict';
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = new URL('result_rows.css', document.currentScript.src);
  document.head.append(css);

  const path = decodeURIComponent(location.pathname).split('/results/').pop();
  const route = path.replace(/\/(pilot|full)\/\d+\//, '/$1/');
  const scope = location.pathname.split('/results/')[0].split('/').pop() + '/' + route;
  // Carry forward per-view row preferences when the zero-shot topic changes.
  const previousScope = scope.replace(
    /^zero-shot\/(?:search|attribution|intervention)\/(?=(?:event_tree_search|temporal_mode_search|probability_budget|greedy_attribution|oracle_switch(?:_controls)?)\/)/,
    'zero-shot/rollout/');
  const states = new Map();
  const memory = new Map();
  const text = node => node?.textContent.trim().replace(/\s+/g, ' ') || '';
  const el = (tag, cls, label) => {
    const n = document.createElement(tag);
    n.className = cls;
    if (label) n.textContent = label;
    return n;
  };
  function button(cls, label, value) {
    const b = el('button', cls, value);
    b.type = 'button';
    b.title = label;
    b.setAttribute('aria-label', label);
    return b;
  }
  function read(key) {
    if (memory.has(key)) return memory.get(key);
    try {
      const raw = localStorage.getItem(key);
      const value = JSON.parse(raw === null && previousScope !== scope
        ? localStorage.getItem(key.replace(scope, previousScope)) : raw);
      if (Array.isArray(value) && value.every(k => typeof k === 'string')) return value;
    } catch {}
    return [];
  }
  function ordered(rows, ids) {
    const positions = new Map(ids.map((key, i) => [key,i]));
    const pos = r => positions.get(r.key) ?? Infinity;
    return [...rows].sort((a, b) => pos(a) - pos(b));
  }
  function save(state, items) {
    const {key} = state;
    const reset = !items;
    // Preserve omitted slots, e.g. the decoy row when switching note conditions.
    let ids = [];
    if (!reset) {
      const next = items.map(x => x.key);
      const visible = new Set(next);
      let i = 0;
      ids = read(key).map(id => visible.has(id) ? next[i++] : id).concat(next.slice(i));
    }
    memory.set(key, ids);
    try {
      if (reset) localStorage.removeItem(key);
      else localStorage.setItem(key, JSON.stringify(ids));
      if (previousScope !== scope) localStorage.removeItem(key.replace(scope, previousScope));
    } catch {}
    for (const s of states.values()) if (s.key === key) apply(s);
  }

  // One rule per comparison type. Only direct children move; the axis, legend,
  // sampling controls, sample lists, and numeric sorting/ranking are not rows.
  const rules = [];
  function add(host, selector, id, title, kind = 'timeline') {
    rules.push({host,selector,id,title,kind});
  }
  add('#lanes', '.lane:not(.axis,.time-heading):not(:has(> .axis))', 'intervals', '정답과 예측 구간');
  add('#extra-lanes', '.lane', 'extra', '추가 조건');
  add('#tracks', '.trackrow', 'tracks', '입력 순서별 구간');
  add('#timeline:not(canvas)', '.timeline-row, .timeline', 'timeline', '정답과 예측 구간');
  add('.case-overview > div:has(> .timeline-row)', '.timeline-row', 'oracle', '정답과 예측 구간');
  add('#gt-comparison', '.gt-compare-row', 'gt', 'GT와 예측 비교');
  add('.mode-time-board', '.mode-time-row:not(.time-axis), details.mode-group', 'mode', 'Mode와 후보 구간');
  add('tbody#scores, tbody#pred', 'tr', 'methods', '조건별 예측', 'table');
  add('table#methods-table > tbody,table#all-scores > tbody','tr','board','방법별 성능','table');
  add('table#scores > tbody','tr','pair','선택한 방법','table');
  add('table#fs-results > tbody','tr','first-stage','1차 조건별 예측','table');
  add('table.query-controls > tbody', 'tr', 'query-controls', '입력 조건별 예측', 'table');
  add('#answers', '.answer', 'answers', '방법별 응답', 'cards');
  add('#answerComparison', '.answer', 'raw', '분기 전후 응답', 'cards');
  add('#answer-cards', 'div', 'predictions', '응답 비교', 'cards');
  add('.columns:has(> .pred)', '.pred', 'input', '입력 순서별 결과', 'cards');
  add('.query-overview', 'span', 'oracle-values', '정답과 예측', 'cards');
  add('.sample-result-summary', '.result-value-card, .answer-card', 'token', '응답과 정답 구간', 'cards');
  add('#caseContext', 'span', 'case', '구간과 점수', 'cards');
  add('#comparison:has(> .map-card)', '.map-card', 'maps', '시각화 결과', 'cards');
  add('#arm .cards:has(> .branchcard)', '.branchcard', 'interpretations', '해석별 예측', 'cards');
  add('.fork-responses', '.fork-response', 'fork', '분기 응답', 'cards');
  if (path.includes('/event_tree_search/')) add('#content > .cards', '.card', 'events', '사건 구간', 'cards');
  if (path.includes('/temporal_mode_search/')) {
    add('.mode-grid', 'article.mode', 'modes', 'Mode별 구간', 'cards');
    add('.mode-group tbody', 'tr', 'mode-candidates', '후보별 구간', 'table');
  }
  add('#query-budget > tbody','tr','budgets','예산별 결과','table');
  add('tbody#candidates, tbody#reviews, tbody#pairs, tbody#path-rows', 'tr', 'candidates', '후보별 결과', 'table');
  if (path.startsWith('token_attention/mtla/') && path.includes('/dynamics/'))
    add('svg#raw,svg#norm', 'text', 'attention', 'GT와 예측 구간', 'svg');
  if (path.includes('/stochastic/')) add('#details', '.ro-stat', 'rollout-summary', '정답과 예측 구간','cards');
  // Tables without stable ids are recognized by the interval heading, never by
  // the mere presence of a numeric score (e.g. sorted populations and tokens).
  add('table:not([id]) > tbody:not([id])', 'tr', 'interval-table', '후보 구간', 'table');
  // Shared opt-in for new viewers with custom markup.
  add('[data-result-order]', '[data-result-row]', 'custom', '결과 비교');

  function describe(host, rule, nodes) {
    const used = new Map();
    let group = '', previous = '', header = null;
    return nodes.map((node,i) => {
      let label = '', key = '', prefix = '';
      const first = node.firstElementChild;
      const prior = node.previousElementSibling;
      if (prior?.matches('.arm-label')) {header=prior;group=text(prior);}
      if (rule.kind === 'table') {
        label = text(first);
        if (host.id==='scores' && first.firstChild?.nodeType===Node.TEXT_NODE)
          label=text(first.firstChild);
        if (rule.id==='board') {
          const pick = first.querySelector('button');
          label = text(pick) || label;
          key = node.dataset.method || pick?.dataset.method || label;
          const caption=text(first.querySelector('.group-caption'));
          if (caption) group=caption;
          if (group) prefix=group;
        }
        if (rule.id==='first-stage') label=text(first.querySelector('strong')) || label;
        if (['candidates','mode-candidates','interval-table'].includes(rule.id))
          label = (i+1)+' · '+label + '  ' + text(node.cells[1]);
        else key ||= label;
      } else if (rule.kind === 'svg') {
        label = key = text(node);
      } else if (rule.kind === 'cards') {
        label = text(node.querySelector('h2,h3,h4,b,strong,small') || first || node);
        if (node.matches('.mode')) label = text(node).slice(0,58);
        if (['case','oracle-values'].includes(rule.id)) label = text(node);
      } else {
        const name = node.querySelector('.timeline-label > span, .gt-label, .mode-label') || first;
        label = text(name).replace(/^●\s*/,'');
        if (node.matches('details.mode-group')) label = text(node.querySelector('summary')).slice(0,60);
        if (node.matches('.strip')) {
          prefix = previous;
          key = 'probes:' + previous;
        } else if (node.dataset.code) {
          key = node.dataset.code;
          if (group && group.length < 32) prefix = group;
          previous = label;
        } else if (rule.id === 'intervals' && path.includes('/pointwise_integration/')) {
          if (/^(저장 Greedy|A · 저장)/.test(label)) key='stored';
          else if (/^(A 재실행|V\+none)/.test(label)) key='rerun';
          else if (/^가짜/.test(label)) key='decoy';
          else key=label.split(/[ +]/)[0];
        } else if (node.style.getPropertyValue('--color')) {
          key = node.style.getPropertyValue('--color');
        }
        if (prefix && first) first.dataset.roContext = prefix;
        key = node.dataset.resultRow || key;
      }
      const base = key || 'slot-' + i;
      const count = used.get(base) || 0;
      used.set(base,count+1);
      return {node, header, section:group, name:label || text(node), parent:node.matches('.strip') ? previous : '', key:count ? base+'#'+count : base,
        label:((prefix ? prefix+' · ' : '')+(label || text(node) || '결과 '+(i+1))).slice(0,110)};
    });
  }

  // Use method names, not timestamps, scores or the current sample's predictions.
  const collator = new Intl.Collator('en', {numeric:true, sensitivity:'base'});
  function orderInfo(host, rule, row, index) {
    const {node, header} = row, data = node.dataset;
    let name = data.resultName || row.name;
    let group = data.resultGroup ?? data.group ?? row.section ?? text(header);
    let id = data.resultRow || data.code || data.candidate || data.pathId || node.id || row.key;
    let parent = data.resultParent || data.parentId || data.parent || row.parent;
    const ranked = ['candidates','mode-candidates','interval-table'].includes(rule.id);
    if (data.candidate && node.cells) {
      // The deterministic explorer displays "candidate / parent" in column one.
      parent ||= text(node.cells[0]).match(/\/\s*(\d+)$/)?.[1];
      name = data.candidate;
    } else if (data.pathId && node.cells) {
      parent ||= text(node.cells[1]).match(/^#(\d+)\b/)?.[1];
      name = data.pathId;
    } else if (ranked) {
      // These are already ranked outputs with no stable method name.
      name = String(index+1);
    } else if ((host.id==='scores' || host.id==='method') && /^[VT]\+/.test(name)) {
      const [input, condition]=name.split('+');
      group=input;
      name=condition;
      if (/^flip\d+$/.test(name)) parent=input+'+truth';
      if (name==='own-single-prob') parent=input+'+own-single';
    } else if (rule.id==='intervals' && path.includes('/pointwise_integration/')) {
      if (row.key==='rerun') parent='stored';
      if (row.key==='decoy') parent='GT';
    } else if (rule.id==='menu' && host.id==='decoding-path') {
      parent = name.match(/부모\s*#(\d+)/)?.[1];
      name = id;
    } else if (rule.id==='menu' && host.id==='run') {
      const arm=name.match(/^(.*?)\s+(학습 전|epoch\s*\d+)/i);
      if (arm) {group=arm[1];name=arm[2];}
    } else if (rule.id==='menu' && ['ref','vs'].includes(host.id)) {
      group = id.split('_')[0];
    } else if (node.matches('details.mode-group')) {
      group = data.modeGroup?.split(':')[0] || 'mode';
      name = data.modeGroup || name;
    } else if (rule.id==='modes') {
      name=text(node.querySelector('h3,h4,b,strong')) || name;
    }
    // Drop variable values appended to an otherwise constant row title.
    name = name.replace(/\s+·?\s*(?:\[?\d+(?:\.\d+)?\s*(?:–|—|,)|IoU\s+[\d.]).*$/i,'').trim();
    const reference=/^(?:GT|정답(?: 구간)?|정답 GT)(?:$|\s*[\[·])/i.test(name);
    const baseline=/^(?:학습 전|초기 예측|첫 예측|기존 Single|Zero-shot|GT-SFT|greedy(?: 응답)?|baseline)(?:$|\s+[·(])/i.test(name);
    let priority=reference ? 0 : 3;
    if (baseline) priority=/^GT-SFT\b/i.test(name) ? 2 : 1;
    return {row,index,id:String(id),group,name,parent,priority,children:[]};
  }

  function defaultOrder(host, rule, rows) {
    const items=rows.map((r,i)=>orderInfo(host,rule,r,i));
    const groups=new Map();
    const byId=new Map(items.map(item=>[item.id,item]));
    // A child with no group annotation inherits its declared parent's group.
    for (const item of items) {
      const seen=new Set([item]);
      let ancestor=byId.get(item.parent);
      while (!item.group && ancestor && !seen.has(ancestor)) {
        seen.add(ancestor);
        item.group=ancestor.group;
        ancestor=byId.get(ancestor.parent);
      }
      if (!groups.has(item.group)) groups.set(item.group,[]);
      groups.get(item.group).push(item);
    }
    const result=[];
    const compare=(a,b)=>a.priority-b.priority || collator.compare(a.name,b.name) || a.index-b.index;
    const blocks=[...groups];
    // The training registry fixes the order of method groups.
    if (rule.id!=='board') blocks.sort(([a],[b])=>collator.compare(a,b));
    for (const [,members] of blocks) {
      const aliases=new Map();
      for (const item of members) {
        aliases.set(item.name,item);
        aliases.set(item.row.key,item);
      }
      const roots=[];
      for (const item of members) {
        let parent=byId.get(item.parent) || aliases.get(item.parent);
        if (!parent && !item.parent) {
          // Prefer the nearest existing ancestor, e.g. A > B > C under A > B.
          let stem=item.name;
          while (/[>›/]/.test(stem) && !parent) {
            stem=stem.replace(/\s*[>›/][^>›/]*$/,'').trim();
            parent=aliases.get(stem);
          }
        }
        if (parent && parent!==item && parent.group===item.group) parent.children.push(item);
        else roots.push(item);
      }
      const visited=new Set();
      function visit(item) {
        if (visited.has(item)) return;
        visited.add(item);
        result.push(item.row);
        item.children.sort(compare).forEach(visit);
      }
      roots.sort(compare).forEach(visit);
      // Retain every row even with a malformed or cyclic parent reference.
      members.forEach(visit);
    }
    return result;
  }


  function sequence(state) {
    return ordered(state.defaults, read(state.key));
  }
  function apply(state) {
    const {host,rule,rows,reset} = state;
    const next = sequence(state);
    const changed = rows.some((row,i) => row !== next[i]);
    reset.hidden = !read(state.key).length;
    host.classList.toggle('ro-custom',state.defaults.some((r,i)=>r!==next[i]));
    if (rule.kind === 'svg') {
      const positions=rows.map(r=>Number(r.node.getAttribute('y')));
      // The two SVG rows consist of a text label followed by its own rectangles.
      next.forEach(({node},i) => {
        const offset = positions[i]-Number(node.getAttribute('y'));
        for (let n=node; n && (n===node || n.localName==='rect'); n=n.nextElementSibling) {
          if (offset) n.setAttribute('transform','translate(0 '+offset+')');
          else n.removeAttribute('transform');
        }
      });
    } else if (rule.kind === 'cards' && /flex|grid/.test(getComputedStyle(host).display)) {
      // Some method cards are updated asynchronously by their original array index.
      next.forEach(({node},i) => node.style.order = changed ? String(i) : '');
    } else {
      const wanted = new Set(rows.map(r=>r.node));
      const now = Array.from(host.children).filter(n=>wanted.has(n));
      if (now.some((n,i)=>n!==next[i].node)) {
        const slots = now.map(n => {
          const slot = document.createComment('row');
          n.replaceWith(slot);
          return slot;
        });
        slots.forEach((slot,i)=>slot.replaceWith(next[i].node));
      }
    }
    // Move real section headings along with their blocks. During free ordering
    // each row carries its own group annotation instead of a shared heading.
    const headers=new Set();
    for (const row of next) {
      if (row.header && !headers.has(row.header)) {
        headers.add(row.header);
        if (row.node.previousElementSibling!==row.header) row.node.before(row.header);
      }
    }
    if (rule.id==='board') {
      // A group label belongs to the first row of each contiguous run.
      for (const [i,row] of next.entries()) {
        const cell=row.node.cells[0];
        const caption=cell.querySelector('.group-caption');
        const start=!!row.section && row.section!==next[i-1]?.section;
        row.node.classList.toggle('group-start',start);
        if (!start) caption?.remove();
        else if (!caption) cell.prepend(el('span','group-caption',row.section));
      }
    }
    if (state.grips) {
      // Match keyboard tab order to the selected visual order.
      const focused = document.activeElement;
      const restore = state.bar.contains(focused);
      state.bar.append(...next.map(r=>r.grip));
      if (restore) focused.focus({preventScroll:true});
    }
    schedulePosition(state);
  }

  // Grips sit beside, never inside, native playback buttons. Retaining the actual
  // row nodes keeps their seek, selection, and details listeners attached.
  function schedulePosition(state) {
    if (!state.grips || state.raf) return;
    state.raf = requestAnimationFrame(() => {
      state.raf = 0;
      if (!state.host.isConnected || !state.bar.isConnected) return;
      const top = state.bar.getBoundingClientRect().top;
      for (const {node,grip} of state.rows) {
        const rect = (node.matches('details') ? node.querySelector('summary') : node).getBoundingClientRect();
        grip.hidden = !rect.height;
        grip.style.height = Math.min(32, rect.height) + 'px';
        grip.style.top = (rect.top-top+rect.height/2) + 'px';
      }
    });
  }
  function controls(state) {
    const {host,rule,rows} = state;
    const bar = state.bar = el('div','ro-tools');
    const open = button('ro-open', rule.title+' 행 순서 편집', '행 순서');
    open.setAttribute('aria-haspopup','dialog');
    const reset = state.reset = button('ro-reset','이 비교의 기본 순서 복원','기본 순서');
    bar.append(reset,open);
    reset.onclick = () => {save(state,null);open.focus({preventScroll:true});};
    open.onclick = () => editor(state);
    const target = rule.kind==='table' ? host.closest('table') : host;
    bar.dataset.roGroup=rule.id;
    if (rule.id==='oracle' || rule.id==='gt') rows[0].node.before(bar);
    else target.before(bar);
    if (rule.kind !== 'timeline') return;
    host.classList.add('ro-board');
    state.grips = true;
    const resize = state.resize = new ResizeObserver(() => schedulePosition(state));
    resize.observe(host);
    for (const row of rows) {
      const grip = row.grip = button('ro-grip', row.label+' 행 이동 · 드래그 또는 위아래 방향키');
      grip.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown Home End');
      bar.append(grip);
      resize.observe(row.node);
      grip.onclick = () => editor(state,row.key);
      grip.onkeydown = e => {
        const next = sequence(state);
        const end = destination(e,next.indexOf(row),next.length);
        if (end===null) return;
        save(state,move(next,row,end));
        schedulePosition(state);
        requestAnimationFrame(()=>grip.scrollIntoView({block:'nearest'}));
      };
      drag(grip,row.node,()=>sequence(state).map(r=>r.node), (index)=>{
        save(state,move(sequence(state),row,index));
      });
    }
  }
  function move(items,item,to) {
    const next = items.slice();
    next.splice(next.indexOf(item),1);
    next.splice(to,0,item);
    return next;
  }
  function destination(e,from,size) {
    const to = {ArrowUp:from-1,ArrowDown:from+1,Home:0,End:size-1}[e.key];
    if (typeof to!=='number' || e.ctrlKey || e.metaKey) return null;
    e.preventDefault();
    e.stopPropagation();
    return Math.min(size-1,Math.max(0,to));
  }

  function drag(grip,source,getRows,commit) {
    let suppress = false;
    grip.addEventListener('click',e=>{
      if (suppress) {e.stopImmediatePropagation();e.preventDefault();suppress=false;}
    },true);
    grip.onpointerdown = e => {
      if (e.button!==0 || !e.isPrimary) return;
      suppress=false;
      const id=e.pointerId, start=e.clientY;
      const nodes=getRows(), from=nodes.indexOf(source);
      if (from<0) return;
      let active=false, over=from, y=start, frame=0;
      const scroll = grip.closest('.ro-list') || document.scrollingElement;
      grip.setPointerCapture(id);
      function target() {
        const rects = nodes.map(n=>n.getBoundingClientRect());
        let to = from;
        for (let i=0;i<rects.length;i++) {
          const r=rects[i];
          if (i<from && y<r.bottom-r.height*.35) {to=i;break;}
          if (i>from && y>r.top+r.height*.35) to=i;
        }
        if (over!==to) {
          nodes[over].classList.remove('ro-before','ro-after');
          over=to;
          if (over!==from) nodes[over].classList.add(over<from?'ro-before':'ro-after');
        }
      }
      function tick() {
        const rect=scroll===document.scrollingElement ? {top:0,bottom:innerHeight}:scroll.getBoundingClientRect();
        const speed=y<rect.top+32?-12:y>rect.bottom-32?12:0;
        if (speed) {scroll.scrollTop+=speed;target();}
        frame=requestAnimationFrame(tick);
      }
      grip.onpointermove = ev => {
        if (id!==ev.pointerId) return;
        y=ev.clientY;
        if (!active && Math.abs(y-start)<4) return;
        if (!active) {
          active=true;
          source.classList.add('ro-drag');
          tick();
        }
        target();
      };
      function end(ev) {
        if (ev.pointerId!==id) return;
        grip.onpointerup=grip.onpointermove=grip.onpointercancel=grip.onlostpointercapture=null;
        cancelAnimationFrame(frame);
        if (!active) return;
        suppress=true;
        setTimeout(()=>{suppress=false;},350);
        source.classList.remove('ro-drag');
        nodes[over].classList.remove('ro-before','ro-after');
        if (ev.type==='pointerup' && over!==from && source.isConnected) commit(over);
      }
      grip.onpointerup=grip.onpointercancel=grip.onlostpointercapture=end;
    };
  }


  function editor(state,focusKey) {
    const dialog=el('dialog','ro-editor');
    dialog.setAttribute('aria-label',state.rule.title+' 행 순서');
    const title=el('h2','ro-title',state.rule.title+' · 행 순서');
    const hint=el('p','ro-hint','기본 순서는 묶음 안에서 상위 항목부터, 같은 단계에서는 이름순입니다. 손잡이나 화살표로 바꾸면 이 브라우저에 저장됩니다.');
    const list=el('ol','ro-list');
    const footer=el('div','ro-footer');
    const reset=button('ro-reset','기본 순서로 되돌리기','기본 순서');
    const cancel=button('ro-cancel','변경 취소','취소');
    const done=button('ro-done','행 순서 적용','적용');
    const status=el('div','ro-status');
    status.setAttribute('role','status');
    footer.append(reset,cancel,done);
    dialog.append(title,hint,list,footer,status);
    document.body.append(dialog);
    let items=sequence(state), restored=false;
    const lines = new Map();
    function refresh(focus) {
      const frag=document.createDocumentFragment();
      items.forEach((item,i)=>{
        const {line,up,down}=lines.get(item);
        up.disabled=i===0;down.disabled=i===items.length-1;
        frag.append(line);
      });
      list.replaceChildren(frag);
      if (focus) {
        const {handle}=lines.get(focus);
        handle.focus({preventScroll:true});
        handle.scrollIntoView({block:'nearest'});
        status.textContent=focus.label+' · '+(items.indexOf(focus)+1)+'번째 행';
      }
    }
    for (const item of items) {
      const line=el('li','ro-item');
      const handle=button('ro-handle',item.label+' 행 이동');
      const name=el('span','ro-name',item.label);
      const up=button('ro-step',item.label+' 위로','↑');
      const down=button('ro-step',item.label+' 아래로','↓');
      line.append(handle,name,up,down);
      lines.set(item,{line,handle,up,down});
      const change=to=>{
        restored=false;
        items=move(items,item,to);
        refresh(item);
      };
      up.onclick=()=>change(items.indexOf(item)-1);
      down.onclick=()=>change(items.indexOf(item)+1);
      handle.onkeydown=e=>{
        const to=destination(e,items.indexOf(item),items.length);
        if(to!==null)change(to);
      };
      drag(handle,line,()=>items.map(it=>lines.get(it).line),change);
    }
    reset.onclick=()=>{items=state.defaults.slice();restored=true;refresh(items[0]);};
    cancel.onclick=()=>dialog.close();
    done.onclick=()=>{save(state,restored?null:items);dialog.close();};
    dialog.onclose=()=>dialog.remove();
    dialog.onclick=e=>{if(e.target===dialog && !inside(dialog,e))dialog.close();};
    refresh();
    // Family navigation occupies part of the phone viewport. Keep the dialog's
    // footer reachable even if the iframe originally extends below the fold.
    window.frameElement?.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
    dialog.showModal();
    const selected=items.find(r=>r.key===focusKey) || items[0];
    lines.get(selected).handle.focus();
  }
  function inside(node,e) {
    const r=node.getBoundingClientRect();
    return e.clientX>=r.left && e.clientX<=r.right && e.clientY>=r.top && e.clientY<=r.bottom;
  }

  function dispose(state) {
    state.resize?.disconnect();
    cancelAnimationFrame(state.raf);
    state.bar.remove();
    state.host.classList.remove('ro-board','ro-custom');
    states.delete(state.host);
  }
  function mount(host,rule) {
    let section='';
    if (rule.id==='interval-table') {
      if (host.closest('.mode-group,.query-controls')) return;
      const head=text(host.parentElement.tHead).replace(/\s+/g,' ');
      if (!/^(출처interval|Mode 대표Interval|순위구간 \(초\)|후보 → 소속 modeInterval)/i.test(head)) return;
      section=head.slice(0,20);
    }
    if (rule.id==='modes') section=host.querySelector('.mode')?.classList.contains('tail')?'tail':'main';
    if (rule.id==='mode-candidates') section=host.closest('.mode-group').dataset.modeGroup;
    if (rule.id==='rollout-summary' && !host.children.length) {
      // This viewer originally emits a pipe-delimited sentence for every rollout.
      const parts=host.textContent.split(' | ');
      if (parts.length===5 && parts[0].startsWith('GT ') && parts[1].startsWith('예측 ')) {
        host.replaceChildren(...parts.map((str,i)=>el('span',i===4?'ro-options':'ro-stat',str)));
      }
    }
    // A viewer may replace either the outer comparison or just its children.
    let nodes=Array.from(host.children).filter(n=>n.matches(rule.selector));
    if (rule.kind==='svg') nodes=nodes.filter(n=>/^(GT|Pred)$/.test(text(n)));
    if (rule.id==='pair') {
      // Keep the signed delta below the two methods. Leave split summaries alone.
      if (!document.querySelector('#candidate')) return;
      nodes=nodes.filter(n=>!/^Δ/.test(text(n.cells[0])));
    }
    const previous=states.get(host);
    if (previous) {
      if (previous.bar.isConnected && nodes.length===previous.rows.length &&
          nodes.every(node=>previous.members.has(node))) return;
      dispose(previous);
    }
    if (nodes.length<2 || host.closest('[hidden]') || host.closest('details:not([open])')) return;
    const key='experiment.results.order/'+scope+'/'+(host.dataset.resultOrder || host.id || (rule.id==='board'?host.parentElement.id:rule.id))+(section?'/'+section:'');
    const state={host,rule,key,rows:describe(host,rule,nodes),members:new Set(nodes)};
    state.defaults=defaultOrder(host,rule,state.rows);
    states.set(host,state);
    controls(state);
    apply(state);
  }
  // Preserve the selected method, its event handlers and the underlying data order.
  const menuState=new WeakMap();
  function orderMenu(host) {
    const options=Array.from(host.options);
    if (options.length<2) return;
    const old=menuState.get(host);
    if (old?.length===options.length && options.every((o,i)=>old[i]===o)) return;
    const selected=host.selectedOptions[0];
    for (const parent of new Set(options.map(o=>o.parentElement))) {
      const rows=options.filter(o=>o.parentElement===parent).map(node=>({
        node,key:node.value,name:/^[VT]\+/.test(node.value)?node.value:text(node)
      }));
      const sorted=defaultOrder(host,{id:'menu'},rows);
      if (sorted.some((r,i)=>r!==rows[i])) parent.append(...sorted.map(r=>r.node));
    }
    if (selected) selected.selected=true;
    else host.selectedIndex=-1;
    menuState.set(host,Array.from(host.options));
  }
  let pending=0;
  function scan() {
    pending=0;
    for (const state of states.values()) if (!state.host.isConnected) dispose(state);
    document.querySelectorAll('select:is(#method,#reference,#candidate,#board-ref,#run,#ref,#vs,#decoding-path,[data-result-methods])').forEach(orderMenu);
    for (const rule of rules) {
      for (const host of document.querySelectorAll(rule.host)) mount(host,rule);
    }
  }
  function queue() {
    if (!pending) pending=requestAnimationFrame(scan);
  }
  const mutations=new MutationObserver(batch=>{
    for (const record of batch) {
      if (record.target.closest?.('.ro-tools,.ro-editor')) continue;
      if (record.target.id==='details' || record.type==='attributes' || [...record.addedNodes,...record.removedNodes].some(n=>n.nodeType===1)) {
        queue();break;
      }
    }
  });
  mutations.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden','open']});
  window.addEventListener('storage',e=>{
    if (e.key===null) memory.clear();else memory.delete(e.key);
    for (const s of states.values()) if (e.key===null || e.key===s.key) apply(s);
  });
  window.addEventListener('resize',()=>states.forEach(schedulePosition));
  scan();
})();
