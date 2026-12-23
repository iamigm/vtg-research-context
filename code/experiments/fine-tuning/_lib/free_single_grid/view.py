"""Free Single Grid의 결과 표시 설계.

한 대화의 원본을 실행별 JSON에 한 번만 둔다. 매 배치가 끝나면 평가 표본의
구간, 점수와 파일 주소만 샘플 색인으로 갱신한다. 좌측 탐색과 영상 시간축은
기존 Free 화면과 공유한다. 선택한 epoch의 원문 질문, 요청 timestamp, 실제
입력 PNG와 칸별 원본 PTS, 답변을 순서대로 표시한다. Test는 평가한 기록만
표시하고 학습 경로는 별도 탭으로 구분한다.

보고서에는 먼저 각 분할에서 실제로 평가한 분모와 Zero-shot 대비 성능,
Val 학습 곡선을 제시한다. 두 Test가 모두 완료되면 같은 영상의 Grid−Single
차이와 bootstrap 구간, 개선·악화의 예, 교정률과 훼손율을 제시한다.
가로축과 세로축, 범례, 단위가 있는 PNG와 PDF를 같은 자료에서 만든다.
중단 시 마지막으로 기록된 배치까지 남긴다. 계산과 게시는 CPU만 사용한다.
"""
import json
from pathlib import Path
from functools import lru_cache
from urllib.parse import urljoin
import cohort
import publish as shared
from .core import ARMS, RUN, OUT, MOD, META, COM, SHARED, VALID, MANIFEST, sha, read, write, save, stamp, group_path

WEB = RUN/'web'
OLD = MOD.parent/'image_reasoning_frozen'
PREVIOUS = MOD.parent/'proposal_guided_image_reasoning'
FAMILY = 'free-single-grid'
SIZES = {'train':256,'val':96,'test':256}

def assets():
    from image_reasoning_frozen.view import HTML
    nav=HTML[HTML.index('<div id="sample-layout"'):HTML.index('<div id="record"')]
    nav=nav.replace('ΔtIoU · 비교 − 기준','첫 예측 대비 ΔtIoU')
    for tag in ('initialCorrect','initialDamage'):
        start=nav.index(f'<option value="{tag}">')
        nav=nav[:start]+nav[nav.index('</option>',start)+9:]
    top=HTML[:HTML.index('<header>')].replace('Image Reasoning · Frozen','Free Single Grid')
    html=top+(MOD/'layout.html').read_text().replace('@navigation@',nav)+HTML[HTML.index('</div></div></main>'):]
    script=(OLD/'view.js').read_text()
    common=(script[:script.index('const scope=')]+script[script.index('const rawURL='):script.index('function methodName(')]
            +script[script.index('function lane('):script.index('function currentView()')])
    write(WEB/'view.js',common+'\n'+(MOD/'dialogue.js').read_text()+'\n'+(MOD/'view.js').read_text())
    css='\n'.join(p.read_text() for p in [OLD/'view.css',OLD/'interim.css',PREVIOUS/'view.css',MOD/'dialogue.css',MOD/'view.css'])
    write(WEB/'view.css',css)
    for name,file in [('style','view.css'),('script','view.js'),('data','sources.json')]:
        html=html.replace('@'+name+'@',shared.href(WEB/file,OUT))
    write(OUT/'detail.html',html)
    save(shared.marker(FAMILY),dict(open_in_new_tab=True,report_only_appendix=True))

@lru_cache(None)
def cohort_info(split):
    assert sha(MANIFEST)==read(COM/'protocol.json')['split']
    if split=='test':assert (META/'selection.json').exists()
    samples=cohort.annotated(cohort.get_split(),split)
    media=shared._media(samples,OUT)
    return {s['sample_key']:(s,media[s['video_id']]) for s in samples}

def events():
    file=META/'updates.jsonl'
    return [json.loads(line) for line in file.read_bytes().splitlines(keepends=True) if line.endswith(b'\n')] if file.is_file() else []

@lru_cache(5000)
def train_group(path,checksum):
    g=read(path)
    if sha(path)!=checksum:raise ValueError(f'Train record changed: {path}')
    assert len(g['rollouts'])==4 and g['split']=='train'
    return dict(split=g['split'],sample_key=g['sample_key'],video_id=g['video_id'],gt=g['gt'],query=g['query'],
      duration=g['duration'],arm=g['arm'],epoch=g['epoch'],initial_iou=g['initial']['iou'],path=str(path.relative_to(RUN)),
      outputs=[r['final'] for r in g['rollouts']])

@lru_cache(500)
def step(path,mtime):
    return read(path)

def train(events):
    records=[];steps={}
    for ev in events:
        if ev['split']=='train':steps[ev['arm'],ev['step']]=ev
    for (arm,n),ev in sorted(steps.items()):
        path=RUN/'training'/arm/'steps'/f'{n:04d}.json'
        info=step(path,path.stat().st_mtime_ns)
        assert info['order']==ev['keys'] and info['epoch']==ev['epoch'] and info['arm']==arm
        for key in info['order']:
            group=group_path('train',arm,info['epoch'],key)
            records.append(train_group(group,info['groups'][key]))
        steps[(arm,n)]=info
    return records,list(steps.values())

def refresh(data,records,version,final=False,failed=False):
    result=dict(splits={},counts=SIZES,run=shared.href(RUN,OUT),version=version,final=final,failed=failed,
                methods={},csv=[],board='../../../method-comparison/viewer.html',prompt=read(COM/'protocol.json')['prompt'])
    for r in data['samples']+records:
        scope=r['split'];key=r['sample_key'];arm=r['arm'];ep=r['epoch']
        s,media=cohort_info(scope)[key]
        shared._match(r,s)
        item=result['splits'].setdefault(scope,{}).setdefault(key,dict(key=key,id=s['video_id'],media=media,query=s['query'],
             gt=r['gt'],duration=s['D'],src=s['source_fps'],base=r['initial_iou'],groups={}))
        assert abs(item['base']-r['initial_iou'])<2e-7
        tag=arm+str(ep)
        assert tag not in item['groups']
        method=result['methods'].setdefault(scope,{}).setdefault(tag,dict(arm=arm,epoch=ep,n=0))
        method['n']+=1
        values=r['outputs'] if scope=='train' else [dict(iou=r['iou'],interval=r['final'],failure=r['failure'])]
        item['groups'][tag]=dict(path=str(r['path']),scores=[o['iou'] for o in values],
            intervals=[None if o['failure'] else o['interval'] for o in values],
            failures=[bool(o['failure']) for o in values],over=[max(o['interval'] or [0])>s['D'] for o in values])
        if scope!='train':
            item.update(baseline=r['baseline_interval'],baseline_iou=r['baseline_iou'])
    for scope,rows in result['splits'].items():
        result['splits'][scope]=[rows[key] for key in cohort_info(scope) if key in rows]
        if final:
            n={'train':6,'val':8,'test':2}[scope]
            assert len(rows)==SIZES[scope] and all(len(x['groups'])==n for x in rows.values())
    if final:assert set(result['splits'])==set(SIZES)
    for file in sorted((RUN/'metrics').glob('*.csv')):
        result['csv'].append(dict(name=file.stem,url=shared.href(file,OUT)))
    save(WEB/'sources.json',result)
    save(WEB/'latest.json',dict(version=version,final=final,failed=failed,at=stamp()))
    return {scope:len(rows) for scope,rows in result['splits'].items()}

def validate(entry,full=False):
    from baseline_validate import fits,sync_playwright
    from report_downloads import check_downloads
    from image_reasoning_frozen.view import check_navigation
    data=read(WEB/'sources.json')
    checks=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            for w,h,label in [(1440,1050,'desktop'),(390,844,'mobile')]:
                page=browser.new_page(viewport={'width':w,'height':h})
                page.set_default_timeout(15000)
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
                page.goto(urljoin(shared.BASE,entry['href']))
                frame=page.frame_locator('#detail-frame')
                find=frame.locator
                if data['splits']:
                    find('body[data-sample]').wait_for()
                    find('#video').evaluate("""async v=>{if(v.readyState<2)await new Promise((ok,bad)=>{v.onloadeddata=ok;setTimeout(()=>bad('video unavailable'),8000)})}""")
                    page.screenshot(path=str(OUT/f'preview_{label}.png'))
                    fits(page);fits(frame)
                    if full:
                        check_navigation(frame,find('#picker option').count())
                        for scope in ('train','val','test'):
                            find('#split').select_option(scope)
                            find(f'body[data-split={scope}][data-sample]').wait_for()
                            assert find('#picker option').count()==SIZES[scope]
                            if scope=='train':
                                find('#rollout').select_option('4')
                                find('body[data-rollout="4"]').wait_for()
                            for code in data['methods'][scope]:
                                find(f'#lanes [data-code="{code}"] .epoch-select').click()
                                find(f'body[data-run="{code}"][data-sample]').wait_for()
                                row=next(x for x in data['splits'][scope] if x['key']==find('#picker').input_value())
                                group=read(RUN/row['groups'][code]['path'])
                                selected=group['rollouts'][3 if scope=='train' else 0]
                                cards=find('#rounds .sg-card[data-arm="'+group['arm']+'"]')
                                assert cards.count()==5
                                for i,turn in enumerate(selected['rounds'],1):
                                    card=cards.nth(i)
                                    assert card.locator('img').get_attribute('src').endswith(turn['observation']['image'])
                                    assert card.locator('.sg-reply .sg-raw').all_text_contents()==[turn['task'] or '출력 없음',turn['timestamp_raw'] or '출력 없음',turn['answer'] or '출력 없음']
                                assert cards.last.locator('.sg-reply .sg-raw').text_content()==(selected['final']['answer'] or '출력 없음')
                                fits(frame)
                    assert find('.sg-image').evaluate_all("""async imgs=>{await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.length>0&&imgs.every(i=>i.naturalWidth===i.width||i.naturalWidth>0)}""")
                else:
                    find('#waiting').wait_for()
                page.locator('#tab-report').click()
                page.locator('#report h1').wait_for()
                page.locator('#report img').evaluate_all("async imgs=>Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}))")
                fits(page)
                check_downloads(page,OUT,'REPORT.md')
                assert not errors,errors
                page.close()
                checks.append(dict(width=w,height=h,scopes=list(data['splits']),full=full,passed=True))
        finally:browser.close()
    save(VALID/'viewer.json',dict(layouts=checks,at=stamp(),final=full))
