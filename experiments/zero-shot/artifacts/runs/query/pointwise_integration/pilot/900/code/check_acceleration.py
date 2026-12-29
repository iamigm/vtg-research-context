"""Post-hoc audit of the handoff, the original batch gate, and time. Read saved answers only."""
from analysis import one
from study import *
from scoring import evaluated
from statistics import mean,median
from urllib.parse import urlencode
def batch_audit(rows):
    pairs=[]
    for item in read(VALID/'batch_single.json')['rows']:
        k,m=item['sample_key'],item['method']
        b,s=[evaluated(read(VALID/g/m/(k+'.json'))) for g in ('smoke_1','single')]
        assert b['input_sha256']==s['input_sha256'] and s['batch_size']==1
        gt=rows[k]['gt']
        x,y=iou(b['pair'],gt),iou(s['pair'],gt)
        pairs.append(dict(sample_key=k,method=m,batch=b['batch_size'],gt=gt,batched=b['pair'],single=s['pair'],
            batch_iou=x,single_iou=y,delta_pp=100*(x-y),different=b['pair']!=s['pair'],tokens_match=b['ids']==s['ids']))
    def summary(a):
        return dict(n=len(a),different=sum(x['different'] for x in a),batch_miou=mean(x['batch_iou'] for x in a),
            single_miou=mean(x['single_iou'] for x in a),mean_delta_pp=mean(x['delta_pp'] for x in a),
            mean_absolute_delta_pp=mean(abs(x['delta_pp']) for x in a),same_score=sum(x['delta_pp']==0 for x in a),
            up5=sum(x['delta_pp']>=5-1e-10 for x in a),down5=sum(x['delta_pp']<=-5+1e-10 for x in a),
            max_abs_pp=max(abs(x['delta_pp']) for x in a))
    result=dict(post_hoc=True,scope='50 paired smoke responses, 20 queries. Batch minus single. Not a cohort estimate.',
                rows=pairs,all=summary(pairs),by_mode={z:summary([p for p in pairs if p['method'][0]==z]) for z in 'VT'})
    assert result['all']['different']==read(VALID/'rescoring.json')['batch_different']
    write(VALID/'batch_impact.json',result)
    return result['all']
def costs():
    timings={}
    events=[json.loads(l) for l in open(COST/'events.jsonl') if l.endswith('\n')]
    for mode in ['main','accelerated']:
        e=[x for x in events if x['stage']==mode]
        times=[x['wall_seconds'] for x in e if x['event']=='generation' and x['batch'][0][0]=='T' and x['output_tokens']==512]
        q=[x['wall_seconds'] for x in e if x['event']=='query']
        timings[mode]=dict(T_512_n=len(times),T_512_seconds_median=median(times),query_n=len(q),query_seconds_mean=mean(q))
    return timings
def browser(k,m,v):
    import publish
    deps=E/'_shared/timelens'
    sys.path.insert(0,str(deps/'browser_deps'))
    os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(deps/'browser_cache')
    from playwright.sync_api import sync_playwright
    ld=str(deps/'browser_libs/usr/lib/x86_64-linux-gnu')
    env=dict(os.environ,LD_LIBRARY_PATH=ld+':'+os.environ.get('LD_LIBRARY_PATH',''),FONTCONFIG_FILE=str(COST/'cache/fonts.conf'))
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,env=env,args=['--no-sandbox','--disable-dev-shm-usage'])
        p=b.new_page();p.set_default_timeout(12000)
        p.goto(publish.address(publish.F/'viewer.html')+'?view=pilot%2F900%2Fdetail.html#'+urlencode(dict(key=k,method=m)))
        fr=p.frame_locator('#detail-frame')
        row=fr.locator('#scores tr[aria-selected=true]')
        row.wait_for()
        cells=row.locator('td').all_text_contents()
        assert fr.locator('#sample').input_value()==k and cells[0]==m and cells[4]=='미종료 · 채점' and abs(float(cells[2])-v)<=.000501,cells
        b.close()
    return dict(key=k,method=m,cells=cells,iou=v)
def main():
    hand=read(META/'handoff.json');old=[];stats=collections.Counter()
    rows={q['sample_key']:dict(q,order=i+1) for i,q in enumerate(readqueries())}
    restored=read(A/'web/readable.json')
    best=(-1.,'','')
    for p in sorted((A/'checkpoints').glob('*/*.json')):
        r=read(p);k,m=p.stem,p.parent.name
        q=rows[k];item=one(q,r,m)
        assert r['batch_size']==1
        if 'scoring' not in r:
            old.append((str(p.relative_to(A)),sha(p)))
            if item['readable_without_eos']:
                assert restored[k][m]==[item['start'],item['end']]
                stats['previously_excluded']+=1
                best=max(best,(item['iou'],k,m))
        else:
            assert r['valid']==item['valid']
            stats['revised']+=1
        stats['checked']+=1
    assert len(old)==hand['completed'] and digest(old)==hand['checkpoint_sha256']
    stats['stored_greedy_without_eos']=sum(not read(SOURCE/'rollouts'/(k+'.json'))['result']['candidates'][0]['stopped_on_eos'] for k in rows)
    result=dict(as_of=stamp(),original_sha256=digest(old),unchanged=len(old),scores=stats,batch_impact=batch_audit(rows),times=costs())
    print(result,flush=True)
    result['viewer']=browser(best[1],best[2],best[0])
    write(VALID/'acceleration.json',result)
    print('Browser',result['viewer'])
    write(META/'acceleration.json',dict(as_of=stamp(),mode='single-sequence CUDA Graph, EOS or 512, eager on fallback',
        checks={f:sha(VALID/f) for f in ['cuda_graph.json','acceleration.json','batch_impact.json']},
        source={p.name:sha(p) for p in CODE.iterdir() if p.is_file() and p.suffix in {'.py','.sh','.js','.html','.css'}}))
if __name__=='__main__':main()
