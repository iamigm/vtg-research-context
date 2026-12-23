(() => {
  const $ = id => document.getElementById(id);
  const choices = [...document.querySelectorAll('input[name="compare"]')];
  const pages = new Map(choices.map(choice => {
    const article = choice.closest('article');
    return [choice.value, `${article.querySelector('.family-name a').textContent} · ${article.querySelector('.run').textContent}`];
  }));
  let selected = (history.state?.comparisonSelection || []).filter(href => pages.has(href));
  for (const side of ['left', 'right']) {
    for (const [href, title] of pages) $(side + '-experiment').add(new Option(title, href));
    $(side + '-experiment').addEventListener('change', () => {
      open($('left-experiment').value, $('right-experiment').value);
    });
  }
  function updateSelection() {
    choices.forEach(choice => {
      choice.checked = selected.includes(choice.value);
      const other=choices.find(x=>x.value===selected[0]);
      const conflict=other && choice.dataset.cohort && other.dataset.cohort===choice.dataset.cohort &&
        choice.dataset.splits && other.dataset.splits && !choice.dataset.splits.split(',').some(s=>other.dataset.splits.split(',').includes(s));
      choice.disabled = (selected.length === 2 && !choice.checked) || !!conflict;
      if(choice.dataset.cohort)choice.closest('label').title=conflict?'두 방법이 함께 평가된 분할이 없습니다.':'';
    });
    $('selection-status').textContent = selected.length === 2
      ? '2개 선택됨 · 두 계열을 함께 열 수 있습니다'
      : `비교할 실험 계열 2개를 선택하세요 (${selected.length}/2)`;
    const link = $('open-comparison');
    link.setAttribute('aria-disabled', String(selected.length !== 2));
    if (selected.length === 2) {
      const url = new URL(location.href);
      url.searchParams.set('left', selected[0]);
      url.searchParams.set('right', selected[1]);
      const [a,b]=selected.map(id=>choices.find(choice=>choice.value===id).dataset);
      if(a.cohort && a.cohort===b.cohort){
        url.href=new URL(a.cohort,location.href).href;
        const pair=new URLSearchParams({ref:a.method,vs:b.method});
        if(a.splits==='val'||b.splits==='val')pair.set('split','val');
        url.hash=pair.toString();
      }
      link.textContent=a.cohort&&a.cohort===b.cohort?'두 방법 비교':'두 계열 비교';
      link.href = url;
    } else link.removeAttribute('href');
    if (!$('catalog').hidden)
      history.replaceState({...history.state, comparisonSelection: selected}, '');
    $('clear-selection').disabled = !selected.length;
  }
  choices.forEach(choice => choice.addEventListener('change', () => {
    selected = choice.checked ? [...selected, choice.value].slice(0, 2) : selected.filter(href => href !== choice.value);
    updateSelection();
  }));
  function render(left, right) {
    const comparing = pages.has(left) && pages.has(right);
    $('catalog').hidden = comparing;
    $('comparison').hidden = !comparing;
    document.body.classList.toggle('comparing', comparing);
    document.querySelectorAll('#comparison [data-refresh-current]').forEach(button=>{
      button.title='비교 새로고침';button.setAttribute('aria-label','비교 새로고침');
    });
    document.title = comparing ? '두 계열 비교 · 실험 목록' : '실험 목록';
    if (comparing) {
      selected = [...new Set([left, right])];
      for (const [side, href] of [['left', left], ['right', right]]) {
        $(side + '-experiment').value = href;
        $(side + '-open').href = href;
        const frame = $(side + '-frame');
        if (frame.getAttribute('src') !== href) {
          const next = document.createElement('iframe');
          next.id = frame.id;
          next.title = `${side === 'left' ? '실험 A' : '실험 B'}: ${pages.get(href)}`;
          next.src = href;
          frame.replaceWith(next);
        }
      }
    } else {
      for (const side of ['left', 'right']) {
        const frame = $(side + '-frame');
        if (frame.hasAttribute('src')) {
          const empty = frame.cloneNode(false);
          empty.removeAttribute('src');
          frame.replaceWith(empty);
        }
      }
    }
    updateSelection();
  }
  function open(left, right) {
    const url = new URL(location.href);
    url.searchParams.set('left', left);
    url.searchParams.set('right', right);
    history.pushState(null, '', url);
    render(left, right);
  }
  $('clear-selection').addEventListener('click', () => { selected = []; updateSelection(); });
  $('swap-comparison').addEventListener('click', () => open($('right-experiment').value, $('left-experiment').value));
  function restore() {
    const params = new URLSearchParams(location.search);
    render(params.get('left'), params.get('right'));
  }
  window.addEventListener('popstate', restore);
  window.addEventListener('experiment-refresh', event => {
    if (!document.body.classList.contains('comparing')) return;
    event.preventDefault();
    for (const side of ['left', 'right']) {
      const frame = $(side + '-frame');
      const refresh = new frame.contentWindow.CustomEvent('experiment-refresh', {cancelable: true});
      if (frame.contentWindow.dispatchEvent(refresh)) frame.contentWindow.location.reload();
    }
  });
  restore();
})();
