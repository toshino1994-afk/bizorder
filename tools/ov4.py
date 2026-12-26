import json,sys,os,re,urllib.parse,concurrent.futures as cf;sys.path.insert(0,'tools');os.environ['NOGSI']='1'
import fetch_shoken_official as f
s=open('tools/fetch_shoken_official.py').read()
W=json.load(open('tools/new.json'));A=sorted({a for v in W.values() for a in v})
exec(compile(s.replace("    for a in miss:\n","    for a in []:\n"),'x','exec'),f.__dict__) if 'NOGSI' not in s else None
G=f.locate(A);M=[a for a in A if G[a][2]<2]
def one(a):
    try:r=json.loads(f.get('https://msearch.gsi.go.jp/address-search/AddressSearch?q='+urllib.parse.quote(re.match(r'^(.*?\d+(?:[-番地丁目号の]+\d+)*|.*)',f.nf(a)).group(1)),.3))
    except BaseException:return a,None
    p=re.match(f.PREF,f.nf(a)).group(0);c=re.match('^'+f.PREF+r'(.+?[市区町村])',f.nf(a))
    for x in r:
        t=f.nf(x['properties']['title'])
        if c and t.startswith(p) and c.group(1).split('郡')[-1] in t:
            lo,la=x['geometry']['coordinates'];return a,[round(la,5),round(lo,5),2 if re.search(r'番|\d$',t) and not t.endswith('丁目') else 1]
    return a,None
with cf.ThreadPoolExecutor(4) as x:
    for a,g in x.map(one,M):
        if g and g[2]>=G[a][2]:G[a]=g
print('結果',{q:sum(g[2]==q for g in G.values()) for q in(2,1,0)})
json.dump(G,open('tools/new_out.json','w'),ensure_ascii=False)
