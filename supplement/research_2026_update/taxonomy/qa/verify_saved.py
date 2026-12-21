import collections, json, re, xml.etree.ElementTree as E, zipfile
from pathlib import Path

qa=Path(__file__).parent
root=qa.parents[2]
output=root/'outputs/catalogue/VTG_MR_HD_2026.xlsx'
ns={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def colnum(c):
    n=0
    for a in c:n=n*26+ord(a)-64
    return n
def colname(n):
    s=''
    while n:n,r=divmod(n-1,26);s=chr(65+r)+s
    return s
def data(p):
    z=zipfile.ZipFile(p)
    shared=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        shared=[''.join(n.itertext()) for n in E.fromstring(z.read('xl/sharedStrings.xml'))]
    st=E.fromstring(z.read('xl/styles.xml'))
    fmts={x.get('numFmtId'):x.get('formatCode') for x in st.findall('x:numFmts/x:numFmt',ns)}
    xfs=st.find('x:cellXfs',ns)
    def canonical(node):
        return (node.tag.split('}')[-1],tuple(sorted(node.attrib.items())),tuple(canonical(x) for x in node))
    def style(i):
        n=xfs[int(i or 0)];a=dict(n.attrib)
        for attr,tag in [('fontId','fonts'),('fillId','fills'),('borderId','borders')]:
            a[attr]=canonical(st.find('x:'+tag,ns)[int(a.get(attr,'0'))])
        a['numFmtId']=fmts.get(a.get('numFmtId'),a.get('numFmtId'))
        return a,tuple(canonical(x) for x in n)
    sheets=[]
    for k in range(1,7):
        s=E.fromstring(z.read(f'xl/worksheets/sheet{k}.xml'))
        cells={}
        for c in s.findall('.//x:sheetData/x:row/x:c',ns):
            v=c.find('x:v',ns);val=v.text if v is not None else None
            if c.get('t')=='s' and val is not None:val=shared[int(val)]
            if c.get('t')=='inlineStr':val=''.join(c.find('x:is',ns).itertext())
            f=c.find('x:f',ns)
            cells[c.get('r')]=(val,f.text if f is not None else None,style(c.get('s')))
        widths={}
        for c in s.findall('x:cols/x:col',ns):
            for i in range(int(c.get('min')),int(c.get('max'))+1):widths[i]=float(c.get('width'))
        pane=s.find('x:sheetViews/x:sheetView/x:pane',ns)
        sheets.append({'cells':cells,'widths':widths,'pane':pane.attrib if pane is not None else None})
    return z,sheets

before,b=data(qa/'before.xlsx');after,a=data(output)
issues=[];style_diffs=[];original_cells=0
for index,(old,new) in enumerate(zip(b,a),1):
    changed=index in [2,3,4,5]
    for address,cell in old['cells'].items():
        c,r=re.match(r'([A-Z]+)([0-9]+)',address).groups();num=colnum(c)
        newaddress=f'{colname(num+2 if changed and num>=4 else num)}{r}'
        fresh=new['cells'].get(newaddress)
        if fresh is None or cell[:2]!=fresh[:2]:issues.append((index,address,newaddress,'value/formula',cell[:2],fresh[:2] if fresh else None))
        elif cell[2]!=fresh[2]:style_diffs.append((index,address,newaddress))
        original_cells+=1
    for c,w in old['widths'].items():
        cc=c+2 if changed and c>=4 else c
        if abs(new['widths'].get(cc,0)-w)>0.001:issues.append((index,c,cc,'width'))
    assert old['pane']==new['pane'],('pane',index)
    if not changed:assert old['cells'].keys()==new['cells'].keys(),('extra cells unrelated',index)
    if changed:
        assert new['cells']['D1'][0]=='Training Paradigm'
        assert new['cells']['E1'][0]=='Methodological Taxonomy'
notes=[]
for f in after.namelist():
    if re.match(r'xl/comments\d+.xml$',f):
        notes+=E.fromstring(after.read(f)).findall('x:commentList/x:comment',ns)
assert len(notes)==278,len(notes)
assert all(n.get('ref').startswith('D') for n in notes)
assert not issues,issues[:10]
# Report style differences explicitly rather than masking any import/export effect.
report={'original_cells_verified':original_cells,'value_formula_width_issues':issues,'style_differences':style_diffs,'new_classified_rows':278,'source_notes':len(notes),'freeze_panes_preserved':True}
(qa/'saved_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({**report,'style_differences':len(style_diffs)},ensure_ascii=False))
