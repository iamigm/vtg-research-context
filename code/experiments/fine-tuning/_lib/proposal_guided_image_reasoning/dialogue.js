// Shared by the sample viewer and the comparison page. Each call owns its DOM,
// media resolver and playback callbacks, even when two runs share a sample.
(() => {
  "use strict";
  function el(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  const note = text => el("p", "od-note", text);
  const fixed = (n, digits=3) => Number.isFinite(n) ? n.toFixed(digits) : "—";
  const signed = n => (n > 0 ? "+" : "") + fixed(n, 4);
  const seconds = t => String(t) + "초";
  const count = m => m?.frame_ids?.length || 0;
  function button(text, click, cls="od-control") {
    const b = el("button", cls, text);
    b.type = "button";
    b.onclick = click;
    return b;
  }
  function link(text, href) {
    const a = el("a", "od-link", text);
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener";
    return a;
  }
  function fold(label, ...nodes) {
    const d = el("details", "od-fold");
    d.append(el("summary", "", label), ...nodes);
    return d;
  }
  function prompt(text, raw, header, label="지시 원문") {
    const block = el("div", "od-prompt");
    block.append(el("p", "", text));
    if (raw) {
      const d = fold(label, el("pre", "od-raw", raw));
      d.classList.add("od-instruction");
      if (header) {
        const p = note("출력 앞에 미리 넣은 형식  ");
        p.append(el("code", "", header));
        d.append(p);
      }
      block.append(d);
    }
    return block;
  }
  function message(speaker, cls, ...nodes) {
    const box = el("div", "od-message od-" + cls);
    box.append(el("b", "od-speaker", speaker), ...nodes);
    return box;
  }
  function interval(x, opt, prefix="") {
    if (!x) return el("span", "od-warn", "유효한 구간 없음");
    const label = prefix + x.join(" – ") + "초";
    return opt.seek ? button(label, () => opt.seek(...x), "od-cue") : el("b", "od-time", label);
  }
  function enlarge(images, start, opt) {
    if (opt.preview) return opt.preview(images[start]);
    const dialog = el("dialog", "od-preview");
    dialog.setAttribute("aria-label", "모델 입력 프레임 확대");
    const image = el("img"), actions = el("div", "od-controls");
    const label = el("b");
    label.setAttribute("aria-live","polite");
    let i = start;
    const prev = button("← 이전", () => show(i-1));
    const next = button("다음 →", () => show(i+1));
    const original = link("원본 PNG", images[i].url);
    const close = button("닫기", () => dialog.close());
    const top = el("div", "od-controls");
    top.append(label, close);
    actions.append(prev, next, original);
    if (opt.seek) actions.append(button("영상에서 보기", () => {
      dialog.close();
      opt.seek(images[i].time);
    }));
    function show(j) {
      if (!images[j]) return;
      i = j;
      const {id, time, url, videoId} = images[i];
      label.textContent = videoId + " 영상 프레임 " + id + " (" + fixed(time, 6) + "초)";
      image.src = original.href = url;
      image.alt = label.textContent;
      prev.disabled = i === 0;
      next.disabled = i === images.length-1;
    }
    dialog.addEventListener("keydown", event => {
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        show(i + (event.key === "ArrowLeft" ? -1 : 1));
      }
    });
    dialog.onclose = () => dialog.remove();
    dialog.onclick = event => {
      if (event.target !== dialog) return;
      const b = dialog.getBoundingClientRect();
      if (event.clientX < b.left || event.clientX > b.right || event.clientY < b.top || event.clientY > b.bottom) dialog.close();
    };
    dialog.append(top, image, actions);
    show(i);
    document.body.append(dialog);
    dialog.showModal();
  }
  function gallery(m, g, opt) {
    const grid = el("div", "od-gallery");
    const images = m.frame_ids.map((id,i) => ({
      id, time:m.source_pts[i], url:opt.rawURL(m.images[i]), videoId:g.video_id
    }));
    for (let i=0; i < images.length; i+=2) {
      const group = el("div", "od-pair");
      for (let j=i; j < i+2 && j < images.length; j++) {
        const {id,time,url} = images[j];
        const b = button("", () => enlarge(images, j, opt), "od-frame");
        const im = el("img");
        im.alt = "프레임 " + id + " (" + fixed(time,6) + "초)";
        b.title = im.alt + " 크게 보기";
        im.loading = "lazy";
        im.decoding = "async";
        im.src = url;
        if (m.hw) [im.height, im.width] = m.hw;
        b.append(im, el("span", "", fixed(time) + "초"));
        group.append(b);
      }
      grid.append(group);
    }
    return grid;
  }
  function galleryFold(title, m, g, opt) {
    const d = fold(title);
    d.addEventListener("toggle", () => {
      if (d.open && d.childElementCount === 1) d.append(note("각 사진 아래는 원본 프레임 시각(PTS)입니다. 사진을 누르면 크게 볼 수 있습니다."), gallery(m, g, opt));
    });
    return d;
  }
  function table(cols, rows) {
    const wrap = el("div","od-scroll");
    const t = el("table");
    const head = t.createTHead().insertRow();
    cols.forEach(col => head.append(el("th","",col)));
    const body = t.createTBody();
    rows.forEach(row => {
      const tr = body.insertRow();
      row.forEach(value => tr.insertCell().textContent = value);
    });
    wrap.append(t);
    return wrap;
  }
  function questionScore(q) {
    const box = el("aside", "ce od-ce");
    box.append(el("b", "", "이 문답을 읽고 GT 시각을 더 쉽게 예측했나?"),
      note("GT 시각의 정수 부분을 예측할 때 교차 엔트로피(CE)가 " + fixed(q.before,4) + "에서 " + fixed(q.after,4) + "로 바뀌었습니다. 낮을수록 GT 숫자를 더 높은 확률로 예측했다는 뜻입니다."),
      el("p", "", "질문 보상 " + signed(q.reward) + " nat/token (문답 추가 전 CE − 추가 후 CE)"));
    if (q.before_prompt && q.after_prompt) {
      box.append(fold("같은 프레임에서 문답만 바꾼 두 입력과 숫자별 CE",
        el("b","","이번 문답을 넣기 전"),el("pre","od-raw",q.before_prompt),
        el("b","","이번 문답을 넣은 뒤"),el("pre","od-raw",q.after_prompt),
        table(["GT 숫자 token ID","추가 전 CE (nat)","추가 후 CE (nat)"],
          q.integer_indices.map((step,k) => [q.target_ids[step],fixed(q.before_token_ce[k],5),fixed(q.after_token_ce[k],5)]))));
    }
    return box;
  }
  function titleCard(panel) {
    const card = el("article", "card od-card");
    card.dataset.arm = panel.g.arm;
    card.append(el("h4", "od-heading", panel.title));
    return card;
  }
  function startCard(panel,opt) {
    const {g} = panel, card = titleCard(panel);
    const m = g.initial_input;
    const initial = message("처음 입력한 영상과 원래 query", "input",
      el("p","od-verbatim",g.query),galleryFold("영상 전체에서 2 FPS로 뽑은 " + count(m) + "장 보기",m,g,opt));
    const response = message("구간 예측 모델의 첫 답변", "model",
      el("p","od-verbatim",g.initial.answer), interval(g.initial.failure ? null : g.initial.interval,opt));
    card.append(initial, response);
    if (g.proposals?.length) {
      const candidates = message("첫 질문을 만들 때 받은 추가 후보 " + g.proposals.length + "개", "input",
        note("모델은 아래 순서로 후보를 받았습니다. 후보 밖의 시각도 고를 수 있습니다."));
      const list = el("div","od-controls");
      g.proposals.forEach((p,j) => list.append(interval(p,opt,(j+1) + ". ")));
      candidates.append(list);
      card.append(candidates);
    } else if (Array.isArray(g.proposals)) {
      card.append(note("추가 후보 구간 없이 첫 예측과 영상을 보고 관측을 시작했습니다."));
    }
    return card;
  }
  function turnCard(panel,j,opt) {
    const {g,r} = panel, h = r.rounds[j], m = h.observation;
    const card = titleCard(panel);
    const actions = (r.actions || []).filter(a => a.turn === j+1);
    const q = actions.find(a => a.field !== "timestamp");
    const ts = actions.find(a => a.field === "timestamp");
    const hyp = q?.field === "hypothesis" || h.task_label === "Hypothesis:";
    const task = hyp ? "가설" : "질문";
    const qInstruction = hyp ? "한 장의 이미지로 확인할 수 있는 가설을 세우세요." :
      "사건이 언제 일어나는지 확인할 수 있도록 이미지에 대해 질문 하나를 만드세요.";
    const ask = message("관측 모델에 보낸 지시", "input", prompt(qInstruction,q?.prompt,q?.header));
    if (j) ask.append(note("앞선 " + j + "회 동안 본 이미지와 문답도 함께 참고합니다."));
    const chosen = message("관측 모델이 만든 " + task, "model",el("p","od-verbatim od-question",q?.text ?? h.task));
    const when = message("관측 모델에 보낸 다음 지시","input",
      prompt("방금 만든 " + (hyp ? "가설을 검증할" : "질문에 답할") + " 장면을 보려면 몇 초가 좋을까요? 시각 하나만 고르세요.",ts?.prompt,ts?.header));
    const clock = el("div", "od-controls");
    const raw = ts?.text ?? h.timestamp_raw;
    const rawToken = el("code","od-ts-raw",raw);
    clock.append(rawToken);
    if (Number(raw) === h.requested) clock.append("초");
    else clock.append("→ 요청 시각 " + seconds(h.requested));
    if (opt.seek && m.in_range !== false) clock.append(button("영상에서 보기", () => opt.seek(h.requested)));
    const timestamp = message("관측 모델이 고른 시각", "model",clock);
    if (m.in_range === false) timestamp.append(el("p","od-warn","영상 범위를 벗어나 영상 안에서 가장 가까운 미관측 프레임을 가져왔습니다."));
    const inspect = message("이미지 판독 모델이 받은 " + task + "과 추가 이미지 " + count(m) + "장", "vision",
      prompt(hyp ? "이 이미지들로만 위 가설을 검증하고 근거를 한 문장으로 쓰세요." :
        "이 이미지들에서 보이는 내용만으로 위 질문에 한 문장으로 답하세요.",h.reasoner_prompt),
      note(seconds(h.requested) + "에 가장 가까운 미관측 프레임을 두 장씩 가져왔습니다. 아래 숫자는 원본 프레임 시각(PTS)입니다."),
      gallery(m,g,opt),note("이미지 판독 모델에는 원래 query, 영상 시각, 이전 대화를 보여 주지 않았습니다."));
    const reply = message(hyp ? "이미지 판독 모델의 검증 결과" : "이미지 판독 모델의 답변", "answer-box",
      el("p","od-verbatim od-answer",h.answer || "출력 없음"));
    const times = m.time_strings || [];
    const feed = el("div","od-feedback");
    feed.append(el("b","",j+1 < r.rounds.length ? "다음 관측에 전달한 내용" : "마지막 관측 기록"),
      note("위 " + task + "과 답변, 이미지 " + count(m) + "장을 관측 모델의 대화에 추가했습니다."));
    if (times.length) {
      feed.append(note("두 장씩 묶어 표시한 평균 시각  " + times.map(t => t.replace(/^<| seconds>$/g,"")).join(", ") + "초"));
    }
    card.append(ask, chosen, when, timestamp, inspect, reply, feed);
    const stats = note(task + "과 시각 생성 " + h.policy_tokens + " tokens" + (h.policy_truncated ? " (길이 제한)" : "") +
      ", 이미지 답변 " + h.answer_tokens + " tokens" + (h.answer_truncated ? " (길이 제한)" : ""));
    card.append(stats);
    if (r.qa?.turn === j+1) card.append(questionScore(r.qa));
    const learned = actions.filter(a => a.advantages?.length);
    if (learned.length) {
      const detail = fold("모델이 생성한 token별 학습 가중치");
      learned.forEach(a => detail.append(el("b","",(a.field === "timestamp" ? "시각" : task) + (a.qa_selected ? " (질문 보상 반영)" : "")),
        table(["입력 위치 (0부터)","token ID","advantage"], a.advantages.map((v,k) => [a.start+k, a.ids[k], fixed(v,6)]))));
      card.append(detail);
    }
    return card;
  }
  function finalCard(panel,opt) {
    const {g,r,n,jsonUrl} = panel, p = r.final, m = r.merged_input;
    const card = titleCard(panel);
    const first = count(g.initial_input), total = count(m);
    const input = message("구간 예측 모델이 받은 최종 입력", "input",
      prompt("원래 query에 해당하는 사건의 시작과 끝을 영상과 " + r.rounds.length + "회 관측 기록으로 다시 찾으세요.",
        r.reader_prompt || r.reader_history, null, !r.reader_prompt && r.reader_history?.trimStart().startsWith("Additional visual evidence:") ? "원래 query에 덧붙인 지시 원문" : "지시 원문"),
      note("처음 " + first + "장과 추가 " + (total-first) + "장을 시간순으로 합치고 각 회차의 실제 프레임 시각과 문답을 함께 전달했습니다."),
      galleryFold("시간순으로 합친 " + total + "장 보기",m,g,opt));
    const outcome = message("구간 예측 모델의 최종 답변","model",el("p","od-verbatim od-outcome",p.answer || "출력 없음"),
      interval(p.failure ? null : p.interval,opt));
    const d = p.iou - g.initial.iou;
    const metrics = el("div","od-controls");
    metrics.append(el("b","","tIoU " + fixed(g.initial.iou,4) + " → " + fixed(p.iou,4)),
      el("b",d > 0 ? "od-up" : d < 0 ? "od-down" : "","첫 예측 대비 " + signed(d)));
    card.append(input,outcome,metrics);
    if (g.split === "train") {
      card.append(note("이 경로의 보상 " + fixed(g.rewards[n],4) + " / 같은 query의 " + g.rewards.length + "개 경로 안에서 표준화한 값 " + signed(g.advantages[n])));
      if (g.tied) card.append(note("모든 경로의 보상이 같아 구간 예측에 따른 학습 가중치는 0입니다." + (r.qa ? "선택된 질문에는 문답 보상이 따로 반영됩니다." : "")));
    }
    if (jsonUrl) card.append(link("이 실행의 전체 기록 JSON",jsonUrl));
    return card;
  }
  window.renderObservationDialogue = (target, panels, opt={}) => {
    target.replaceChildren();
    const active = panels.filter(p => p?.g?.rollouts?.[p.n ?? 0]).map(p => ({...p,n:p.n ?? 0,r:p.g.rollouts[p.n ?? 0]}));
    if (!active.length) return;
    const root = el("div","obs-dialogue" + (opt.compact ? " od-compact" : ""));
    const toolbar = el("div","od-toolbar");
    const toggle = button("지시 원문 모두 펼치기", () => {
      const ds = [...root.querySelectorAll(".od-instruction")];
      const open = ds.some(d => !d.open);
      ds.forEach(d => {d.open = open;});
      updateToggle();
    });
    function updateToggle() {
      const expanded = !root.querySelector(".od-instruction:not([open])");
      toggle.textContent = expanded ? "지시 원문 모두 접기" : "지시 원문 모두 펼치기";
      toggle.setAttribute("aria-expanded",String(expanded));
    }
    root.addEventListener("toggle", updateToggle, true);
    toolbar.append(note("지시는 한국어로 요약했습니다. 모델이 고른 시각과 생성한 문장은 원문 그대로입니다."),toggle);
    root.append(toolbar);
    const turns = active[0].r.rounds.length;
    for (let i=0; i<=turns+1; i++) {
      const stage = el("section","od-stage" + (active.length>1 ? " od-dual" : ""));
      const last = i === turns+1;
      if (!opt.compact) stage.id = !i ? "presented" : last ? "final" : "turn"+i;
      stage.dataset.turn = String(i);
      stage.append(el("h3","od-stage-title",!i ? "관측을 시작하기 전" : last ? "최종 구간 예측" : i+"회차 관측"));
      for (const p of active) stage.append(!i ? startCard(p,opt) : last ? finalCard(p,opt) : turnCard(p,i-1,opt));
      root.append(stage);
    }
    target.append(root);
  };
})();
