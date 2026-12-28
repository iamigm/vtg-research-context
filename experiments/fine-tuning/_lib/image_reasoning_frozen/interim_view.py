"""Read-only trajectory comparison for verified epochs, separate from final scoring."""
from pathlib import Path
from .core import RUN, META, read, save, write, group_path
from .view import HTML, LABEL, BASE, BOARD, cohort, shared, check, inspect, check_navigation

HERE = Path(__file__).resolve().parent
CONTROLS = """<header><h1>Image Reasoning Frozen</h1>
<b>Pre-observation (학습 전)</b><span>Charades-TimeLens pilot / Val 96 query</span></header>"""

def template():
    top, tail = HTML.split('<header>',1)
    html=top.replace('pilot 256 query','pilot Val 96 query')+CONTROLS+tail[tail.index('<div id="sample-layout"'):]
    html=html.replace('비교 − 기준','최종 − 처음')
    html=html[:html.index('교정·훼손은')]+'교정과 훼손은 첫 예측과 최종 예측이 tIoU 0.5를 넘나든 경우입니다.'+html[html.index('</p></div>',html.index('교정·훼손은')):]
    html=html[:html.index('Post-observation')]+ '모델이 가설을 세우고 확인할 시각을 정합니다. 동결된 모델이 추가 화면을 보고 가설을 검증합니다. '+html[html.index('사진 아래 숫자는'):]
    return html.replace('<option value="initialCorrect">첫 예측 대비 교정</option><option value="initialDamage">첫 예측 대비 훼손</option>','')

def script():
    source=(HERE/'view.js').read_text()
    reusable=source[:source.index('const scope=')]+source[source.index('const rawURL='):source.index('function currentView()')]
    reusable=reusable.replace('function roundCard(g,arm,j){','function roundCard(g,arm,j,index){').replace('g.rollouts[pick()]','g.rollouts[index]')
    reusable=reusable.replace('질문과 답변 전체 보기','정책에 준 지시와 생성 원문')
    reusable=reusable.replace('이미지에 던진 질문','새 화면에서 확인할 질문')
    check('pick()' not in reusable and 'g.rollouts[index]' in reusable,'trajectory rendering interface')
    return reusable+'\n'+(HERE/'interim.js').read_text()

def render(split, available, out, run, csv_names):
    assert available=={'val':{'B':[0]}}
    public=shared._media([s for scope in ('val',) for s in split[scope]],out)
    data=dict(run=shared.href(RUN,out),labels={"B":LABEL["B"]},splits={},methods={},csv=[],
              board=shared.href(BOARD.parent.parent.parent/'method-comparison/viewer.html',out),
              registry=shared.href(BASE/'web/registry.json',out),
              question=read(META/'run.json')['prompt'])
    images=set()
    for scope,n in [('val',96)]:
        methods={}
        for a,epochs in available[scope].items():
            for e in epochs:
                tag=a+str(e)
                methods[tag]=dict(arm=a,epoch=e,name='Pre-observation',
                       board='frozen-pre-val-epoch-0')
                if scope=='val':
                    header=read(RUN/f'evaluation/val/{a}/epoch_{e}/complete.json')
                    check(header['queries']==n,tag)
                    methods[tag]['miou']=header['miou']
        data['methods'][scope]=methods
        items=[]
        for sample in split[scope]:
            key=sample['sample_key']
            row=dict(key=key,id=sample['video_id'],query=sample['query'],media=public[sample['video_id']],groups={})
            plan=cohort.load_plan(sample)
            for tag,m in methods.items():
                path=group_path(scope,m['arm'],m['epoch'],key)
                group=read(path)
                check((group['sample_key'],group['split'],group['epoch'],group['arm'])==(key,scope,m['epoch'],m['arm']),tag)
                inspect(group,sample,plan,images)
                check(row.setdefault('base',group['initial']['iou'])==group['initial']['iou'],key)
                row['groups'][tag]=dict(path=path.relative_to(RUN).as_posix(),scores=[r['final']['iou'] for r in group['rollouts']],
                                       over=[max(r['final']['interval'] or [0])>group['duration'] for r in group['rollouts']],
                                       failures=[bool(r['final']['failure']) for r in group['rollouts']])
            items.append(row)
        check(len(items)==n and len(methods)>0,scope)
        data['splits'][scope]=items
    for path in sorted((run/'metrics').glob('*.csv')):
        data['csv'].append(dict(url=shared.href(path,out),name=csv_names.get(path.stem,path.stem)))
    web=run/'web'
    save(web/'sources.json',data)
    write(web/'view.js',script())
    write(web/'view.css',(HERE/'view.css').read_text()+'\n'+(HERE/'interim.css').read_text())
    html=template()
    for token,name in [('style','view.css'),('script','view.js'),('data','sources.json')]:
        html=html.replace('@'+token+'@',shared.href(web/name,out))
    write(out/'detail.html',html)
    return dict(media=public,images=len(images),comparisons=len(data['methods']['val']))

