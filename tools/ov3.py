import duckdb,json,sys,os,re,glob,math,collections,urllib.request;sys.path.insert(0,'tools')
import fetch_shoken_official as f
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2'")
R=c.execute("""select names.primary n, basic_category, round(confidence,2), round((bbox.ymin+bbox.ymax)/2,5), round((bbox.xmin+bbox.xmax)/2,5), sources[1].dataset, a.region, a.locality, a.freeform, operating_status, brand.names.primary
from (select *, list_extract(addresses,1) a from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=places/type=place/*',hive_partitioning=1) where bbox.xmin between 122 and 154 and bbox.ymin between 24 and 46) where a.country='JP' and
regexp_matches(coalesce(names.primary,'')||' '||coalesce(brand.names.primary,''),'業務用?スーパー|(?i)gyomu ?super|gyoumu|コスモス|(?i)drug ?cosmos|cosmos ?(drug|pharma)|エブリイ|エスポット')""").fetchall()
print('件',len(R));k=lambda r:'業務' if re.search('業務用?スーパー|(?i:gyo)',(r[0] or '')+(r[10] or '')) else 'コスモス'
for g in('業務','コスモス'): print(g,collections.Counter(r[1] for r in R if k(r)==g).most_common(12),collections.Counter(r[5] for r in R if k(r)==g))
N=re.findall(r'[^:|(]+?[都道府県](?=[|)])',f.PREF)
def ad(r):
    x,l,t=[f.nf(v) for v in r[6:9]]
    if re.match(f.PREF,t): return t
    m=re.search(r'(\d+)$',x);x=N[int(m.group(1))-1] if m and 0<int(m.group(1))<48 else x
    return (x if re.match(f.PREF,x) else '')+('' if l and t.startswith(l) else l)+t
A=[ad(r) for r in R];os.environ.pop('NOGSI',0);G=f.locate(sorted({a for a in A if re.match(f.PREF,a)}))
json.dump([[*r[:6],a,G.get(a,[0,0,0]),r[9]] for r,a in zip(R,A)],open('tools/fill_out.json','w'),ensure_ascii=False)
