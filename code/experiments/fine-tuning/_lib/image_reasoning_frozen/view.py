"""Build a compact, lazy viewer from the recorded trajectories and register verified comparisons."""
from __future__ import annotations

import fcntl
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin

import cohort
import publish as shared
from provenance import ROOT, COM, ART, SHARED, read, write, save, sha, encode
from .core import RUN, OUT, META, VALID, ARMS, records, group_path
from image_reasoning.statistics_report import scored
LABEL=dict(A="Post-observation · Open-ended VQA",B="Pre-observation · Visual Hypothesis Verification",initial="첫 예측")
from .report import CSV as CSV_NAMES

HERE=Path(__file__).resolve().parent
FAMILY='image-reasoning-frozen'
BASE=ART/'runs/charades-timelens/zero-shot-gt-sft/pilot/256'
BOARD=ROOT/'results'/BASE.relative_to(ART/'runs')
REGISTRY=COM/'fine_tuning_methods.json'
IDS=dict(A='frozen-post-vqa',B='frozen-pre-verification')
HTML="""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Image Reasoning · Frozen · Charades-TimeLens · pilot 256 query</title>
<link rel="stylesheet" href="@style@"><script defer src="@script@"></script></head>
<body><main id="source" data-url="@data@">
<header><h1>Image Reasoning · Frozen · Charades-TimeLens</h1>
<nav><label>pilot <select id="split"><option value="test">Test 256 query</option><option value="val">Val 96 query</option><option value="train">Train 256 query</option></select></label>
<label id="epoch-label" hidden>학습 시점 <select id="epoch"></select></label>
<label id="rollout-label" hidden>생성 경로 <select id="rollout"><option>1</option><option>2</option><option>3</option><option>4</option></select></label>
</nav></header>
<div id="note" class="small"></div>
<div id="sample-layout">
<aside class="panel selection" aria-label="샘플 탐색">
<div class="finder">
<input id="search" type="search" aria-label="질문, 영상 ID 또는 샘플 번호 검색" placeholder="query, video ID 검색" autocomplete="off">
<select id="sort" aria-label="정렬"><option value="order">평가 순서</option><option value="desc">상승 폭 순</option><option value="asc">하락 폭 순</option><option value="gap">차이 큰 순</option><option value="id">video ID 순</option></select>
<button id="reset" title="검색, 정렬, 필터 초기화">초기화</button>
</div>
<div class="filters">
<div id="sample-quick" role="group" aria-label="두 조건의 tIoU 변화"></div>
<select id="filter" aria-label="상세 필터">
<option value="all">상세 필터</option>
<option value="better" hidden>상승</option><option value="worse" hidden>하락</option><option value="equal" hidden>동률</option>
<option value="correct">@0.5 교정</option><option value="damage">@0.5 훼손</option>
<option value="invalid">무효 응답</option><option value="over">영상 길이 초과</option>
<option value="initialCorrect">첫 예측 대비 교정</option><option value="initialDamage">첫 예측 대비 훼손</option>
</select></div>
<div class="row list-head"><span id="count" aria-live="polite"></span><span>ΔtIoU · 비교 − 기준</span></div>
<div id="samples" role="group" aria-label="query 목록"></div>
<div class="pager">
<select id="picker" aria-label="질문 선택"></select>
<button id="prev" aria-label="이전 질문">←</button><strong id="position" aria-live="polite"></strong><button id="next" aria-label="다음 질문">→</button>
</div>
</aside>
<div id="sample-content">
<p id="status" role="status">관측 기록을 읽고 있습니다…</p>
<div id="record" hidden><section id="summary" class="panel">
<div><span id="id" class="small"></span><h2 id="query"></h2><video id="video" controls muted playsinline preload="metadata"></video><p id="budget" class="small note"></p><div id="sources"></div></div>
<div><h3>같은 질문에 어떤 구간을 답했나?</h3><p class="small">가로축은 영상 시간(초)입니다. 각 줄을 누르면 해당 구간이 재생됩니다. tIoU는 두 구간이 겹친 길이를 두 구간을 합친 길이로 나눈 값입니다. 1이면 정답과 완전히 일치합니다.</p>
<div id="score"></div><div id="lanes"></div><div class="legend"><b class="g">초록 막대와 옅은 배경 · 정답</b><b class="b">파란 막대 · 예측</b><b class="r">보라색 점 · 모델이 고른 시각</b><b class="a">주황색 선 · 추가 화면</b><b>검은 선 · 재생 위치</b></div>
<p class="small note">겹치는 시각은 아래에서 회차별로 확인할 수 있습니다. 교정·훼손은 기준과 비교의 최종 답을 tIoU 0.5에서 대조합니다. ‘첫 예측 대비’는 첫 답과 비교 열의 최종 답을 대조합니다.</p></div>
</section>
<details class="panel"><summary>첫 예측의 생성 원문과 2 FPS 입력 프레임</summary><div id="baseline"></div></details>
<section><h3>무엇을 다시 보고 답을 어떻게 바꿨나?</h3>
<p class="small">Post-observation은 화면만 보고 답할 질문을 만들고, Pre-observation은 확인할 가설을 세웁니다. 동결된 모델이 새 화면만 보고 각각 답하거나 검증합니다. 사진 아래 숫자는 원본 영상의 시각입니다. 관측 정책과 최종 답을 내는 모델에는 두 장씩 묶은 평균 시각을 표시합니다. 사진을 누르면 크게 볼 수 있습니다.</p>
<p class="small note">점수 변화는 마지막 답과 첫 답의 tIoU 차이입니다. <span class="plus">초록색은 상승</span>, <span class="minus">주황색은 하락</span>, 회색은 동점입니다.</p></section>
<div id="rounds"></div></div>
<details class="panel"><summary>통계표와 샘플별 결과 내려받기</summary><div id="downloads" class="links"></div></details>
</div></div></main><dialog id="preview"><div class="row"><b id="photo"></b><form method="dialog"><button>닫기</button></form></div>
<img id="full" alt=""><div class="links" id="actions"></div></dialog></body></html>
"""


def check(condition, msg):
    shared.require(condition, 'Image Reasoning · Frozen · '+str(msg))


def inspect(g, sample, plan, seen):
    """Independently verify all images, IDs, timestamps, reward and predictions before publication."""
    shared._match(g, sample)
    key=g['sample_key']
    def frames(meta):
        ids=meta['frame_ids']
        check(len(ids)%2==0 and ids==sorted(set(ids)) and meta['hw']==plan['hw'], key)
        check([plan['pts'][i] for i in ids]==meta['source_pts'], (key,'PTS'))
        check(len(meta['centers'])==len(meta['time_strings'])==len(ids)//2, key)
        check(len(meta['images'])==len(ids),key)
        for i,rel in zip(ids,meta['images']):
            check(rel==f'media/{key}/{i:06d}.png',rel)
            if rel not in seen:
                check((RUN/rel).stat().st_size>0,rel)
                seen.add(rel)
        return ids
    for name,cond in [('initial','B')]:
        check(frames(g[name+'_input'])==plan['conditions'][cond]['frame_ids'],(key,name))
        scored(g[name],g['gt'])
    check(len(g['rollouts'])==(4 if g['split']=='train' else 1),(key,'rollouts'))
    for i,r in enumerate(g['rollouts']):
        seen_ids=set(g['initial_input']['frame_ids'])
        check(len(r['rounds'])==3,(key,'turns'))
        for t in r['rounds']:
            obs=t['observation']
            ids=frames(obs)
            check(obs['seconds']==t['requested'] and seen_ids.isdisjoint(ids),key)
            seen_ids.update(ids)
            check(t['policy_tokens']<=48 and t['answer_tokens']<=48,key)
        check(len(seen_ids)==plan['Ntotal'] and sorted(seen_ids)==frames(r['merged_input']),(key,'budget'))
        reward=scored(r['final'],g['gt'])
        if g['split']=='train':
            check(abs(g['rewards'][i]-reward)<1e-7,(key,'reward'))


def projection(g, method):
    """Small derived timeline for the cross-experiment table. Raw text stays in groups."""
    r=g['rollouts'][0]
    answer,inputs,steps=r['final'],r['merged_input'],r['rounds']
    tag=g['split']
    return dict(sample_key=g['sample_key'],scope=tag,epoch=g['epoch'],method=method,
                query=g['query'],duration=g['duration'],video_id=g['video_id'],gt=g['gt'],
                **{k:answer[k] for k in ('answer','interval','failure','iou')},
                **{k:inputs[k] for k in ('frame_ids','source_pts','added','centers','time_strings','hw','visual_tokens')},
                timestamps=[s['requested'] for s in steps],
                request_frames=[s['observation']['frame_ids'] for s in steps],
                image_root=(RUN/'media').relative_to(ART).as_posix()+'/',
                trajectory=shared.href(OUT.parent.parent/'viewer.html',BOARD)+'#sample='+g['sample_key']
                    +'&split='+tag+('&epoch='+str(g['epoch']) if tag=='val' else ''))


def checked_projection(item, scope, samples, folder):
    """Recreate each comparison row from the raw selected policy and compare its digest."""
    check(folder.resolve()==RUN.resolve(),folder)
    path=RUN/'web/comparison'/scope/(item['method']+'.jsonl')
    check(sha(path)==item['splits'][scope],path)
    method=item['method']
    arm=method
    ep=read(META/'selection.json')[arm]['epoch']
    seen={}
    for row,sample,group in zip(shared.lines(path),samples,
                               records(scope,arm,ep if scope=='val' else None),strict=True):
        key=sample['sample_key']
        shared._match(row,sample)
        check(row['epoch']==ep and key==row['sample_key'] and key not in seen and
              row==projection(group,method),(key,'unverified comparison'))
        seen[key]=scored(row,row['gt'])
    return path,seen


def render(split,best):
    """Publish an index of per-query paths and filter values. Fetch a single query on demand."""
    public=shared._media([s for scope in ('train','val','test') for s in split[scope]],OUT)
    plans={s['sample_key']:cohort.load_plan(s) for scope in ('train','val','test') for s in split[scope]}
    meta=read(META/'run.json')
    web=RUN/'web'
    data=dict(run=shared.href(RUN,OUT),labels=LABEL,ids=IDS,best=best,splits={},csv=[])
    projected={k:{} for k in IDS}
    existing={}
    images=set()
    for scope,epochs in [('test',[None]),('val',range(4)),('train',range(1,4))]:
        data['splits'][scope]={}
        for epoch in epochs:
            items=[]
            for sample,*groups in zip(split[scope],*(records(scope,a,epoch) for a in ARMS),strict=True):
                key=sample['sample_key']
                for g in groups:
                    inspect(g,sample,plans[key],images)
                    check(g['sample_key']==key and all(g[n]['iou']==groups[0][n]['iou'] for n in ('initial',)),key)
                    a=g['arm']
                    if scope=='test' or (scope=='val' and epoch==best[a]):
                        check(g['epoch']==best[a],(key,'selection'))
                        methods=[a]
                        for method in methods:
                            projected[method].setdefault(scope,[]).append(projection(g,method))
                g=groups[0]
                p={a:group_path(scope,a,epoch,key).relative_to(RUN).as_posix() for a in ARMS}
                scores=[list(xs) for xs in zip(*([r['final']['iou'] for r in g['rollouts']] for g in groups),strict=True)]
                invalid=[any(r['final']['failure'] for r in rows) for rows in zip(*(g['rollouts'] for g in groups),strict=True)]
                over=[any(max(r['final']['interval'] or [0])>g['duration'] for r in rows)
                      for rows in zip(*(g['rollouts'] for g in groups),strict=True)]
                items.append(dict(key=key,id=g['video_id'],query=g['query'],media=public[g['video_id']],groups=p,
                                  scores=scores,base=g['initial']['iou'],invalid=invalid,over=over))
            data['splits'][scope]['best' if epoch is None else str(epoch)]=items
    for p in sorted((RUN/'metrics').rglob('*.csv')):
        data['csv'].append(dict(path=p.relative_to(RUN).as_posix(),label=CSV_NAMES.get(p.stem,p.stem)+' CSV'))
    check(data['csv'],'missing result tables')
    save(web/'sources.json',data)
    for ext in ('js','css'):
        write(web/('view.'+ext),(HERE/('view.'+ext)).read_text())
    write(OUT/'detail.html',HTML.replace('@style@',shared.href(web/'view.css',OUT))
          .replace('@script@',shared.href(web/'view.js',OUT)).replace('@data@',shared.href(web/'sources.json',OUT)))
    entries=[]
    for k,scopes in projected.items():
        control=False
        digests={}
        for scope,rows in scopes.items():
            path=web/'comparison'/scope/(k+'.jsonl')
            write(path,''.join(encode(row)+'\n' for row in rows))
            digests[scope]=sha(path)
        label=LABEL[k]
        entries.append(dict(id=IDS[k],label=label,run=RUN.relative_to(ROOT).as_posix(),run_id=meta['run_id'],
                            format='frozen_reasoner',method=k,control=control,splits=digests))
    return data,public,entries,len(images)


def check_navigation(scope,count):
    rows=scope.locator('#samples .sample')
    picker=scope.locator('#picker')
    check(rows.count()==count and picker.locator('option').count()==count,'sample count')
    desktop=scope.locator('body').evaluate('(body)=>innerWidth>950')
    check(scope.locator('#samples').is_visible()==desktop and picker.is_visible()!=desktop,'sample navigation layout')
    if desktop:
        check(scope.locator('.selection').bounding_box()['x']<scope.locator('#sample-content').bounding_box()['x'],'left sample panel')
    for i in (count-1,0):
        row=rows.nth(i)
        key=row.get_attribute('data-key')
        if desktop:
            row.click()
        else:
            picker.select_option(key)
        scope.locator('body[data-sample="'+key+'"]').wait_for()
        check(picker.input_value()==key and row.get_attribute('aria-current')=='true','active sample')
        check(scope.locator('#position').inner_text()==f'{i+1} / {count}','sample position')
        check(scope.locator('#prev').is_disabled()==(i==0) and scope.locator('#next').is_disabled()==(i==count-1),'sample boundaries')
    scope.locator('#search').fill('___no_such_query___')
    check(rows.count()==0 and picker.is_disabled() and scope.locator('#record').is_hidden(),'empty search')
    scope.locator('#reset').click()
    scope.locator('body[data-sample="'+key+'"]').wait_for()
    check(rows.count()==count,'reset search')


def check_detail(page,scope,data,outer=True):
    """Exercise a sample link, frame click, split switch, and all four Train trajectories."""
    from baseline_validate import fits
    scope.locator('body[data-split=test][data-sample]').wait_for()
    count=len(data['splits']['test']['best'])
    check_navigation(scope,count)
    check(scope.locator('#rounds .card').count()==8,'full walk')
    check(scope.locator('#lanes .track').count()==4,'Test methods')
    check(scope.locator('#turn1 .card.B .verdict').count()==1,'hypothesis verdict')
    check(scope.locator('#video').evaluate("""async v=>{
        if(v.readyState<1)await new Promise((ok,fail)=>{v.onloadedmetadata=ok;setTimeout(()=>fail('metadata timeout'),15000)});
        v.muted=true;await v.play();await new Promise((ok,fail)=>{v.ontimeupdate=ok;setTimeout(()=>fail('video timeout'),9000)});
        v.pause();return v.videoWidth>0;
    }"""),'video playback')
    fits(scope)
    imgs=scope.locator('#rounds img')
    sizes=imgs.evaluate_all("async a=>{await Promise.all(a.map(im=>{im.loading='eager';return im.decode()}));return a.map(i=>i.naturalWidth)}")
    check(sizes and all(sizes),'empty gallery')
    scope.locator('#turn1 .card.A .pair button').first.click()
    scope.locator('#preview[open]').wait_for()
    scope.locator('#preview form button').click()
    scope.locator('#next').click()
    key=data['splits']['test']['best'][1]['key']
    scope.locator('body[data-sample="'+key+'"]').wait_for()
    if outer:
        page.wait_for_function("key=>location.hash.includes('sample='+key)",arg=key)
        page.reload()
        scope.locator('body[data-sample="'+key+'"]').wait_for()
    scope.locator('#search').fill(key)
    check(scope.locator('#picker option').count()==1,'sample search')
    scope.locator('#search').fill('')
    scope.locator('#sort').select_option('gap')
    scope.locator('#split').select_option('val')
    scope.locator('body[data-split=val][data-sample]').wait_for()
    check(scope.locator('#picker option').count()==len(data['splits']['val']['3']),'Val sample size')
    scope.locator('#epoch').select_option('0')
    scope.locator('body[data-epoch="0"][data-sample]').wait_for()
    scope.locator('#split').select_option('train')
    scope.locator('body[data-split=train][data-sample]').wait_for()
    check(scope.locator('#picker option').count()==len(data['splits']['train']['3']),'Train sample size')
    for item in ('2','3','4','1'):
        scope.locator('#rollout').select_option(item)
        scope.locator('body[data-rollout="'+item+'"][data-sample]').wait_for()
    fits(scope)
    return len(sizes)


def check_layout(browser,entry,data,small):
    from baseline_validate import fits
    from report_downloads import check_downloads
    w,h=(390,844) if small else (1440,1050)
    page=browser.new_page(viewport={'width':w,'height':h})
    issues=[]
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.on('response',lambda r:issues.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
    page.goto(shared.BASE)
    link=page.locator('nav.tuning-links a[href="'+entry['href']+'"]')
    check(link.count()==1 and link.get_attribute('target')=='_blank','family link')
    page.goto(urljoin(shared.BASE,entry['href']))
    frame=page.frame_locator('#detail-frame')
    frame.locator('body[data-split=test][data-sample]').wait_for()
    frame.locator('#video').evaluate("""async v=>{if(!v.readyState)await new Promise((ok,fail)=>{
      v.addEventListener('loadeddata',ok,{once:true});v.preload='auto';setTimeout(()=>fail('preload'),15000)})}""")
    page.screenshot(path=str(OUT/('preview_mobile.png' if small else 'preview_desktop.png')))
    images=check_detail(page,frame,data)
    fits(page)
    page.locator('#tab-report').click()
    for name in ('REPORT.md','APPENDIX.md'):
        if name=='APPENDIX.md':
            page.locator('#reference-menu>summary').click()
            page.locator('#reference-list a[data-view="pilot/256/APPENDIX.md"]').click()
        page.locator('#source-md[href$="'+name+'"]').wait_for()
        page.locator('#report h1').wait_for()
        check_downloads(page,OUT,name)
        sizes=page.locator('#report img').evaluate_all("""async imgs=>{
            await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.map(i=>i.naturalWidth)
        }""")
        check(len(sizes)==(OUT/name).read_text().count('![') and all(sizes),'report images')
        fits(page)
    page.locator('#tab-result').click()
    frame.locator('body[data-sample]').wait_for()
    page.close()
    check(not issues,issues)
    return dict(width=w,height=h,playback=True,md_pdf_downloads=True,images=images,train_rollouts=4,deep_link=True)


def check_board(browser,bundle,entries):
    """Test each new method against all earlier methods in both directions, without repeated HTTP reloads."""
    from baseline_validate import fits
    import csv
    counts={}
    for scope,b in bundle.items():
        p=browser.new_page(viewport={'width':1320,'height':1040})
        issues=[]
        p.on('pageerror',lambda err:issues.append(str(err)))
        p.goto(urljoin(shared.BASE,(BOARD.parent.parent/'viewer.html').relative_to(SHARED).as_posix())+
               '#ref=B&vs='+IDS['A']+'&split='+scope)
        frame=p.frame_locator('#detail-frame')
        frame.locator('body[data-split="'+scope+'"] #board[data-pair="B/'+IDS['A']+'"]').wait_for()
        frame.locator('#observation[data-ready] .rgb-grid canvas').nth(3).wait_for()
        check(frame.locator('#observation a[href*="image-reasoning-frozen/viewer.html"]').count()==1,'trajectory link')
        fits(frame)
        ids=[m['id'] for m in b['methods'] if m['primary']]
        new={e['id'] for e in entries if scope in e['splits']}
        check(new.issubset(ids),'missing methods')
        pairs=[x for x in b['pairs'] if x['left'] in ids and x['right'] in ids
               and (x['left'] in new or x['right'] in new)]
        total=frame.locator('body').evaluate("""(body, checks)=>{
          for(const {left,right,delta,n} of checks){
            changePair(byId(left),byId(right));
            const actual=[...document.querySelectorAll('#scores tbody tr:last-child td')].map(e=>e.textContent);
            if(JSON.stringify(actual)!==JSON.stringify(delta)||document.querySelectorAll('.sample').length!==n)
              throw Error('incorrect comparison '+left+' / '+right);
          }return checks.length
        }""",pairs)
        check(total==len(ids)*(len(ids)-1)-(len(ids)-len(new))*(len(ids)-len(new)-1),'directed pairs')
        with p.expect_download() as event:frame.locator('#export').click()
        with event.value.path().open(encoding='utf-8-sig',newline='') as stream:
            rows=list(csv.DictReader(stream))
        check([r['sample_key'] for r in rows]==b['order'],'comparison CSV')
        check(not issues,issues)
        counts[scope]=total
        p.close()
    return counts


def publish():
    from baseline_validate import check_media,fetch,sync_playwright
    import report_downloads
    gate=read(META/'scored.json')
    check(gate['complete'] and gate['selection_sha256']==sha(META/'selection.json'),'selection or scoring')
    best={k:r['epoch'] for k,r in read(META/'selection.json').items()}
    manifest=cohort.get_split()
    split={k:cohort.annotated(manifest,k) for k in ('train','val','test')}
    check(sha(cohort.MANIFEST)==read(META/'run.json')['split_sha256'],'fixed split')
    check(all((OUT/name).is_file() for name in ('REPORT.md','APPENDIX.md')),'missing report')
    data,media,entries,images=render(split,best)
    try:
        check(fetch(shared.BASE)==shared.INDEX.read_bytes(),'wrong server')
    except (OSError,AssertionError,ValueError):
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)
    detail=urljoin(shared.BASE,(OUT/'detail.html').relative_to(SHARED).as_posix())
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check_media,[urljoin(detail,p) for p in media.values()]))
    with (COM/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        registry=read(REGISTRY)
        from .interim_board import remove_interim
        remove_interim(registry, entries[0]['run_id'])
        # Do not replace registered source runs or reorder future additions on a report refresh.
        for item in entries:
            current=next((m for m in registry['methods'] if m['id']==item['id']),None)
            if current is None:registry['methods'].append(item)
            else:check(current==item,('registered method changed',item['id']))
        existing={f['href'] for f in read(shared.CATALOG)['families']}
        marker=shared.marker(FAMILY)
        paths=[REGISTRY,marker,BOARD/'detail.html',*(BASE/'web'/f for f in ['compare.js','compare.css','registry.json','sources.json'])]
        previous={p:p.read_text() if p.exists() else None for p in paths}
        try:
            save(REGISTRY,registry)
            bundle,_=shared.render(BASE,BOARD,split)
            save(marker,dict(open_in_new_tab=True,report_only_appendix=True))
            families=shared.build_index.build(project=ROOT.name)
            check(existing<={f['href'] for f in families},'lost family')
            [entry]=[f for f in families if f['project']==ROOT.name and f['family']==FAMILY]
            report_downloads.export(entry,OUT)
            check(fetch(shared.BASE)==shared.INDEX.read_bytes(),'index')
            check(fetch(urljoin(shared.BASE,entry['href']))==(OUT.parent.parent/'viewer.html').read_bytes(),'viewer')
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
                try:
                    layouts=[check_layout(browser,entry,data,small) for small in (False,True)]
                    pairs=check_board(browser,bundle,entries)
                finally:browser.close()
        except BaseException:
            for path,saved in previous.items():
                if saved is None:path.unlink(missing_ok=True)
                else:write(path,saved)
            shared.build_index.build(project=ROOT.name)
            raise
    result=dict(viewer=entry['href'],media_206=len(media),layouts=layouts,errors=[],images=images,
                directed_comparisons=pairs,registered=[x['id'] for x in entries])
    save(VALID/'viewer.json',result)
    return result


if __name__=='__main__':
    print(encode(publish()))
