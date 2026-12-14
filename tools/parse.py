import zipfile,re,sys,json,html
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
import xml.etree.ElementTree as ET
def rprops(r):
    rp=r.find(W+'rPr'); d={}
    if rp is not None:
        sz=rp.find(W+'sz'); c=rp.find(W+'color'); b=rp.find(W+'b'); i=rp.find(W+'i')
        if sz is not None: d['sz']=int(sz.get(W+'val'))
        if c is not None: d['c']=c.get(W+'val')
        if b is not None and b.get(W+'val') not in ('0','false'): d['b']=1
        if i is not None and i.get(W+'val') not in ('0','false'): d['i']=1
    return d
def para(p):
    runs=[]
    for r in p.iter(W+'r'):
        t=''.join((x.text or '') if x.tag==W+'t' else ('\t' if x.tag==W+'tab' else ('\n' if x.tag==W+'br' else '')) for x in r)
        if t: runs.append((t,rprops(r)))
    ppr=p.find(W+'pPr'); jc=None; shd=None; ind=None
    if ppr is not None:
        j=ppr.find(W+'jc'); jc=j.get(W+'val') if j is not None else None
        s=ppr.find(W+'shd'); shd=s.get(W+'fill') if s is not None else None
        n=ppr.find(W+'ind'); ind=n.get(W+'left') if n is not None else None
    text=''.join(t for t,_ in runs)
    first=runs[0][1] if runs else {}
    return {'t':'p','text':text,'runs':runs,'jc':jc,'shd':shd,'sz':first.get('sz'),'c':first.get('c'),'b':first.get('b',0)}
def cell_shd(tc):
    pr=tc.find(W+'tcPr')
    if pr is not None:
        s=pr.find(W+'shd')
        if s is not None: return s.get(W+'fill')
def table(tbl):
    rows=[]
    for tr in tbl.findall(W+'tr'):
        row=[]
        for tc in tr.findall(W+'tc'):
            blocks=body(tc)
            pr=tc.find(W+'tcPr'); span=1
            if pr is not None and pr.find(W+'gridSpan') is not None: span=int(pr.find(W+'gridSpan').get(W+'val'))
            row.append({'blocks':blocks,'shd':cell_shd(tc),'span':span})
        rows.append(row)
    return {'t':'tbl','rows':rows}
def body(el):
    out=[]
    for ch in el:
        if ch.tag==W+'p': out.append(para(ch))
        elif ch.tag==W+'tbl': out.append(table(ch))
    return out
f=sys.argv[1]
root=ET.fromstring(zipfile.ZipFile(f).read('word/document.xml'))
bl=body(root.find(W+'body'))
json.dump(bl,open(sys.argv[2],'w'),ensure_ascii=False)
