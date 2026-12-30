"""Build the single experiment entry point from existing result pages."""
from pathlib import Path
import argparse
import fcntl
import json
from html import escape
import os
import re

ROOT = Path(str(Path(__file__).resolve().parents[1]).replace('/home1/irteam/', '/home/irteam/'))
PROJECTS = {
    'dataset_metadata': 'Dataset metadata',
    'attention': 'Attention',
    'zero-shot': 'Zero-shot',
    'similarity': 'Similarity',
    'analysis/failure_mode_timestamp/failure_cases': 'Failure analysis',
    'audio_caption_resources_20260930': 'Audio caption resources',
    'fine-tuning': 'Fine-tuning',
}

# Research questions group related runs without changing their stable paths.
ZERO_SHOT_GROUPS = {
    'baseline': ('기준 성능·입력 조건', '전체 집계 → 입력 순서·일관성 → Thinking/Instruct 비교'),
    'uncertainty': ('토큰 불확실성·오류 진단', 'Full-head 분포 → 엔트로피·최초 오류 → 자릿수별 정답 가능성'),
    'sampling': ('영상 샘플링·공간 통제', '공간 예산 비교 → 전체/경계 배정 → 고정 해상도 FPS 비교. GT 활용 조건은 진단 실험입니다.'),
    'rollout': ('Rollout', 'Deterministic rollout과 stochastic rollout'),
    'search': ('Search', '시간 구간 후보 생성과 탐색 방법'),
    'attribution': ('Attribution', 'Greedy 답변의 숫자 선택에 영향을 준 입력'),
    'intervention': ('Intervention', '영상 입력 변경에 따른 답변 변화와 대조 실험'),
    'operations': ('운영·입력 검증', '캐시 이관, 영상 디코딩, 전체 추론 병목 조사'),
}


def zero_shot_group(relative):
    parts = relative.split('/')
    run = parts[0]
    if run in ('full', 'pilot', 'overview') and len(parts)>1:
        return parts[1]
    if run in ZERO_SHOT_GROUPS:
        return run
    if any(part in relative.split('/') for part in ('performance', 'mmco_diagnosis')) or run == 'selected_frame_cache_migration_v1':
        return 'operations'
    if run in ('all_zeroshot_v1', 'input_order', 'thinking_vs_instruct_v1'):
        return 'baseline'
    if run.startswith(('spatial_', 'fps_')):
        return 'sampling'
    if 'rollout' in run:
        return 'rollout'
    return 'uncertainty'


def scope_label(path):
    value = str(path)
    if '/results/' not in value:
        return ''
    relative = value.split('/results/', 1)[1]
    if 'additional600' in relative:
        return 'pilot900 중 추가600질문 (기존300 제외)'
    if '/pilot/' in '/' + relative:
        if '/overview/' in '/' + relative:
            return 'pilot overview'
        match = re.search(r'/pilot/(\d+)(?:/|$)', '/' + relative)
        return f'pilot · {int(match[1]):,} queries' if match else 'pilot'
    if '/full/' in '/' + relative:
        match = re.search(r'/full/(\d+)(?:/|$)', '/' + relative)
        return f'full · {int(match[1]):,} queries' if match else 'full · source-specific populations'
    if '/shared/' in '/' + relative:
        return 'shared resources'
    if 'zero-shot/results/' in value:
        if 'full9404_pilot300' in value or '/baseline/all_zeroshot/overview/' in value or '/baseline/input_order/overview/' in value:
            return 'full · 9,404 queries / pilot · 300 queries'
        for n in (900, 600, 300, 30):
            if f'pilot{n}' in value:
                return f'pilot{n} ({n}질문)'
        if 'additional600' in value:
            return 'pilot900 중 추가600질문'
        if 'timelens_rollout' in value:
            return 'pilot300 (모델별 300질문)'
    return ''


def catalog_icon(name):
    paths = {
        'search': '<circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/>',
        'grip': ''.join(f'<circle cx="{x}" cy="{y}" r="1.45" stroke="none" fill="currentColor"/>' for x in (9,15) for y in (5,12,19)),
        'star': '<path d="m12 2 3 6.4 7 1-5.1 5 1.2 7-6.1-3.3-6.1 3.3 1.2-7-5.1-5 7-1Z"/>',
        'reset': '<path d="M3 5v6h6M3.3 11a9 9 0 1 1 2.4 7"/>',
        'external': '<path d="M14 4h6v6M20 4 10 14M10 5H5a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-5"/>',
    }
    return f'<svg class="catalog-icon" viewBox="0 0 24 24" aria-hidden="true">{paths[name]}</svg>'


def history_controls(home="index.html", refresh_label="목록 새로고침"):
    return f'<nav class="history-controls" aria-label="페이지 이동"><button type="button" data-history-back aria-label="뒤로 가기" title="뒤로 가기" disabled><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5m7-7-7 7 7 7"/></svg></button><button type="button" data-history-forward aria-label="앞으로 가기" title="앞으로 가기" disabled><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-7-7 7 7-7 7"/></svg></button><button type="button" data-refresh-current aria-label="{escape(refresh_label, quote=True)}" title="{escape(refresh_label, quote=True)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 7v5h-5M4 17v-5h5M6.1 6.1A8 8 0 0 1 19.6 9M4.4 15A8 8 0 0 0 17.9 17.9"/></svg></button><a class="home-control" href="{escape(home, quote=True)}" aria-label="홈" title="홈 · 전체 실험"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7M5 9v12h5v-7h4v7h5V9"/></svg></a></nav>'


def add_navigation(path, text):
    # Inject at generation time, including old documents with an implicit head/body.
    # Keep this idempotent so rebuilding never accumulates theme tags.
    text = re.sub(r'<link\b[^>]*data-experiment-theme[^>]*>', '', text, flags=re.I)
    if not re.search(r'<html\b', text, re.I):
        text = re.sub(r'(<!doctype[^>]*>)', r'\1<html lang="ko" data-experiment-detail>', text, count=1, flags=re.I) if re.search(r'<!doctype', text, re.I) else '<html lang="ko" data-experiment-detail>' + text
    elif not re.search(r'<html\b[^>]*data-experiment-detail', text, re.I):
        text = re.sub(r'<html\b', '<html data-experiment-detail', text, count=1, flags=re.I)
    if not re.search(r'<meta\b[^>]*name=[\'"]viewport[\'"]', text, re.I):
        text = re.sub(r'(<html\b[^>]*>)', r'\1<meta name="viewport" content="width=device-width,initial-scale=1">', text, count=1, flags=re.I)
    text = re.sub(r'<link\b[^>]*data-pane-resize[^>]*>|<script\b[^>]*data-pane-resize[^>]*>.*?</script>', '', text, flags=re.I | re.S)
    theme = os.path.relpath(ROOT / '_lib/experiment_theme.css', path.parent)
    link = f'<link data-experiment-theme rel="stylesheet" href="{theme}">'
    # Last stylesheet wins over each detail viewer's original visual skin.
    styles = list(re.finditer(r'</style\s*>|<link\b[^>]*rel=[\'"]stylesheet[\'"][^>]*>', text, re.I))
    pos = styles[-1].end() if styles else re.search(r'<html\b[^>]*>', text, re.I).end()
    text = text[:pos] + link + text[pos:]
    history_js = os.path.relpath(ROOT / '_lib/history_controls.js', path.parent)
    text = re.sub(r'<script\b[^>]*data-experiment-history[^>]*>.*?</script>', '', text, flags=re.I | re.S)
    text = text.replace(link, link + f'<script data-experiment-history defer src="{history_js}"></script>', 1)
    if 'fine-tuning' in path.parts and ('id="layout"' in text or 'id="sample-layout"' in text):
        pane = os.path.relpath(ROOT / 'fine-tuning/_lib/sample_pane',path.parent)
        text = text.replace(link,link+f'<link data-pane-resize rel="stylesheet" href="{pane}.css"><script data-pane-resize defer src="{pane}.js"></script>',1)
    nav = '<div data-experiment-home>' + history_controls(os.path.relpath(ROOT / 'index.html', path.parent), '페이지 새로고침') + '</div>'
    if 'data-experiment-home' in text:
        return re.sub(r'<(nav|div)\b[^>]*data-experiment-home[^>]*>.*?</\1>', lambda m: nav, text, count=1, flags=re.S)
    body = re.search(r'<body\b[^>]*>', text, re.I)
    if body:
        return text[:body.end()] + nav + text[body.end():]
    first = re.search(r'<(?:h[1-6]|main|article|div|p|header)\b', text, re.I)
    pos = first.start() if first else len(text)
    return text[:pos] + nav + text[pos:]


def _prepare_all():
    # The token family publishes one sample viewer per scope from saved analyses.
    token_lib=ROOT/'zero-shot/_lib'
    if (token_lib/'publish_token_viewer.py').exists():
        import sys
        sys.path.insert(0,str(token_lib))
        from publish_token_viewer import publish
        publish()
    from pilot_catalog import build_pilot_catalog
    from project_pilot_catalog import build_project_pilot_catalogs
    from report_appendices import build_report_appendices
    build_pilot_catalog()
    build_project_pilot_catalogs()
    build_report_appendices(PROJECTS)
    # The standalone studio icon is deployed with the rest of the web assets.


def tuning_rows(members,topic):
    """One shared comparison target per split, with direct links to each method and its report."""
    by_family={f['family']:f for f in members}
    base=by_family['zero-shot-gt-sft']
    comparison=by_family.get('method-comparison')
    project=ROOT/base['project']
    cohort=json.loads((project/'artifacts/common/charades_timelens/split_manifest.json').read_text())
    n=len(cohort['test'])
    path=project/'artifacts/runs'/base['topic']/base['family']/'pilot'/str(n)/'web/registry.json'
    bundle=json.loads(path.read_text())
    data=bundle['test']
    val_ids={m['id'] for m in bundle['val']['methods']}
    assert data['order']==[s['sample_key'] for s in cohort['test']]
    methods=[m for m in data['methods'] if m['primary']]
    test_ids={m['id'] for m in methods}
    val_only=[m for m in bundle['val']['methods'] if m['primary'] and m['id'] not in test_ids and m.get('family') in by_family and not m.get('baseline')]
    if val_only:
        assert bundle['val']['order']==[s['sample_key'] for s in cohort['val']]
    split_counts=''.join(f'<span>{label} <b>{len(cohort[key]):,}</b></span>'
                         for key,label in [('train','Train'),('val','Val'),('test','Test')])
    count_label=f'{len(methods)}개 방법' + (f' · Val 중간 결과 {len(val_only)}개' if val_only else '')
    header=(f'<header class="topic-heading"><h2>{escape(cohort["dataset"])} <small>pilot</small></h2>'
            f'<div class="split-counts">{split_counts} <span>query</span></div>'
            f'<span class="topic-count">{count_label}</span></header>')
    sections={}
    for m in methods+val_only:
        ident=m['id']
        interim=ident not in test_ids
        family=by_family.get(m.get('family','zero-shot-gt-sft'),base)
        baseline=m.get('baseline',False)
        prefix=m['group']+' · ' if baseline and m['label'].startswith(m['group']+' · ') else ''
        name=(f'<span class="sr-only">{escape(prefix)}</span>' if prefix else '')+escape(m['label'][len(prefix):])
        section=('Baseline · '+m['group']) if baseline else '후속 실험'
        if interim:section='Val 전용 ('+str(len(cohort['val']))+'개)'
        if interim and family['family']=='image-reasoning-frozen':
            epoch=int(ident.rsplit('-',1)[-1])
            name=('Pre-observation' if '-pre-' in ident else 'Post-observation')+(' (학습 전)' if not epoch else f' (epoch {epoch})')
        rows=sections.setdefault(section,[])
        href=(comparison or base)['href']
        fragment='method='+ident
        if family['family']=='proposal-guided-image-reasoning':
            fragment='split=val&amp;method='+ident
        elif family['family']=='free-single-grid':
            fragment='split=val&amp;method='+m['policy']
        elif family['family']=='image-reasoning-frozen':
            code=('B' if '-pre-' in ident else 'A')+ident.rsplit('-',1)[-1]
            fragment='split=val&amp;left='+('A1' if code=='A0' else 'A0')+'&amp;right='+code
        target=family['href']+'#'+fragment
        report=family['href']+'?view=pilot/'+str(len(cohort['val']) if interim else n)+'/REPORT.md'
        search=escape(('Fine-tuning '+topic+' '+section+' '+family['title']+' '+m['label']+' '+ident).lower(),quote=True)
        role='Val' if interim else ('Val / Test' if ident in val_ids else 'Test')
        supported='val' if interim else ('val,test' if ident in val_ids else 'test')
        rows.append(f'<article data-search="{search}" data-method="{ident}"><div class="family-name"><h4><a href="{target}" target="_blank" rel="noopener">{name}</a></h4><p class="run">{role}</p></div><a class="method-report" href="{report}" target="_blank" rel="noopener">보고서</a><label class="compare-choice"><input type="checkbox" name="compare" data-cohort="{href}" data-method="{ident}" data-splits="{supported}" value="{target}"> 비교</label></article>')
    groups=[]
    for section,rows in sections.items():
        name=escape(section.removeprefix('Baseline · '))
        kind='<small>Baseline</small>' if section.startswith('Baseline · ') else ''
        groups.append(f'<section class="method-section"><h3 class="method-group">{name}{kind}</h3>{"".join(rows)}</section>')
    used={base['family'],'method-comparison',*(m.get('family') for m in methods+val_only)}
    # A partial run is browsable, but only sealed full splits can be compared.
    partial=''
    active=by_family.get('free-single-grid')
    if active and active['family'] not in used:
        used.add(active['family'])
        partial=(f'<article class="compare-launch" data-search="fine-tuning charades-timelens free single grid 진행 결과">'
                 f'<div class="family-name"><h3><a href="{active["href"]}" target="_blank" rel="noopener">{escape(active["title"])}</a></h3>'
                 f'<p>완료된 평가 배치까지 확인할 수 있습니다.</p></div>'
                 f'<a class="method-report" href="{active["href"]}?view=pilot/{n}/REPORT.md" target="_blank" rel="noopener">보고서</a></article>')
    live=by_family.get('finetuning-cha-timelens-256-beliefupdate')
    if live and live['family'] not in used:
        used.add(live['family'])
        partial+=(f'<article class="compare-launch" data-search="fine-tuning charades-timelens finetuning_cha-timelens_256_beliefupdate belief update 진행 결과">'
                  f'<div class="family-name"><h3><a href="{live["href"]}" target="_blank" rel="noopener">{escape(live["title"])}</a></h3>'
                  f'<p>검증된 배치까지 누적 표시합니다. Test는 Val에서 가중치를 고른 뒤 한 번만 평가합니다.</p></div>'
                  f'<a class="method-report" href="{live["href"]}?view=pilot/{n}/REPORT.md" target="_blank" rel="noopener">보고서</a></article>')
    diagnostics=''.join(f'<a href="{f["href"]}" target="_blank" rel="noopener">{escape(f["title"])}</a>' for f in members if f['family'] not in used)
    links=f'<nav class="tuning-links" aria-label="별도 진단">진단 {diagnostics}</nav>' if diagnostics else ''
    board=''
    if comparison:
        board=(f'<article class="compare-launch" data-search="fine-tuning charades-timelens method comparison 방법 비교 전체 방법 비교">'
               f'<div class="family-name"><h3><a href="{comparison["href"]}" target="_blank" rel="noopener">Method Comparison</a></h3>'
               f'<p>같은 영상에서 두 방법의 예측과 관측 과정을 비교합니다.</p></div>'
               f'<a class="method-report" href="{comparison["href"]}?view=pilot/{n}/REPORT.md" target="_blank" rel="noopener">보고서</a></article>')
    return len(methods)+len(val_only),f'<section data-topic data-tuning>{header}{board}{"".join(groups)}{partial}{links}</section>'

def _document(families, projects):
    from family_catalog import catalog_project
    sections = []
    for project, label in projects.items():
        values = [f for f in families if catalog_project(f['project']) == project]
        topics = {}
        for f in values:
            topics.setdefault(f['topic_title'], []).append(f)
        groups = []
        method_count = 0
        for topic, members in topics.items():
            if project=='fine-tuning' and any(f['family']=='zero-shot-gt-sft' for f in members):
                count,section=tuning_rows(members,topic)
                method_count += count
                groups.append(section)
                continue
            rows = []
            for f in members:
                search = (label + ' ' + f['project'] + ' ' + topic + ' ' + f['title'] + ' ' + f['search']).lower()
                scopes = ' · '.join(f['scopes'])
                target = ' target="_blank" rel="noopener"'
                rows.append(f'<article data-search="{escape(search, quote=True)}"><div class="family-name"><h3><a href="{f["href"]}"{target}>{escape(f["title"])}</a></h3><p>{escape(scopes)}</p><p class="run">{escape(f["topic"] + "/" + f["family"])}</p></div><a class="open" href="{f["href"]}" target="_blank" rel="noopener" title="새 탭에서 열기" aria-label="{escape(f["title"], quote=True)} 새 탭에서 열기">{catalog_icon("external")}</a><label class="compare-choice"><input type="checkbox" name="compare" value="{f["href"]}"> 비교</label></article>')
            groups.append(f'<section data-topic><header class="topic-heading"><h2>{escape(topic)}</h2><span class="topic-count">{len(members)}개 실험 계열</span></header>{"".join(rows)}</section>')
        summary_count=(f"{method_count}개 방법" if method_count else f"{len(values)}개 계열")
        sections.append(f'''<details class="project" data-project="{project}" data-label="{escape(label, quote=True)}"><summary><button type="button" class="drag-handle" aria-label="{escape(label)} 프로젝트 끌어서 이동" title="끌어서 순서 변경">{catalog_icon("grip")}</button><span class="project-title">{escape(label)}<small>{summary_count}</small></span><span class="project-actions"><button type="button" class="move-up" aria-label="{escape(label)} 위로 이동" title="위로 이동">↑</button><button type="button" class="move-down" aria-label="{escape(label)} 아래로 이동" title="아래로 이동">↓</button><button type="button" class="pin-project" aria-label="{escape(label)} 상단 고정" aria-pressed="false" title="상단 고정">{catalog_icon("star")}</button></span></summary><div class="project-body">{"".join(groups)}</div></details>''')
    options = ''.join(f'<option value="{p}">{label}</option>' for p, label in projects.items())
    document = '''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>실험 목록 · Result Studio</title><link rel="icon" href="_lib/studio.svg" type="image/svg+xml"><link rel="stylesheet" href="_lib/experiment_theme.css"><link rel="stylesheet" href="_lib/index_catalog.css"><link rel="stylesheet" href="_lib/index_compare.css"><script defer src="_lib/history_controls.js"></script></head><body><main id="catalog">
<header class="studio-bar"><div class="studio-bar-inner">__HISTORY_CONTROLS__
<nav class="chat-links" aria-label="워크스페이스"><a class="studio-brand" id="qwen-studio" href="../7860/"><img src="_lib/studio.svg" width="28" height="28" alt=""><span>Qwen <span>Studio</span></span></a></nav></div></header>
<div class="catalog-content"><h1>실험 목록</h1>
<div class="controls"><label class="search-box">__SEARCH__<input id="search" type="search" aria-label="실험 검색" placeholder="실험 검색" title="프로젝트, 실험 계열, 분석 검색"></label><select id="project" aria-label="프로젝트 선택"><option value="">전체 프로젝트</option>__OPTIONS__</select></div>
<div class="order-help"><span id="count" aria-live="polite"></span><button id="reset-project-order" type="button" title="고정과 순서를 초기화합니다">__RESET__순서 초기화</button></div>
<section class="project-zone" aria-labelledby="pinned-heading"><h2 id="pinned-heading" class="zone-heading">고정한 프로젝트</h2><div id="pinned-projects" class="project-list" data-pinned="true"><p class="pin-empty">별표를 누르거나 여기로 드래그해 고정하세요.</p></div></section>
<section class="project-zone" aria-labelledby="projects-heading"><h2 id="projects-heading" class="zone-heading">프로젝트</h2><div id="other-projects" class="project-list" data-pinned="false">__SECTIONS__</div></section><p id="empty" hidden>검색 조건에 맞는 실험 계열이 없습니다.</p><p id="order-status" class="sr-only" role="status"></p>
<div id="compare-tray"><span id="selection-status" role="status">비교할 실험 계열 2개를 선택하세요 (0/2)</span><button id="clear-selection" type="button" disabled>선택 해제</button><a id="open-comparison" target="_blank" rel="noopener" aria-disabled="true">두 계열 비교</a></div></div></main>
<div id="comparison" hidden><div class="comparison-toolbar">__HISTORY_CONTROLS__<h1>실험 계열 비교</h1><button id="swap-comparison" type="button">좌우 바꾸기</button></div><div class="comparison-panes"><div class="comparison-pane"><div class="pane-toolbar"><label for="left-experiment">실험 A</label><select id="left-experiment"></select><a id="left-open" target="_blank" rel="noopener">새 탭 ↗</a></div><iframe id="left-frame" title="실험 A 결과"></iframe></div><div class="comparison-pane"><div class="pane-toolbar"><label for="right-experiment">실험 B</label><select id="right-experiment"></select><a id="right-open" target="_blank" rel="noopener">새 탭 ↗</a></div><iframe id="right-frame" title="실험 B 결과"></iframe></div></div></div>
<script src="_lib/index_catalog.js"></script><script src="_lib/index_compare.js"></script></body></html>'''
    document = document.replace('__OPTIONS__', options).replace('__SECTIONS__', '\n'.join(sections)).replace('__HISTORY_CONTROLS__', history_controls())
    for name in ('search', 'reset'):
        document = document.replace('__' + name.upper() + '__', catalog_icon(name))
    return document


def _build_locked(project):
    from family_catalog import build_family_catalog, write_group
    target = ROOT / 'index.html'
    catalog = ROOT / 'artifacts/maintenance/family_catalog.json'
    projects = dict(PROJECTS)
    if project is None:
        _prepare_all()
        meta = {'schema_version': 1}
        families = build_family_catalog(projects, write_catalog=False)
    else:
        # A scoped publication reads prior entries as-is. In particular it never
        # runs the other projects' token, pilot or appendix generators.
        if project not in projects:
            raise ValueError(f'Unknown experiment project: {project}')
        meta = json.loads(catalog.read_text())
        if meta['schema_version'] != 1:
            raise ValueError('Unrecognized catalog schema')
        original = [f for f in meta['families'] if f['project'] != project]
        for family in original:
            projects.setdefault(family['project'], family['project_label'])
        changed = build_family_catalog({project: projects[project]}, write_catalog=False)
        if not changed:
            raise ValueError(f'No results found for {project}, leaving the catalog in place')
        families = sorted(original + changed, key=lambda f: f['href'])
    if len({f['href'] for f in families}) != len(families):
        raise ValueError('Duplicate experiment family links')
    # A configured project appears only after its first published family.
    active = {f['project'] for f in families}
    from family_catalog import catalog_project
    projects = {catalog_project(k):v for k,v in projects.items() if k in active}
    document = _document(families, projects)
    # A direct method link may carry sample or method state in its fragment.
    if any(not re.search(r'href="'+re.escape(f['href'])+r'(?:#[^"]*)?"',document) for f in families):
        raise ValueError('Published index is missing a family link')
    meta.update(project_order=list(projects), families=families)
    write_group({catalog: json.dumps(meta, ensure_ascii=False, indent=2) + '\n', target: document})
    print(f'Built {target}: {len(families)} experiment families across {len(projects)} projects')
    return families


def build(project=None):
    """Refresh the full catalog or just one project against an existing catalog."""
    # Serialize the read/merge/write cycle without a persistent lock file.
    fd = os.open(ROOT, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        return _build_locked(project)
    finally:
        os.close(fd)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', choices=PROJECTS,
                        help='Update only this project, retaining all other catalog entries')
    build(parser.parse_args().project)
