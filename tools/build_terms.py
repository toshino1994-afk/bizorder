# ニュース用語図解 kotoba/terms.json を kw_v2_data・kw_fig・kw_num・kw_nofig から作り直す: python3 tools/build_terms.py . kotoba/terms.json
import json,sys,os,re
R=sys.argv[1];os.chdir(R);sys.path.insert(0,'tools')
from kw_v2_data import W
import kw_fig
FIG=kw_fig.load();KW=json.load(open('learn.json',encoding='utf8'))['kw']
NM={t['n']:i for i,t in enumerate(KW)}
NOFIG={int(l.split()[0]) for l in open('tools/kw_nofig.txt',encoding='utf8') if l.strip() and not l.startswith('#')}
NUM={}
for l in open('tools/kw_num.txt',encoding='utf8'):
    f=l.rstrip('\n').split('|',2)
    if len(f)==3 and f[0].strip().isdigit() and f[1].strip() not in('','-'):
        s,_,u=f[2].partition('@');NUM.setdefault(int(f[0]),[]).append([f[1].strip(),s.strip(),u.strip()])
def fig(j):
    if j in NOFIG or j not in FIG:return '','',0
    t,c,p,_,src=FIG[j]
    if t not in kw_fig.F:return '','',0
    try:o,H,numeric=kw_fig.F[t](p)
    except Exception:return '','',0
    svg=f'<svg viewBox="0 0 {kw_fig.W} {H:.0f}" width="100%" role="img" aria-label="{kw_fig.E(c)}" style="max-width:420px;display:block;margin:0 auto">'+''.join(o)+'</svg>'
    txt,_=kw_fig.note(numeric,src)
    return svg,c,(txt or 0)
def entry(w):
    j=w['j'];t=KW[j];fs,fc,fn=fig(j)
    e={'id':j,'name':t['n'].replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'),'cat':t['c'],'one':w['one'],'ex':w['ex'],'mis':w['mis'],'q':w['q'],'fc':fc,'rel':[NM[n] for n in w['nx'] if n in NM],'fs':fs,'fn':fn}
    if j in NUM:e['num']=NUM[j]
    return e
cur=json.load(open('kotoba/terms.json',encoding='utf8'))
WD={w['j']:w for w in W}
out=[entry(WD[x['id']]) for x in cur]
have={x['id'] for x in cur}
out+=[entry(w) for w in W if w['j'] not in have]
diff={}
for a,b in zip(cur,out):
    for k in set(a)|set(b):
        if a.get(k)!=b.get(k):diff.setdefault(k,[]).append(a['id'])
print('n',len(out),'diff',{k:(len(v),v[:8]) for k,v in diff.items()})
json.dump(out,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
