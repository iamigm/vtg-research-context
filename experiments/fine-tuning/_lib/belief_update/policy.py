"""One causal dialogue per leaf. The reward model never appends to that dialogue."""
import math, re, hashlib
from collections import defaultdict
from dataclasses import dataclass, field
from .core import ARM,digest

PROMPTS={
'G':"""Reconsider the original event using the video and evidence so far. Identify one unresolved visual distinction that matters to its timing. Give exactly four short lines, no times or interval numbers. Use the same subject and event throughout.
C: tentative visible fact required by both interpretations, without resolving the issue
U: one question still open
H1: one observable interpretation
H2: a different observable interpretation of the same issue
Use a short phrase on each line. Do not explain your reasoning.""",
'question':"""Ask one short yes/no question a single new image could answer to distinguish these two interpretations and help locate the original event. Return just the visual question.""",
'timestamp':"""Choose one time anywhere in this {duration} second video where a new image could best answer your question. Output only one timestamp in seconds.""",
'answer':"""Use only what is visible in this single image to answer your latest visual question. Ignore gray padding. If the image is missing or ambiguous, say Unclear. Output Yes, No or Unclear followed by one short visible detail.""",
'B':"""Assess your current interpretation against the new visual evidence. In one short sentence, say what is supported, contradicted or unresolved and whether to Keep, Revise or Defer your current judgment. Begin with Keep, Revise or Defer.""",
'y':"""Use the original video and evidence so far to locate the full original event: '{query}'. Inspection times are not event boundaries. Give your current best interval in decimal seconds with one digit after the decimal point. Output only: The event happens in <start time> - <end time> seconds."""
}
LIMITS=dict(G=96,question=36,timestamp=12,answer=48,B=48,y=64)

def prompt(field,s):
    return PROMPTS[field].format(duration=s['D'],query=s['query'])

def parse_g(text):
    text=re.sub(r'[*_\x60]+','',text)
    tags=list(re.finditer(r'(?i)(?<!\w)(C|U|H1|H2)\s*[:：]\s*',text))
    out=dict.fromkeys(('C','U','H1','H2'),'')
    if [m[1].upper() for m in tags]==list(out):
        for m,n in zip(tags,tags[1:]+[None]):
            out[m[1].upper()]=text[m.end():n.start() if n else None].strip(' \n\t;-')
    return out

def clean(text):
    return ' '.join(re.findall(r'\w+',text.casefold()))

def fingerprint(g):
    return (clean(g['C']),clean(g['U']),*sorted((clean(g['H1']),clean(g['H2']))))

def seed(key,base,turn,name,index):
    return int.from_bytes(hashlib.sha256(f'{key}|{base}|{turn}|{name}|{index}'.encode()).digest()[:7],'big')

@dataclass
class Path:
    i:int
    t:object
    rounds:list=field(default_factory=list)
    row:dict=field(default_factory=dict)
    def fork(self):
        return Path(self.i,self.t.fork(),self.rounds.copy(),dict(self.row,nodes=self.row['nodes'].copy()))

def center(nodes):
    """Center only siblings. Exact duplicates and equal rewards contribute no gradient."""
    families=defaultdict(list)
    for n in nodes:
        families[n['field'],n['parent']].append(n)
    assert len(families)==3 and all(len(pair)==2 for pair in families.values())
    for pair in families.values():
        a,b=pair
        vals=[item['reward'] for item in pair]
        mask=any(v is None or not math.isfinite(v) for v in vals)
        duplicate=a['identity']==b['identity']
        for j,n in enumerate(pair):
            if mask:
                n['advantage']=None
                n['comparison']='insufficient'
            elif duplicate or vals[0]==vals[1]:
                n['advantage']=0.
                n['comparison']='duplicate' if duplicate else 'tie'
            else:
                n['advantage']=(vals[j]-vals[1-j])/2
                n['comparison']='active'
    return nodes

def register(group,p,kind,parent,identifier,acts,identity,reward=None):
    node=dict(id=identifier,field=kind,parent=parent,identity=digest(identity),
              tokens=sum(len(a['ids']) for a in acts),reward=None,reason=None)
    if reward is not None:node.update(reward)
    for a in acts:
        assert 'logp' in a and len(a['logp'])==len(a['ids'])
        a['node_id']=identifier
    p.row['nodes'][kind]=identifier
    group['nodes'].append(node)
    return node

def expand(paths,branches,kind):
    result=[]
    for p in paths:
        if kind in branches.get(p.i,''):
            result.extend([p.fork(),p.fork()])
        else:result.append(p)
    return result

def collect(model,requests,plans,probe=False):
    """Dialogue generation has no annotation argument. Counterfactual calls are read-only."""
    from . import scoring
    from image_reasoning.policy import timestamp,parse_prediction
    import torch
    assert not torch.is_grad_enabled()
    train=bool(plans)
    ts=model.prepare(requests,probe=probe,train=train)
    groups=[];paths=[]
    for i,t in enumerate(ts):
        s=t.sample
        plan=plans[i] if train else {}
        groups.append(dict(sample_key=s['sample_key'],video_id=s['video_id'],query=s['query'],
            source_fps=s['source_fps'],duration=s['D'],initial=t.initial,initial_input=t.meta,
            initial_cached=True,initial_input_ids=t.chunks[0]['input_ids'][0].tolist(),arm=ARM,
            nodes=[],branch_turn=plan.get('turn'),branch_type=plan.get('kind'),seed=plan.get('seed',42),
            rollouts=[],loss=0.,tokens=0))
        paths.append(Path(i,t))
    del ts
    for turn in (1,2,3):
        branches={i:plan['kind'] for i,plan in enumerate(plans) if plan['turn']==turn}
        prefixes={}; gs=defaultdict(list); hs={}; aa=defaultdict(list)
        for p in paths:
            p.row=dict(turn=turn,nodes={})
            if p.i in branches:
                assert p.i not in prefixes
                t=prefixes[p.i]=p.t.fork()
                t.kv.clear()
                groups[p.i]['candidates']=scoring.candidates(model,t,prompt('y',t.sample),
                    seed=plans[p.i]['seed'],probe=probe)
        def gen(name,images=None):
            counts=defaultdict(int)
            seeds=[]
            part='a' if name in ('question','timestamp') else name
            for p in paths:
                n=counts[p.i];counts[p.i]+=1
                should=part in branches.get(p.i,'')
                seeds.append(seed(p.t.sample['sample_key'],plans[p.i]['seed'],turn,name,n) if should else None)
            acts=model.generate([p.t for p in paths],name,turn,
                [prompt(name,p.t.sample) for p in paths],LIMITS[name],seeds=seeds,images=images)
            for p,a,z in zip(paths,acts,seeds,strict=True):
                assert ('logp' in a)==(z is not None)
                groups[p.i]['tokens']+=len(a['ids'])
            return acts
        paths=expand(paths,branches,'G')
        for p,a in zip(paths,gen('G'),strict=True):
            g=parse_g(a['text'])
            i=p.i
            p.row.update(G_raw=a['text'],G=g,G_truncated=a['truncated'])
            if i in branches:
                j=len(gs[i])
                gs[i].append(g)
                p.row['g_index']=j
                if branches[i]=='Ga':
                    register(groups[i],p,'G','history','G'+str(j),[a],fingerprint(g))
        for i,t in prefixes.items():
            group=groups[i]
            hs[i]=scoring.hypotheses(model,t,group['candidates'],gs[i],probe=probe)
            if branches[i]=='Ga':
                for n,h in zip(group['nodes'],hs[i],strict=True):n.update(h)
            else:group['common_G_diagnostic']=hs[i][0]
        paths=expand(paths,branches,'a')
        questions=gen('question')
        stamps=gen('timestamp')
        for p,q,s in zip(paths,questions,stamps,strict=True):
            i=p.i
            seconds=timestamp(s['text'])
            p.row.update(task=q['text'],timestamp_raw=s['text'],requested=seconds,
                         question_truncated=q['truncated'],timestamp_truncated=s['truncated'])
            if i in branches:
                j=len(aa[i])
                aa[i].append(dict(g_index=p.row['g_index'],question=q['text'],seconds=seconds))
                parent=p.row['nodes'].get('G','common_G')
                register(groups[i],p,'a',parent,'a'+str(j),[q,s],(clean(q['text']),seconds))
        for i,t in prefixes.items():
            group=groups[i]
            scores=scoring.actions(model,t,group['candidates'],gs[i],hs[i],aa[i],probe=probe)
            for node,item in zip([n for n in group['nodes'] if n['field']=='a'],scores,strict=True):
                node.update(item)
        metas,chunks=model.observe([p.t for p in paths],[p.row['requested'] for p in paths])
        for p,m,a in zip(paths,metas,gen('answer',chunks),strict=True):
            p.row.update(observation=m,answer=a['text'],answer_truncated=a['truncated'])
        paths=expand(paths,branches,'B')
        seen=defaultdict(int)
        for p,a in zip(paths,gen('B'),strict=True):
            p.row.update(assessment=a['text'],assessment_truncated=a['truncated'])
            i=p.i
            if branches.get(i)=='aB':
                j=seen[i];seen[i]+=1
                register(groups[i],p,'B',p.row['nodes']['a'],'B'+str(j),[a],clean(a['text']))
        for p,a in zip(paths,gen('y'),strict=True):
            p.row['prediction']=parse_prediction(a)
            p.rounds.append(p.row)
    model.clear_kv()
    traces=[[] for _ in groups]
    for p in paths:
        t=p.t
        assert len(t.messages)==18 and len(t.chunks)==4 and len(t.actions)==(3 if train else 0)
        assert [a['field'] for a in t.messages]==list(LIMITS)*3
        assert all(a['turn']==groups[p.i]['branch_turn'] for a in t.actions)
        assert len(p.rounds)==3
        group=groups[p.i]
        if train:
            assert group['candidates']['history_sha256']==digest(t.ids[:t.turn_starts[group['branch_turn']-1]])
        if probe:audit_context(t)
        group['rollouts'].append(dict(rounds=p.rounds,final=p.rounds[-1]['prediction'],
            messages=t.messages,context_sha256=digest(t.ids),image_spans=t.image_spans,
            action_ranges=[[a['start'],a['start']+len(a['ids'])] for a in t.actions]))
        traces[p.i].append(t)
    return groups,traces

def audit_context(t):
    from free_single_grid.policy import END,USER,ANSWER,encode
    tok=t.tok
    end=tok.convert_tokens_to_ids(END)
    ids=t.chunks[0]['input_ids'][0].tolist()+t.initial['ids']
    if ids[-1]!=end:ids.append(end)
    for j,a in enumerate(t.messages):
        assert a['turn']==1+j//6 and a['field']==list(LIMITS)[j%6]
        expected=prompt(a['field'],t.sample)
        assert a['prompt']==expected
        ids+=encode(tok,USER)
        if a['field']=='answer':
            ch=t.chunks[a['turn']]
            assert len(ids)==t.image_spans[a['turn']-1][0]
            ids+=t.image_ids(ch)
        ids+=encode(tok,expected+ANSWER)
        assert a['start']==len(ids) and 0<len(a['ids'])<=LIMITS[a['field']]
        ids+=a['ids']
        if ids[-1]!=end:ids.append(end)
    assert ids==t.ids and len(t.turn_starts)==3

def label(group,ts,gt):
    """Attach GT after all trajectories finish. Only B uses GT for policy feedback."""
    from image_reasoning.engine import score
    group['gt']=gt
    score(group['initial'],gt)
    lookup={n['id']:n for n in group['nodes']}
    for r in group['rollouts']:
        prev=group['initial']
        for h in r['rounds']:
            score(h['prediction'],gt)
            if h['turn']==group['branch_turn']:
                r['pre_branch_iou']=prev['iou']
            prev=h['prediction']
        if group['branch_type']=='aB':
            h=r['rounds'][group['branch_turn']-1]
            n=lookup[h['nodes']['B']]
            n['reward']=r['final']['iou']-r['pre_branch_iou']
    if lookup:
        center(group['nodes'])
        # A repeated identical sibling pair under duplicated parents is a single comparison.
        known=set()
        for n in group['nodes']:
            if n['field']=='G':continue
            parent=lookup.get(n['parent'])
            if parent is None:continue
            pair=[k for k in group['nodes'] if k['parent']==n['parent']]
            if n is not pair[0]:continue
            identity=(parent['identity'],tuple(sorted(v['identity'] for v in pair)))
            if identity in known:
                for v in pair:v.update(advantage=None,comparison='duplicate_pair')
            known.add(identity)
        for t in ts:
            for a in t.actions:a['advantage']=lookup[a['node_id']]['advantage']
        group['empty_signal']=not any(n['advantage'] for n in lookup.values())
        group['active_nodes']=sum(bool(n['advantage']) for n in lookup.values())
        group['masked_nodes']=sum(n['advantage'] is None for n in lookup.values())
        group['tied_nodes']=sum(n['advantage']==0 for n in lookup.values())
        assert group['active_nodes']+group['masked_nodes']+group['tied_nodes']==6

