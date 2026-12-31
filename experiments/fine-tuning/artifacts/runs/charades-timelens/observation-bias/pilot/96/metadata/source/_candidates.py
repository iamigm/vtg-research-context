def _candidates(plan):
    """All adjacent pairs whose insertion leaves each original pair intact."""
    ids=plan["conditions"]["B"]["frame_ids"]
    for left,right in zip([-1]+ids[1::2],ids[::2]+[plan["N"]]):
        for i in range(left+1,right-1):
            yield (i,i+1)
