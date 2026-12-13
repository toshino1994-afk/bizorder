#!/usr/bin/env python3
"""BizOrder: 用語ページ(/kw/)・業界ページ(/ind/)・sitemap.xml を news.json / learn.json から自動生成する。
使い方(リポジトリ直下で): python3 tools/gen_pages.py [kw_new.json]
 - kw_new.json があれば learn.json のkwに追加(重複はスキップ・合計300語まで)
 - index.html の「ニュース用語 100語」を語数に追従させる
 - 何度実行しても同じ結果(冪等)"""
import json,sys,os,html,datetime,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
E=html.escape
BASE='https://bizorder.jp'
LIMIT=300
L=json.load(open('learn.json',encoding='utf8'))
if len(sys.argv)>1:
    have={t['k'] for t in L['kw']}|{t['n'] for t in L['kw']}
    for t in json.load(open(sys.argv[1],encoding='utf8')):
        if len(L['kw'])>=LIMIT:break
        if t['k'] in have or t['n'] in have:continue
        L['kw'].append({k:t[k] for k in('c','n','m','i','k')});have|={t['k'],t['n']}
    json.dump(L,open('learn.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
KW=L['kw'];N=json.load(open('news.json',encoding='utf8'));A=N['items']
IND=[('car','自動車'),('ret','小売'),('food','食品'),('dine','外食'),('logi','運輸・物流'),('fin','銀行・証券'),('ins','保険'),('est','不動産'),('cons','建設'),('semi','電機・半導体'),('it','IT・通信'),('ent','ゲーム・エンタメ'),('med','医薬・ヘルスケア'),('mat','化学・素材'),('ene','エネルギー'),('trade','商社'),('trv','旅行・ホテル'),('ad','広告・メディア'),('hr','人材・教育')]
LAST=max(a[5] for a in A)
CSS=open('fw/0.html',encoding='utf8').read().split('<style>')[1].split('</style>')[0]
CSS+='.aff:empty{display:none}.aff{border:1px dashed #9aa3b5;border-radius:14px;padding:14px 18px;margin:18px 0;background:#f8f9fc}.pr{display:inline-block;background:#6b7280;color:#fff;font-size:11px;border-radius:4px;padding:0 6px;margin-right:6px}.art{display:block;text-decoration:none;color:inherit;border:1px solid #e5e7eb;border-radius:12px;padding:12px 16px;margin:10px 0}.art b{display:block;color:#24365e}.art small{color:#6b7280}.art span{display:block;font-size:14px;margin-top:4px}.ul{display:flex;flex-wrap:wrap}'
def head(title,desc,path,typ='article'):
    return f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="{typ}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/icons/icon-512.png"><meta property="og:site_name" content="BizOrder"><meta name="twitter:card" content="summary"><link rel="icon" type="image/png" href="/icons/favicon-48.png?v=20261213"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png?v=20261213">
<meta name="description" content="{E(desc)}"><link rel="canonical" href="{BASE}{path}"><style>{CSS}</style></head><body><div class="wrap">
'''
FOOT='<p class="small">BizOrder(ビズオーダー)は、新聞・ニュースを業界ごとに読み、考えるための無料アプリです。運営:やまさん</p></div></body></html>'
def rel_articles(k,n=3):
    r=[a for a in A if k in a[3]+a[7]]
    r.sort(key=lambda a:a[5],reverse=True);return r[:n]
def art(a):
    return f'<a class="art" href="{E(a[6])}" target="_blank" rel="noopener"><b>{E(a[3])}</b><small>{E(a[4])} ・ {E(a[5])}</small>'+(f'<span>{E(a[7][:110])}…</span>' if a[7] else '')+'</a>'
# ---- 用語ページ
os.makedirs('kw',exist_ok=True)
cats=list(dict.fromkeys(t['c'] for t in KW))
urls=[]
for j,t in enumerate(KW):
    p=f'/kw/{j}.html'
    title=f'{t["n"]}とは?意味とビジネスへの影響 | BizOrder'
    desc=f'{t["n"]}とは、{t["m"]}。ビジネスへの影響と、最近の関連ニュースをわかりやすく解説します。'
    same=[(i,x) for i,x in enumerate(KW) if x['c']==t['c'] and i!=j][:8]
    ra=rel_articles(t['k'])
    h=head(title,desc,p)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">ニュース用語一覧</a>\n<p><span class="cat">{E(t["c"])}</span></p><h1>{E(t["n"])}とは</h1><p class="lead">{E(t["m"])}</p>\n'
    h+=f'<h2>意味</h2><div class="box"><p>{E(t["n"])}とは、{E(t["m"])}。</p></div>\n<h2>ビジネスへの影響</h2><div class="box"><p>{E(t["i"])}。</p></div>\n'
    if ra: h+='<h2>最近の関連ニュース</h2>'+''.join(art(a) for a in ra)+'\n'
    h+=f'<!-- アフィリエイト枠(キャサリン担当・点検とタカさんOK後に中身を入れる)。分野={E(t["c"])}。中身が空なら表示されない -->\n<div class="aff" data-cat="{E(t["c"])}"></div>\n'
    if same: h+='<h2>同じ分野の用語</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(x["n"])}</a>' for i,x in same)+'</div>\n'
    h+=f'<div class="nav"><span>{("<a href=\"%d.html\">‹ %s</a>"%(j-1,E(KW[j-1]["n"]))) if j else ""}</span>{("<a href=\"%d.html\">%s ›</a>"%(j+1,E(KW[j+1]["n"]))) if j<len(KW)-1 else ""}</div>\n'+FOOT
    open(f'kw/{j}.html','w',encoding='utf8').write(h);urls.append((p,LAST))
h=head(f'ニュース用語{len(KW)}語の解説一覧 | BizOrder',f'新聞・ニュースでよく出る経済・ビジネス用語{len(KW)}語を、意味とビジネスへの影響でわかりやすく解説。','/kw/','website')
h+=f'<a class="top" href="../">← BizOrder トップへ</a>\n<h1>ニュース用語{len(KW)}語の解説</h1><p class="lead">意味とビジネスへの影響を、短く。</p>\n'
for c in cats:
    h+=f'<h2>{E(c)}</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(t["n"])}</a>' for i,t in enumerate(KW) if t['c']==c)+'</div>\n'
open('kw/index.html','w',encoding='utf8').write(h+FOOT);urls.append(('/kw/',LAST))
# ---- 業界ページ
os.makedirs('ind',exist_ok=True)
d0=(datetime.date.fromisoformat(LAST)-datetime.timedelta(days=7)).isoformat()
for k,n in IND:
    b=L['ind'].get(k,{});p=f'/ind/{k}.html'
    arts=sorted([a for a in A if a[0]==k and a[5]>d0],key=lambda a:a[5],reverse=True)
    if len(arts)<5: arts=sorted([a for a in A if a[0]==k],key=lambda a:a[5],reverse=True)[:10]
    h=head(f'{n}業界の最新ニュースと今週の動き | BizOrder',f'{n}業界の今週のニュース一覧と、業界の仕組み・大事な指標・最近の論点・用語をまとめました。',p)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">業界一覧</a>\n<p><span class="cat">{E(n)}</span></p><h1>{E(n)}業界の今週のニュース</h1><p class="lead">{E(LAST)}更新・{len(arts)}本</p>\n'
    if b.get('st'): h+=f'<h2>業界のしくみ</h2><div class="box"><p>{E(b["st"])}</p></div>\n'
    if b.get('kpi'): h+='<h2>大事な指標</h2><ul class="box">'+''.join(f'<li>{E(x)}</li>' for x in b['kpi'])+'</ul>\n'
    if b.get('is'): h+='<h2>最近の論点</h2><ul class="box">'+''.join(f'<li>{E(x)}</li>' for x in b['is'])+'</ul>\n'
    h+=f'<h2>今週の記事</h2>'+''.join(art(a) for a in arts)+'\n'
    if b.get('t'): h+='<h2>業界の用語</h2><ul class="box">'+''.join(f'<li><b>{E(x[0])}</b>:{E(x[1])}</li>' for x in b['t'])+'</ul>\n'
    h+=f'<p class="small">業界ごとの記事に「考える問い」を付けて読めるのは、<a href="../">BizOrderのアプリ</a>です。</p>\n'+FOOT
    open(f'ind/{k}.html','w',encoding='utf8').write(h);urls.append((p,LAST))
h=head('業界別まとめ(19業界の今週のニュース) | BizOrder','自動車・小売・銀行・IT・医薬など19業界の今週のニュースと基本をまとめて確認できます。','/ind/','website')
h+='<a class="top" href="../">← BizOrder トップへ</a>\n<h1>業界別まとめ</h1><p class="lead">19業界の今週のニュースと基本。</p><div class="rel">'+''.join(f'<a href="{k}.html">{E(n)}</a>' for k,n in IND)+'</div>\n'
open('ind/index.html','w',encoding='utf8').write(h+FOOT);urls.append(('/ind/',LAST))
# ---- sitemap(固定ページ+fw+kw+ind。fwは既存ファイルから自動)
fw=sorted([f for f in os.listdir('fw') if f.endswith('.html') and f!='index.html'],key=lambda f:int(f[:-5]))
rows=[('/',LAST),('/about.html','2026-12-06'),('/fw/','2026-12-09')]+[(f'/fw/{f}','2026-12-06') for f in fw]+urls
open('sitemap.xml','w',encoding='utf8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in rows)+'</urlset>\n')
# ---- アプリ側の語数表記
s=open('index.html',encoding='utf8').read()
s2=re.sub(r'ニュース用語 \d+語','ニュース用語 ${KW.length}語',s) if 'ニュース用語 100語' in s else s
if s2!=s: open('index.html','w',encoding='utf8').write(s2)
print('kw',len(KW),'ind',len(IND),'sitemap',len(rows))
