def select(plan, ticks):
    """Map integer deciseconds in request order, then merge by source time.

    Both extra frames must be unused in this rollout. Ties go to the earlier
    pair. A repeated request still consumes a fresh pair. No quarter boundaries.
    """
    ticks=list(ticks)
    _check(len(ticks)==plan["K"]==(plan["N0"]+2)//4,"incorrect request count")
    last=10*plan["end_units"]//plan["units_per_second"]
    _check(all(isinstance(v,numbers.Integral) and not isinstance(v,bool) and 0<=v<=last for v in ticks),
           "requests must be integer deciseconds within the video")
    ticks=[int(v) for v in ticks]
    clock,rate=plan["pts_units"],plan["units_per_second"]
    initial=plan["conditions"]["B"]
    base=inputs._pairs(initial["frame_ids"])
    pool={p:5*(clock[p[0]]+clock[p[1]]) for p in _candidates(plan)}
    rows=[(p,target,False) for p,target in zip(base,initial["targets"])]
    requested=[]
    for v in ticks:
        _check(pool,"not enough unused consecutive frames")
        goal=v*rate
        p=min(pool,key=lambda item:(abs(pool[item]-goal),item))
        i,j=p
        for k in (i-1,i,j):
            pool.pop((k,k+1),None)
        rows.append((p,[v/10],True))
        requested.append([i,j])
    result=sampling._pack(rows,clock,rate,base)
    ids=result["frame_ids"]
    _check(len(ids)==plan["Ntotal"] and sorted(set(ids))==ids,"non-monotonic or reused frames")
    _check([pair for pair,add in zip(inputs._pairs(ids),result["added"]) if not add]==base,
           "initial observation changed")
    return dict(result,requested_pairs=requested,request_ticks=ticks)
