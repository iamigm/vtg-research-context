def parse(text,width,last,k):
    if not re.fullmatch(r'[0-9]{%d}(?:,[0-9]{%d})*'%(width,width),text):return None,'syntax'
    ticks=list(map(int,text.split(',')))
    if len(ticks)!=k:return None,'count'
    if max(ticks)>last:return None,'range'
    return ticks,None
