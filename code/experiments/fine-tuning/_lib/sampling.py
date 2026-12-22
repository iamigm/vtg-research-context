"""Exact integer-clock pair selection for the seven TimeLens observations."""
from __future__ import annotations

from bisect import bisect_left
from math import floor

CONDITIONS = ("B","U","P","L1","L2","L3","L4")


class Ineligible(ValueError):
    def __init__(self, reason, **details):
        self.reason,self.details = reason,details
        super().__init__(reason)


def budget(D):
    M = floor(D)
    K = (M+1)//2
    return dict(M=M,K=K,N0=2*M,Nadd=2*K,Ntotal=2*(M+K))


def _base(t, scale, end, M):
    # Time units are ticks * time_base.numerator. All comparisons are integral.
    ticks4 = [4*x for x in t]
    ids,goals = [],[]
    for j in range(M):
        for quarter in (1,3):
            goal = 2*(end-M*scale)+(4*j+quarter)*scale
            i = bisect_left(ticks4,goal)
            options = [k for k in (i-1,i) if 0 <= k < len(t) and (not ids or k > ids[-1])]
            if not options:
                raise Ineligible("insufficient_distinct_base_frames")
            ids.append(min(options,key=lambda k:(abs(ticks4[k]-goal),k)))
            goals.append(goal/(4*scale))
    return list(zip(ids[::2],ids[1::2])),list(zip(goals[::2],goals[1::2]))


def _candidates(t,end,base):
    # Cut each open gap at quarter boundaries, discarding a final unpaired frame.
    groups = [[] for _ in range(4)]
    left = 0
    for right,after in base+[(len(t),len(t))]:
        first = None
        for i in range(left,right):
            q = 4*t[i]//end
            if first is None or 4*t[first]//end != q:
                first = i
            else:
                groups[q].append((first,i))
                first = None
        left = after+1
    return groups


def _add(t,end,scale,K,groups,region):
    rem = groups[region][:] if region is not None else sum(groups,[])
    for i in range(K):
        # Centers equal (2*i+1)*D/(2*K) globally, or q*D/4+(2*i+1)*D/(8*K).
        goal = end*(4*(2*i+1) if region is None else 2*region*K+2*i+1)
        best = min(rem,key=lambda p:(abs(4*K*(t[p[0]]+t[p[1]])-goal),p))
        rem.remove(best)
        yield best,[goal/(8*K*scale)]


def _cent(t,p):
    return t[p[0]]+t[p[1]]


def _pack(rows,t,scale,base,placebo=False):
    values = dict(frame_ids=[],rgb_ids=[],source_pts=[],centers=[],pair_ids=[],added=[],duplicate=[],targets=[])
    for pair,goals,added in sorted(rows):
        duplicate = bool(placebo and added)
        rgb = min(base,key=lambda b:(abs(_cent(t,b)-_cent(t,pair)),b)) if duplicate else pair
        values["frame_ids"].extend(pair)
        values["rgb_ids"].extend(rgb)
        values["source_pts"].extend(t[i]/scale for i in pair)
        values["centers"].append(_cent(t,pair)/(2*scale))
        values["pair_ids"].append(f"{pair[0]}-{pair[1]}")
        values["added"].append(added)
        values["duplicate"].append(duplicate)
        values["targets"].append(list(goals))
    return values


def make_plan(t, scale, end):
    """Use source clock ticks only. Neither queries nor intervals are arguments."""
    if not t or t[0]!=0 or scale<=0 or end<=t[-1] or any(x>=y for x,y in zip(t,t[1:])):
        raise Ineligible("invalid_source_timing")
    M = end//scale
    K = (M+1)//2
    if not M or not K:
        raise Ineligible("incomplete_second")
    base,goals = _base(t,scale,end,M)
    groups = _candidates(t,end,base)
    counts = list(map(len,groups))
    if min(counts)<K:
        raise Ineligible("insufficient_quarter_pairs",available=counts,required=K)
    D = end/scale
    b = [(p,g,False) for p,g in zip(base,goals)]
    conditions = {"B":_pack(b,t,scale,base)}
    for region in (None,0,1,2,3):
        rows = b+[(p,g,True) for p,g in _add(t,end,scale,K,groups,region)]
        name = "U" if region is None else f"L{region+1}"
        conditions[name] = _pack(rows,t,scale,base)
        if region is None:
            conditions["P"] = _pack(rows,t,scale,base,True)
    return dict(D=D,N=len(t),pts=[x/scale for x in t],pts_units=t,units_per_second=scale,end_units=end,
                **budget(D),offset=(end-M*scale)/(2*scale),quarter_candidates=counts,
                initial_fps=2*M/D,added_ratio=K/M,final_fps=2*(M+K)/D,conditions=conditions)


def _check(ok,detail):
    if not ok:
        raise ValueError("Invalid temporal plan: "+detail)


def validate(plan):
    """Check measured PTS, exact pairing, uniqueness, local coverage, and P vs U."""
    D,M,K = (plan[k] for k in ("D","M","K"))
    t,scale,end = (plan[k] for k in ("pts_units","units_per_second","end_units"))
    _check(D==end/scale and plan["pts"]==[x/scale for x in t] and len(t)==plan["N"],"clock")
    _check(M>0 and K>0 and all(plan[k]==v for k,v in budget(D).items()),"budget")
    base,goals = _base(t,scale,end,M)
    groups = _candidates(t,end,base)
    _check(min(map(len,groups))>=K and list(map(len,groups))==plan["quarter_candidates"],"capacity")
    conditions = plan["conditions"]
    _check(set(conditions)==set(CONDITIONS),"conditions")
    for name,c in conditions.items():
        n = M if name=="B" else M+K
        ids,images = c["frame_ids"],c["rgb_ids"]
        _check(len(ids)==len(images)==2*n and ids==sorted(set(ids)),name+" ordered unique IDs")
        pairs = list(zip(ids[::2],ids[1::2]))
        rgb = list(zip(images[::2],images[1::2]))
        _check(all(len(c[k])==n for k in ("centers","targets","pair_ids","added","duplicate")),name+" lengths")
        _check([list(p) for p in pairs if p in base]==[list(p) for p in base],name+" preserved B")
        _check(c["source_pts"]==[t[i]/scale for i in ids],name+" PTS")
        _check(c["centers"]==[_cent(t,p)/(2*scale) for p in pairs],name+" centers")
        _check(c["pair_ids"]==[f"{a}-{b}" for a,b in pairs],name+" pair IDs")
        region = int(name[1])-1 if name.startswith("L") else None
        expected = dict(zip(base,map(list,goals)))
        if name!="B":
            expected.update(_add(t,end,scale,K,groups,region))
        _check(pairs==sorted(expected) and c["targets"]==[expected[p] for p in pairs],name+" targets")
        for i,p in enumerate(pairs):
            new = p not in base
            copied = name=="P" and new
            _check(new==c["added"][i] and copied==c["duplicate"][i],name+" flags")
            if new:
                _check(p[1]==p[0]+1 and 4*t[p[0]]//end==4*t[p[1]]//end,name+" adjacency")
                if region is not None:
                    _check(all(region*end<=4*t[j]<(region+1)*end for j in p),name+" quarter")
            image = min(base,key=lambda b:(abs(_cent(t,b)-_cent(t,p)),b)) if copied else p
            _check(rgb[i]==image,name+" image content")
    for key in ("frame_ids","source_pts","centers","pair_ids","added","targets"):
        _check(conditions["P"][key]==conditions["U"][key],"P vs U "+key)
    return True


def unit_tests():
    for D,n0,na in ((10,20,10),(29.6,58,30),(30,60,30),(60,120,60)):
        b = budget(D)
        _check((b["N0"],b["Nadd"],b["Ntotal"])==(n0,na,n0+na),"example budget")
    # At 30 Hz, 0.25 s is equidistant from source IDs 7 and 8.
    p = make_plan(list(range(300)),30,300)
    _check(p["conditions"]["B"]["frame_ids"][:2]==[7,22],"earlier-frame tie")
    validate(p)
    validate(make_plan(list(range(888)),30,888))
    for n,fps in ((5,30),(60,6)):
        try:
            make_plan(list(range(n)),fps,n)
        except Ineligible:
            continue
        raise ValueError("Expected technical exclusion")
    p["conditions"]["P"]["rgb_ids"][0] += 1
    try:
        validate(p)
    except ValueError:
        return True
    raise ValueError("Expected changed pair rejection")


def placebo(plan,condition):
    """Use a local (or uniform) condition's timestamps and the nearest initial pair's RGB."""
    name = condition.removeprefix("P_")
    if name not in ("U","L1","L2","L3","L4"):
        raise ValueError("Expected U or a local observation")
    t = plan["pts_units"]
    c = plan["conditions"][name]
    b = plan["conditions"]["B"]["frame_ids"]
    base = list(zip(b[::2],b[1::2]))
    rgb = []
    ids = c["frame_ids"]
    for i,p in enumerate(zip(ids[::2],ids[1::2])):
        nearest = min(base,key=lambda x:(abs(_cent(t,x)-_cent(t,p)),x)) if c["added"][i] else p
        rgb.extend(nearest)
    return dict(c, rgb_ids=rgb, duplicate=list(c["added"]))
