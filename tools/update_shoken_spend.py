#!/usr/bin/env python3
"""商圏日販マップ(/shoken/)の「2人以上の世帯」の支出を、家計調査の新しい月に合わせて作り直す。
- もと:e-Stat 家計調査 家計収支編 二人以上の世帯 第1-1表(都市階級・地方・都道府県庁所在市別)の月次
- 月ごとの数字(直近12か月)は shoken/data/spend_m.json に書く。画面の「直近12か月のデータ」の表で使う
- 使う数字:直近12か月の平均(季節の動きをならすため)。月の数字1つだけでは使わない
- 月ごとの数字は shoken/data/month.json(新しい月が先)
- 1人世帯(年1回)・地域の差(2024年)は変えない
- おかしい数字のときは何も書きかえずに失敗で終わる
使い方:python3 tools/update_shoken_spend.py [--check 2025] (--check=その年の1〜12月の平均が、公表された年平均と合うかを見るだけ)"""
import io,json,os,re,sys,time,urllib.parse,urllib.request,zipfile,html
F='shoken/data/spend.json';FM='shoken/data/month.json';FM='shoken/data/spend_m.json';H='https://www.e-stat.go.jp'
def get(u):
    for k in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (BizOrder shoken monthly update)'}),timeout=60).read()
        except Exception as e:
            if k==3:raise
            time.sleep(10*(k+1))
def sheet(b):
    z=zipfile.ZipFile(io.BytesIO(b));ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for m in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode('utf8'),re.S):
            ss.append(html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',re.sub(r'<rPh.*?</rPh>','',m,flags=re.S)))))
    n=sorted((x for x in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',x)),key=lambda x:int(re.findall(r'\d+',x)[0]))[0]
    R=[]
    for r in re.findall(r'<row [^>]*>(.*?)</row>',z.read(n).decode('utf8'),re.S):
        o={}
        for c,at,v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)',r,re.S):
            q=re.search(r'<v>([^<]*)</v>',v or '')
            if q:
                k=0
                for h in c:k=k*26+ord(h)-64
                o[k-1]=ss[int(q[1])] if 't="s"' in at else q[1]
        R.append(o)
    return R
def table(b,S):
    """1か月分 → (年,月), {地域:[金額…]}"""
    R=sheet(b);top=' '.join(str(v) for r in R[:8] for v in r.values())
    ym=re.search(r'(20\d\d)年(\d{1,2})月',top)
    if not ym or '二人以上の世帯' not in top or not re.search('第[1１][－-][1１]表',top):raise SystemExit('表の種類が違います:'+top[:120])
    h=next(r for r in R if '用途分類' in r.values());cn=next(k for k,v in h.items() if v=='用途分類')
    col={re.sub(r'^\d{5}\s*','',str(v)).strip():k for k,v in h.items() if k>cn}
    rows=[r for r in R[R.index(h)+1:]];i=next(j for j,r in enumerate(rows) if str(r.get(cn,'')).strip()=='消費支出');first={}
    for r in rows[i:]:first.setdefault(str(r.get(cn,'')).strip(),r)
    lost=[n for n in S['names'] if n not in first]+[t[1] for t in S['two'] if t[1] not in col]
    if lost:raise SystemExit('見つからない項目・地域:'+','.join(lost))
    num=lambda x:0.0 if str(x).strip() in('','-','…','...') else float(x)
    return (int(ym[1]),int(ym[2])),{t[1]:[num(first[n].get(col[t[1]],'')) for n in S['names']] for t in S['two']}
S=json.load(open(F,encoding='utf8'));chk=int(sys.argv[2]) if '--check' in sys.argv else 0
q=urllib.parse.quote('都市階級・地方・都道府県庁所在市別 用途分類 1-1')
page=get(f'{H}/stat-search/files?page=1&toukei=00200561&tstat=000000330001&cycle=1&layout=dataset&query={q}').decode('utf8')
ids=list(dict.fromkeys(re.findall(r'file-download\?statInfId=(\d{12})&(?:amp;)?fileKind=0',page)))
print('表',len(ids))
if len(ids)<12:raise SystemExit('一覧を読めませんでした')
M={}
for x in ids[:36 if chk else 14]:
    ym,t=table(get(f'{H}/stat-search/file-download?statInfId={x}&fileKind=0'),S);M.setdefault(ym,t);time.sleep(1)
    if chk and all((chk,m) in M for m in range(1,13)):break
    if not chk and os.path.exists(FM) and ym<=(tuple(S['last']) if 'last' in S else (0,0)) and len(M)==1:print('新しい月はありません',ym);sys.exit(0)
    if not chk and len(M)==12:break
use=[(chk,m) for m in range(1,13)] if chk else sorted(M)[-12:]
a,b=use[0],use[-1]
if any(u not in M for u in use) or (b[0]*12+b[1])-(a[0]*12+a[1])!=11:raise SystemExit(f'12か月そろっていません {use}')
avg={t[1]:[sum(M[u][t[1]][i] for u in use)/12 for i in range(len(S['names']))] for t in S['two']}
worst=[]
for t in S['two']:
    for i,n in enumerate(S['names'][:2]):worst.append((abs(avg[t[1]][i]/t[2][i]-1),t[1],n,round(avg[t[1]][i]),t[2][i]))
worst.sort(reverse=True);print('今の数字との差が大きい所',[(f'{w[0]*100:.1f}%',)+w[1:] for w in worst[:5]])
if chk:sys.exit(0 if worst[0][0]<.01 else 1)
if worst[0][0]>.25 or min(min(v[:2]) for v in avg.values())<=0 or abs(avg['全国'][1]/S['two'][0][2][1]-1)>.08:raise SystemExit('変わりすぎなので止めました')
G=S['groups'];ix={n:i for i,n in enumerate(S['names'])}
for k,v in avg.items():
    if abs(sum(v[ix[g[0]]] for g in G)/v[ix['食料']]-1)>.01:raise SystemExit('食料の内訳が合いません '+k)
for t in S['two']:t[2]=[round(x) for x in avg[t[1]]]
S['term']=f'{a[0]}年{a[1]}月〜{b[0]}年{b[1]}月の平均';S['last']=list(b)
# 新しい月から順に。two は spend.json の two と同じ並び
json.dump({'months':[list(u) for u in use[::-1]],'two':[[[round(x) for x in M[u][t[1]]] for u in use[::-1]] for t in S['two']]},open(FM,'w',encoding='utf8'),separators=(',',':'))
json.dump(S,open(F,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));json.dump({'m':[list(u) for u in use[::-1]],'v':{t[1]:[[round(x) for x in M[u][t[1]]] for u in use[::-1]] for t in S['two']}},open(FM,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print('更新',S['term'],'全国',S['two'][0][2][:2],'横浜市',next(t[2][:2] for t in S['two'] if t[1]=='横浜市'))
