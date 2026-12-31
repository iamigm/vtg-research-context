def mapped(p,ticks):
    from voi import video
    # Extend only the count check. Same integer distances, ties, exclusion and ordering.
    choices=set(video._candidates(p))
    rate=p['units_per_second']; t=p['pts_units']
    pairs=[]
    for tick in ticks:
        assert 0<=tick<=10*p['end_units']//rate
        i,j=min(choices,key=lambda ij:(abs(5*(t[ij[0]]+t[ij[1]])-tick*rate),ij))
        choices.difference_update([(i-1,i),(i,j),(j,j+1)])
        pairs.append([i,j])
    if len(ticks)==p['K']:assert video.select(p,ticks)['requested_pairs']==pairs
    return mapping(p,ticks,pairs)
