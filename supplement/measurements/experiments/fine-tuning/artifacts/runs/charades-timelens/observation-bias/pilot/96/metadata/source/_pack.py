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
