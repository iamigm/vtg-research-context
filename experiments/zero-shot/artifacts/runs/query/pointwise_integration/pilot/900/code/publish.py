"""Publish completed runs via the project generator. Retain the original smoke preview path."""
from study import *
import tempfile,re,shutil,subprocess
from urllib.parse import unquote,urlsplit
from urllib.request import urlopen,Request
W=A/'web';F=D.parents[1]
ROOT_URL='http://127.0.0.1:8780/'
def address(p):return ROOT_URL+p.relative_to(E).as_posix()
def rel(p,folder):return os.path.relpath(p,folder)
def write_live():
    if not (D/'REPORT.md').exists():
        atomic(D/'REPORT.md',f"""# Pointwise integration · Zero-shot · pilot 900 query

**검증 및 실행 중입니다.** 1차와 같은 900 query에서 Qwen3-VL-8B-Instruct가 timestamp별 frame-level label이나 score를 사용해 사건의 span을 찾는지 확인합니다. Direct span generation(A), 영상과 text를 함께 쓰는 V, 영상 길이와 text만 쓰는 T를 비교합니다.

본 평가 대상은 19조건 × 900 query입니다. 전체 채점과 CSV 검증을 마치면 이 페이지에 최종 보고서가 표시됩니다. 그 전에는 [실행 상태]({rel(META/'status.json',D)})에서 검증 단계와 완료한 응답 수를 확인할 수 있습니다.

종료 token이 없어도 유효한 구간이 읽히면 tIoU를 계산합니다. 기존 응답에도 같은 기준을 적용합니다. 입력과 각 위치에서 확률이 가장 높은 token을 고르는 방식, 최대 512 token은 유지하며 CUDA Graph로 생성 단계를 가속했습니다. 주 비교 세 가지가 있는 V는 단건으로 유지하고, 긴 응답이 많은 T는 실행 도중부터 최대 72개씩 처리합니다. 배치와 단건 차이의 사후 분석은 [판단 기록](DEVIATIONS.md)에 정리했습니다.

[실험 설계](SPEC.md) · [판단 기록](DEVIATIONS.md)
""")
def build(final):
    import family_catalog as fc,build_index as bi,reviewed_reports as reviewed
    assert (E/'index.html').is_file()
    if not final:
        write_live()
        if (VALID/'smoke_1.json').is_file() and not (META/'inference_complete.json').exists():
            sm=read(VALID/'smoke_1.json')
            lines=['# Pointwise integration · pilot 900 query · 검증 중간 기록',
                   '이 페이지는 실행 전 검증과 채점 변경 기록입니다. 본 평가의 분모는 조건별 900 query입니다.',
                   f"20 query × 19조건에서 {sm['parsed']}/380개({sm['parse_rate']*100:.2f}%)가 파싱됐습니다. 기존에 종료 token까지 요구했을 때 유효한 답은 {sm['valid']}/380개입니다. 오류는 {len(sm['errors'])}건입니다.",
                   f"[smoke 판정]({rel(VALID/'smoke_1.json',D)}) · [실행 상태]({rel(META/'status.json',D)})"]
            if (VALID/'batch_single.json').is_file():
                ck=read(VALID/'batch_single.json')
                lines.extend([f"최초 판정에서 단건과 배치의 구간이 {ck['different']}/50개({ck['rate']*100:.1f}%) 달라 최초에는 batch 크기 {ck['limit']}로 실행했습니다.",f"[50개 대응 결과]({rel(VALID/'batch_single.json',D)})"])
            if (VALID/'rescoring.json').exists():
                rc=read(VALID/'rescoring.json')
                lines.append(f"수정 명세에 따라 답이 끝나지 않아도 유효한 구간을 채점합니다. smoke에서 {rc['smoke_valid']}/380개가 유효하고, 배치와 단건의 차이는 {rc['batch_different']}/50개입니다. 사용자 지시로 2% 기준은 진단용으로 전환하고, V는 단건으로 유지하며 남은 T는 최대 72개씩 처리합니다. [재채점 검증]({rel(VALID/'rescoring.json',D)})")
            atomic(D/'APPENDIX.md','\n\n'.join(lines)+'\n')
    old=read(E/'artifacts/maintenance/family_catalog.json')
    smoke=read(META/'manifest.json')['smoke_keys']
    rows=readqueries()
    choices=dict(final=final,smoke=smoke,first=rows[0]['sample_key'] if final else smoke[0])
    if final:
        scores={}
        with gzip.open(ANS/'answer_table.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                k=r['sample_key'];s=scores.setdefault(k,[])
                assert METHODS[len(s)]==r['input_mode']+'+'+r['condition']
                s.append([float(r['iou']),int(r['valid']),int(r['parse_ok'])])
        assert len(scores)==900 and all(len(v)==19 for v in scores.values())
        choices['scores']=scores
    write(W/'choices.json',choices)
    for n in ['detail.css','detail.js']:atomic(W/n,(CODE/n).read_text())
    with tempfile.TemporaryDirectory(dir=VALID) as t:
        stage=Path(t);sd=stage/D.relative_to(E);sd.mkdir(parents=True)
        for name in ['REPORT.md','APPENDIX.md','SPEC.md','DEVIATIONS.md']:
            if (D/name).exists():shutil.copyfile(D/name,sd/name)
        (sd/'detail.html').write_text((CODE/'detail.html').read_text().replace('__RUN__',rel(A,D)))
        write(stage/A.parents[1].relative_to(E)/'overview/web/view_groups.json',dict(report_only_appendix=True,open_in_new_tab=True))
        roots=(fc.ROOT,bi.ROOT,reviewed.refresh)
        try:
            fc.ROOT=bi.ROOT=stage
            reviewed.refresh=lambda projects:None
            fc.FAMILIES['pointwise_integration']='Pointwise integration'
            built=fc.build_family_catalog({'zero-shot':'Zero-shot'},write_catalog=False)
        finally:fc.ROOT,bi.ROOT,reviewed.refresh=roots
        assert len(built)==1
        family=built[0];manifest=read(stage/family['manifest'])
        old_ref=rel(E/family['manifest'],F)
        family['manifest']=(W/'view_manifest.json').relative_to(E).as_posix()
        write(W/'view_manifest.json',manifest)
        shell=(stage/family['href']).read_text().replace(old_ref,rel(W/'view_manifest.json',F))
        shell=shell.replace('data-catalog="'+rel(E/'artifacts/maintenance/family_catalog.json',F)+'"','data-catalog="'+rel(W/'catalog.json',F)+'"')
        shell=shell.replace('href="'+rel(E/'index.html',F)+'"','href="'+rel(W/'catalog.html',F)+'"')
        assert rel(W/'catalog.json',F) in shell and rel(W/'view_manifest.json',F) in shell
        atomic(D/'detail.html',(sd/'detail.html').read_text())
        atomic(F/'viewer.html',shell)
    merged=sorted([x for x in old['families'] if x['href']!=family['href']]+[family],key=lambda x:x['href'])
    cat=dict(old,families=merged)
    write(W/'catalog.json',cat)
    doc=bi._document(merged,{p:bi.PROJECTS[p] for p in cat['project_order']})
    doc=doc.replace('<head>','<head><base href="'+rel(E,W)+'/">',1)
    link=family['href']
    start=doc.index('<h3><a href="'+link+'"')
    pos=doc.index('</h3>',start)+5
    doc=doc[:pos]+f'<p><a href="{link}?view=pilot%2F900%2FREPORT.md" target="_blank" rel="noopener">보고서 ↗</a> · '+('평가 완료' if final else '실행 중')+'</p>'+doc[pos:]
    doc=doc.replace('<h1>실험 목록</h1>','<h1>실험 목록</h1><p>Pointwise integration을 포함한 목록입니다. <a href="index.html">공통 목록 열기</a></p>')
    atomic(W/'catalog.html',doc)
    return family
def check_local(final):
    data=read(W/'view_manifest.json')
    assert data['default']=='pilot/900/detail.html'
    assert all((F/item['href']).exists() for item in data['entries'])
    assert len(data['entries'])==(5 if final or (D/'APPENDIX.md').exists() else 4)
    n=0
    for p in D.glob('*.md'):
        for u in re.findall(r'\]\(([^)\s]+)\)',p.read_text()):
            url=urlsplit(u)
            if url.scheme:continue
            target=(D/unquote(url.path)).resolve()
            assert target.is_relative_to(E) and target.is_file(),(p,u)
            n+=1
    with urlopen(ROOT_URL,timeout=8) as resp:
        html=resp.read().decode()
        assert resp.status==200 and '실험 목록' in html
    for path in [W/'catalog.html',F/'viewer.html',D/'detail.html',D/'REPORT.md',W/'view_manifest.json',META/'status.json']:
        with urlopen(address(path),timeout=10) as resp:assert resp.status==200 and resp.read(10)
    q=readqueries()[0]
    with urlopen(Request(address((D/q['media']).resolve()),headers={'Range':'bytes=0-63'}),timeout=10) as resp:
        assert resp.status==206 and len(resp.read())==64
    return dict(local_links=n,index_status=200,global_index_listed='query/pointwise_integration/viewer.html' in html,
              global_index_updated_by_run=False,catalog=address(W/'catalog.html'),viewer=address(F/'viewer.html'),
              report=address(F/'viewer.html')+'?view=pilot%2F900%2FREPORT.md',final=final)
def browser(final):
    deps=E/'_shared/timelens'
    sys.path.insert(0,str(deps/'browser_deps'))
    os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(deps/'browser_cache')
    from playwright.sync_api import sync_playwright
    ld=str(deps/'browser_libs/usr/lib/x86_64-linux-gnu')
    fonts=COST/'cache/fonts.conf'
    atomic(fonts,'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>'+str(E/'artifacts/common/ui/fonts')+'</dir><dir>/usr/share/fonts</dir><cachedir>'+str(COST/'cache/fonts')+'</cachedir></fontconfig>')
    env=dict(os.environ,LD_LIBRARY_PATH=ld+':'+os.environ.get('LD_LIBRARY_PATH',''),FONTCONFIG_FILE=str(fonts))
    results=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,env=env,args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required'])
        for kind,w,h in [('desktop',1440,970),('mobile',390,844)]:
            p=b.new_page(viewport={'width':w,'height':h})
            p.set_default_timeout(15000)
            errors=[];p.on('pageerror',lambda exc:errors.append(str(exc)))
            p.goto(address(W/'catalog.html'))
            p.locator('#search').fill('pointwise integration')
            link=p.locator('h3 a[href*="pointwise_integration/viewer.html"]')
            assert link.count()==1 and link.get_attribute('target')=='_blank'
            assert link.evaluate('el=>el.href')==address(F/'viewer.html')
            assert p.locator('a[href*="pointwise_integration/viewer.html?view="]').count()==1
            p.goto(address(F/'viewer.html'))
            fr=p.frame_locator('#detail-frame')
            fr.locator('#record').wait_for(state='visible')
            assert fr.locator('#scores tr').count()==19 and fr.locator('#sample option').count()==900
            assert len(fr.locator('#notes').inner_text().splitlines())==65
            assert fr.locator('body').evaluate('el=>el.scrollWidth<=innerWidth+2')
            assert p.evaluate('document.body.scrollWidth<=innerWidth+2')
            trial=fr.locator('#video').evaluate("""async v=>{
              try{await Promise.race([v.play(),new Promise((_,reject)=>setTimeout(()=>reject(Error('timeout')),6000))]);await new Promise(resolve=>setTimeout(resolve,350));v.pause();return {ready:v.readyState,time:v.currentTime,width:v.videoWidth}}
              catch(e){return {error:e.message}}}""")
            assert trial.get('width') and trial['time']>0,trial
            if final:p.screenshot(path=str(D/('preview_'+kind+'.png')))
            fr.locator('#method').select_option('T+decoy')
            fr.locator('#selected').filter(has_text='T+decoy').wait_for()
            assert fr.locator('#lanes .lane').count()==7
            key=fr.locator('#sample').input_value()
            fr.locator('#search').fill(key)
            fr.locator('#sample option').nth(1).wait_for(state='detached')
            assert fr.locator('#sample option').count()==1
            permalink=fr.locator('#permalink').evaluate('el=>el.href')
            p.goto(permalink)
            fr.locator('#selected').filter(has_text='T+decoy').wait_for()
            assert fr.locator('#sample').input_value()==key
            if final:
                fr.locator('#sort').select_option('loss')
                fr.locator('#filter').select_option('down')
                fr.locator('#filter').select_option('')
            p.locator('#analysis-tabs button[data-view="pilot/900/REPORT.md"]').click()
            p.locator('#report h1').first.wait_for()
            assert 'Pointwise integration' in p.locator('#report h1').first.inner_text()
            if final:
                assert p.locator('#report table').count()>=10
                assert p.locator('#report img').count()==6
                for im in p.locator('#report img').all():
                    im.scroll_into_view_if_needed()
                    assert im.evaluate('async el=>{await el.decode();return el.naturalWidth>400 && el.width<=el.parentElement.clientWidth+2}')
            assert not errors,errors
            results.append(dict(viewport=kind,video=trial,passed=True))
            p.close()
        b.close()
    return results
def main(final):
    if final or (META/'inference_complete.json').exists():
        from pointwise_integration.refresh import main as refresh
        return refresh()
    build(final)
    result=check_local(final)
    try:result['browser']=browser(final)
    except Exception as e:
        import traceback
        traceback.print_exc()
        result['browser_error']=str(e)
    write(VALID/('publication.json' if final else 'live_view.json'),result)
    print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':main('--live' not in sys.argv)

