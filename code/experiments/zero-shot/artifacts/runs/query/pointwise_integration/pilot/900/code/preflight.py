"""Exercise the postprocessor only on complete, real smoke rows. No new generations."""
from analysis import *
from tempfile import TemporaryDirectory
def sample():
    folder=VALID/'smoke_1'
    rr=[q for q in readqueries() if all((folder/m/(q['sample_key']+'.json')).is_file() for m in METHODS)]
    rec={m:[] for m in METHODS}
    for i,q in enumerate(rr):
        q['order']=i+1
        for m in METHODS:rec[m].append(one(q,read(folder/m/(q['sample_key']+'.json')),m))
    assert rr
    s,c,v=summarize(rr,rec)
    return rr,rec,s,c,v
if __name__=='__main__':
    import plots
    rr,rec,s,c,v=sample()
    with TemporaryDirectory(dir=VALID) as temp:
        p=Path(temp)
        result=plots.make(rr,rec,s,p)
        print(len(rr),list(result))
        if (CODE/'reporting.py').exists():
            import reporting
            reporting.test_render(rr,rec,s,c,v,p)
            print('Report smoke template validated')
        write(VALID/'postprocess_test.json',dict(time=stamp(),real_smoke_queries=len(rr),figure_checks=result))

