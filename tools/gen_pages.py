#!/usr/bin/env python3
"""BizOrder: 用語ページ(/kw/)・業界ページ(/ind/)・sitemap.xml を news.json / learn.json から自動生成する。
使い方(リポジトリ直下で): python3 tools/gen_pages.py [kw_new.json]
 - kw_new.json があれば learn.json のkwに追加(重複はスキップ・合計500語まで)
 - index.html の「ニュース用語 100語」を語数に追従させる
 - 何度実行しても同じ結果(冪等)"""
import json,sys,os,html,datetime,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
E=html.escape
BASE='https://bizorder.jp'
LIMIT=500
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
<title>{E(title)}</title><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="{typ}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/icons/icon-512.png"><meta property="og:site_name" content="BizOrder"><meta name="twitter:card" content="summary"><link rel="icon" type="image/png" sizes="48x48" href="/icons/favicon-v2.png"><link rel="icon" type="image/png" sizes="192x192" href="/icons/favicon-v2-192.png"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png?v=20261213">
<meta name="description" content="{E(desc)}"><link rel="canonical" href="{BASE}{path}"><style>{CSS}</style></head><body><div class="wrap">
'''
FOOT='<p class="small">BizOrder(ビズオーダー)は、新聞・ニュースを業界ごとに読み、考えるための無料アプリです。運営:やまさん<br><a href="/mba/">社会人MBA比較</a><br><a href="https://note.com/yamasan_2013" target="_blank" rel="noopener">運営者のnote</a><br><a href="/about.html">運営者情報・プライバシーポリシー</a><br><a href="/about.html#ads">広告について</a></p></div><script src="/share.js" defer></script></body></html>'
def rel_articles(k,n=3):
    r=[a for a in A if k in a[3]+a[7]]
    r.sort(key=lambda a:a[5],reverse=True);out=[];seen=set()
    for a in r:
        if a[6] in seen:continue
        seen.add(a[6]);out.append(a)
        if len(out)>=n:break
    return out
def art(a):
    return f'<a class="art" href="{E(a[6])}" target="_blank" rel="noopener"><b>{E(a[3])}</b><small>{E(a[4])} ・ {E(a[5])}</small>'+(f'<span>{E(a[7][:110])}…</span>' if a[7] else '')+'</a>'
# ---- 用語の詳しい解説(tools/kw_rich.json。無ければ従来の形)
RICH={}
if os.path.exists('tools/kw_rich.json'):
    for o in json.load(open('tools/kw_rich.json',encoding='utf8')):RICH[int(o['j'])]=o
NAME2J={t['n']:i for i,t in enumerate(KW)}
CSS+='.one{font-size:18px;font-weight:700;background:#eef3ff;color:#1d3a7a;border-radius:12px;padding:14px 16px;margin:8px 0 6px}.fig{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:10px;margin:6px 0}.fig svg{display:block;width:100%;height:auto;max-width:520px;margin:0 auto}.imp{margin:0;padding:0;list-style:none}.imp li{padding:6px 0;border-bottom:1px solid #f0f1f4}.imp b{color:#24365e;margin-right:8px}.mis{background:#fff8e6;border:1px solid #f1d48a;border-radius:14px;padding:14px 16px}.qz{border:1px solid #e5e7eb;border-radius:14px;padding:12px 16px;margin:10px 0}.qz p{margin:0 0 8px;font-weight:700}.qz button{display:block;width:100%;text-align:left;margin:6px 0;padding:10px 12px;border:1px solid #c9d1e3;border-radius:10px;background:#fff;font-size:15px;color:#1a2238;cursor:pointer}.qz button.ok{background:#e7f6ec;border-color:#3b8c5a}.qz button.ng{background:#fdecec;border-color:#c44}.qz .ex{display:none;font-size:14px;color:#3b4660;margin-top:6px}.qz.done .ex{display:block}'
QJS='<script>document.querySelectorAll(".qz").forEach(function(q){var a=+q.dataset.a;q.querySelectorAll("button").forEach(function(b,i){b.onclick=function(){if(q.classList.contains("done"))return;q.classList.add("done");b.classList.add(i===a?"ok":"ng");q.querySelectorAll("button")[a].classList.add("ok");try{gtag("event","kw_quiz",{ok:i===a})}catch(e){}}})})</script>'
def _w(t,n):
    t=str(t or '');return [t[i:i+n] for i in range(0,len(t),n)][:2] or ['']
def _txt(x,y,t,size,col,weight=400,n=14):
    ls=_w(t,n);dy=size+3;y0=y-(len(ls)-1)*dy/2
    return ''.join(f'<text x="{x}" y="{y0+i*dy:.0f}" font-size="{size}" fill="{col}" font-weight="{weight}" text-anchor="middle" dominant-baseline="central">{E(l)}</text>' for i,l in enumerate(ls))
ARW='<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M1 1L8 5L1 9" fill="none" stroke="#6b7a99" stroke-width="1.6"/></marker></defs>'
def svg(g):
    t=g.get('t');b=g.get('b') or []
    if not b:return ''
    W=340;o=[]
    if t=='cause':
        h=62;gap=26;y=6
        for i,x in enumerate(b[:5]):
            last=i==len(b[:5])-1
            fill,st,tc=('#fde8e1','#d8714d','#7a2e14') if last else ('#eef3ff','#6f8fd1','#1d3a7a')
            o.append(f'<rect x="20" y="{y}" width="300" height="{h}" rx="10" fill="{fill}" stroke="{st}"/>')
            o.append(_txt(170,y+22,x[0],16,tc,700,16));o.append(_txt(170,y+46,x[1] if len(x)>1 else '',13,'#4a5670',400,20))
            if not last:o.append(f'<line x1="170" y1="{y+h+2}" x2="170" y2="{y+h+gap-4}" stroke="#6b7a99" stroke-width="2" marker-end="url(#ar)"/>')
            y+=h+gap
        H=y-gap+8
    elif t=='updown':
        h=58;y=6
        for x in b[:4]:
            up=(x[1] if len(x)>1 else '')=='up';c,bg=('#c0392b','#fdecec') if up else ('#1f6fb2','#e8f1fb')
            o.append(f'<rect x="10" y="{y}" width="320" height="{h}" rx="10" fill="{bg}" stroke="{c}"/>')
            o.append(f'<text x="44" y="{y+h/2}" font-size="28" fill="{c}" font-weight="700" text-anchor="middle" dominant-baseline="central">{"↑" if up else "↓"}</text>')
            o.append(_txt(200,y+20,x[0],16,'#1a2238',700,16));o.append(_txt(200,y+42,x[2] if len(x)>2 else '',13,'#4a5670',400,18))
            y+=h+12
        H=y
    elif t=='actors':
        h=40;y=6
        for x in b[:4]:
            o.append(f'<rect x="6" y="{y}" width="110" height="{h}" rx="8" fill="#eef3ff" stroke="#6f8fd1"/>'+_txt(61,y+h/2,x[0],14,'#1d3a7a',700,7))
            o.append(f'<rect x="224" y="{y}" width="110" height="{h}" rx="8" fill="#e7f6ec" stroke="#3b8c5a"/>'+_txt(279,y+h/2,x[1] if len(x)>1 else '',14,'#1e5a36',700,7))
            o.append(f'<line x1="118" y1="{y+h/2+8}" x2="220" y2="{y+h/2+8}" stroke="#6b7a99" stroke-width="2" marker-end="url(#ar)"/>')
            o.append(_txt(170,y+h/2-8,x[2] if len(x)>2 else '',12,'#4a5670',400,8))
            y+=h+18
        H=y-10
    elif t=='time':
        n=len(b[:5]);y=14;step=54
        o.append(f'<line x1="40" y1="{y}" x2="40" y2="{y+(n-1)*step}" stroke="#9aa3b5" stroke-width="3"/>')
        for i,x in enumerate(b[:5]):
            yy=y+i*step
            o.append(f'<circle cx="40" cy="{yy}" r="8" fill="#24365e"/>')
            o.append(f'<text x="60" y="{yy-9}" font-size="13" fill="#24365e" font-weight="700" dominant-baseline="central">{E(x[0])}</text>')
            o.append(f'<text x="60" y="{yy+11}" font-size="14" fill="#1a2238" dominant-baseline="central">{E(x[1] if len(x)>1 else "")}</text>')
        H=y+(n-1)*step+30
    else:return ''
    return f'<div class="fig"><svg viewBox="0 0 {W} {H:.0f}" role="img" aria-label="図解">{ARW}{"".join(o)}</svg></div>'
def rich(t,j):
    r=RICH.get(j)
    if not r:return ''
    h=''
    if r.get('g'):h+='<h2>図で見る</h2>'+svg(r['g'])+'\n'
    if r.get('ex'):h+=f'<h2>身近な例</h2><div class="box"><p>{E(r["ex"])}</p></div>\n'
    if r.get('im'):h+='<h2>仕事への影響</h2><ul class="box imp">'+''.join(f'<li><b>{E(x[0])}</b>{E(x[1])}</li>' for x in r['im'] if len(x)>1)+'</ul>\n'
    if r.get('mis'):h+=f'<h2>よくある誤解</h2><div class="mis">{E(r["mis"])}</div>\n'
    if r.get('use'):h+=f'<h2>ニュースではこう使われる</h2><div class="box"><p>{E(r["use"])}</p></div>\n'
    return h
def quiz(j):
    r=RICH.get(j)
    if not r or not r.get('q'):return ''
    h='<h2>確認クイズ</h2>'
    for q in r['q'][:3]:
        try:a=int(q[2])
        except Exception:continue
        if not(0<=a<len(q[1])):continue
        h+=f'<div class="qz" data-a="{a}"><p>{E(q[0])}</p>'+''.join(f'<button type="button">{E(c)}</button>' for c in q[1])+f'<div class="ex">{E(q[3] if len(q)>3 else "")}</div></div>'
    return h+'\n'
def nxt(j):
    r=RICH.get(j)
    if not r:return ''
    ls=[(NAME2J[n],n) for n in (r.get('nx') or []) if n in NAME2J and NAME2J[n]!=j][:3]
    return ('<h2>次に読む</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(n)} ›</a>' for i,n in ls)+'</div>\n') if ls else ''
# ---- 用語ページ
os.makedirs('kw',exist_ok=True)
cats=list(dict.fromkeys(t['c'] for t in KW))
urls=[]
# 検索に出さない語(関連ニュースも検索の表示も0。tools/kw_noindex.txt)はsitemapにも入れない
NOIDX={int(l.split()[0]) for l in open('tools/kw_noindex.txt',encoding='utf8') if l.strip() and not l.startswith('#')} if os.path.exists('tools/kw_noindex.txt') else set()
KW_LM='2026-12-21'  # 用語ページの文を最後に直した日。sitemapの更新日は、これと載せている記事の新しい方(毎日「今日」にしない)
for j,t in enumerate(KW):
    p=f'/kw/{j}.html'
    title=f'{t["n"]}とは?意味とビジネスへの影響 | BizOrder'
    desc=f'{t["n"]}とは、{t["m"]}。ビジネスへの影響と、最近の関連ニュースをわかりやすく解説します。'
    same=[(i,x) for i,x in enumerate(KW) if x['c']==t['c'] and i!=j][:8]
    ra=rel_articles(t['k'])
    h=head(title,desc,p)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">ニュース用語一覧</a>\n<p><span class="cat">{E(t["c"])}</span></p><h1>{E(t["n"])}とは</h1>'+(f'<p class="one">ひとことで:{E(RICH[j]["s"])}</p>' if RICH.get(j,{}).get('s') else f'<p class="lead">{E(t["m"])}</p>')+'\n'
    h+=f'<h2>意味</h2><div class="box"><p>{E(t["n"])}とは、{E(t["m"])}。</p></div>\n<h2>ビジネスへの影響</h2><div class="box"><p>{E(t["i"])}。</p></div>\n'+rich(t,j)
    if ra: h+='<h2>最近の関連ニュース</h2>'+''.join(art(a) for a in ra)+'\n'
    h+=f'<!-- アフィリエイト枠(キャサリン担当・点検とタカさんOK後に中身を入れる)。分野={E(t["c"])}。中身が空なら表示されない -->\n<div class="aff" data-cat="{E(t["c"])}"></div>\n'
    h+=quiz(j)+nxt(j)
    if same: h+='<h2>同じ分野の用語</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(x["n"])}</a>' for i,x in same)+'</div>\n'
    h+=f'<div class="nav"><span>{("<a href=\"%d.html\">‹ %s</a>"%(j-1,E(KW[j-1]["n"]))) if j else ""}</span>{("<a href=\"%d.html\">%s ›</a>"%(j+1,E(KW[j+1]["n"]))) if j<len(KW)-1 else ""}</div>\n'+(QJS if RICH.get(j,{}).get('q') else '')+FOOT
    open(f'kw/{j}.html','w',encoding='utf8').write(h)
    if j not in NOIDX: urls.append((p,max([KW_LM]+[a[5] for a in ra])))
h=head(f'ニュース用語{len(KW)}語の解説一覧 | BizOrder',f'新聞・ニュースでよく出る経済・ビジネス用語{len(KW)}語を、意味とビジネスへの影響でわかりやすく解説。','/kw/','website')
h+=f'<a class="top" href="../">← BizOrder トップへ</a>\n<h1>ニュース用語{len(KW)}語の解説</h1><p class="lead">意味とビジネスへの影響を、短く。</p>\n'
for c in cats:
    h+=f'<h2>{E(c)}</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(t["n"])}</a>' for i,t in enumerate(KW) if t['c']==c)+'</div>\n'
open('kw/index.html','w',encoding='utf8').write(h+FOOT);urls.append(('/kw/',LAST))
# ---- 業界ページ
# 要点・影響・問いは news.json のオーダーノート(a[9])=自分たちの文章。ページは増やさない(B案1・12/16 タカさんOK)
ICSS='.pt{margin:0;padding-left:1.4em}.pt li{margin:10px 0}.pt small{display:block;color:#4a5670;font-size:14px;line-height:1.7}.nt{margin:-6px 0 16px;padding:2px 4px 2px 14px;border-left:3px solid #c9d1e3;font-size:14px;line-height:1.7}.nt p{margin:3px 0}.nt b{color:#24365e;margin-right:6px}'
MIT='<p class="small">「なぜ」「業界への影響」「考える問い」は、記事をもとにした当サイトの見立てです。実際の結果は変わることがあります。投資をすすめるものではありません。</p>\n'
def note(a): return a[9] if len(a)>9 and isinstance(a[9],dict) else {}
def points(arts,n=3):
    r=sorted([a for a in arts if note(a).get('w') and note(a).get('i')],key=lambda a:(sum(a[8] or []),a[5]),reverse=True)
    return r[:n]
def art_n(a,skip=()):
    o=note(a);x=''
    if o.get('i') and a[6] not in skip: x+=f'<p><b>業界への影響</b>{E(o["i"])}</p>'
    if o.get('q'): x+=f'<p><b>考える問い</b>{E(o["q"])}</p>'
    return art(a)+(f'<div class="nt">{x}</div>' if x else '')
# 広告(A8・PR表示):業界ページに1枠だけ。アプリ(index.htmlのADS)で掲載済みの案件と同じリンク・同じ文。用語ページ(/kw/)には出さない
_A8='https://px.a8.net/svt/ejp?a8mat='
AD={'est':('RSG不動産転職(不動産業界専門の転職支援)','不動産業界専門の転職エージェント。まずは無料で転職相談。対象地域・年齢は公式サイトで確認を。','4BIK89+4J4SJ6+4PCE+NTJWY',''),
 'cons':('RSG建設転職(建設業界専門の転職支援)','建設業界専門の転職エージェント。まずは無料で転職相談。対象地域・年齢は公式サイトで確認を。','4BIK89+42GNLE+4PCE+5YJRM',''),
 'eng':('Bizmates(ビジネス英会話)','ビジネスに特化したオンライン英会話。無料体験レッスンあり。','4BIMKT+DW44XE+2QEI+691UQ',''),
 'sik':('オンスク.JP(資格の学び放題)','スマホとパソコンで、いろいろな資格の講座を月額で。','4BIK89+4UG10Y+408S+60OXE','www18'),
 'plaud':('PLAUD NOTE(AIボイスレコーダー)','会議や商談を録音して、文字起こしと要約まで自動で。','4BIK89+555TWY+5J4W+5YZ76','www15'),
 'abk':('audiobook.jp(オーディオブック)','ビジネス書などを、耳で聴いて読めるサービス。','4BIK89+4MPE5U+3CJQ+64RJ6','')}
ADK={'est':'est','cons':'cons','trade':'eng','trv':'eng','fin':'sik','ins':'sik','hr':'sik','it':'plaud','ad':'plaud'}
def ad_box(k):
    t,d,c,g=AD[ADK.get(k,'abk')]
    return f'<div class="aff"><a href="{_A8}{c}" target="_blank" rel="nofollow sponsored noopener" data-ad="{E(t)}"><span class="pr">PR</span><b>{E(t)}</b></a><br><small>{E(d)}</small>'+(f'<img src="https://{g}.a8.net/0.gif?a8mat={c}" width="1" height="1" alt="" style="position:absolute;border:0;opacity:0">' if g else '')+'</div>\n'
# 小売・食品・外食だけ、今週の記事の下にBizFreshへのリンク(P-20261216-ジョン-2)
FRESH={'ret','food','dine'}
FRL='<p><a href="/fresh/"><b>小売・食品・外食の見出しをもっと読む → BizFresh</b></a></p>\n'
os.makedirs('ind',exist_ok=True)
d0=(datetime.date.fromisoformat(LAST)-datetime.timedelta(days=7)).isoformat()
_T={};exec(open('tools/themes_data.py',encoding='utf8').read(),_T)
def th_l(d): return ''.join(f'<a href="/{t["d"]}/{t["s"]}.html">{E(t["n"])}</a>' for t in _T['TH'] if t['d']==d)
for k,n in IND:
    b=L['ind'].get(k,{});p=f'/ind/{k}.html'
    arts=sorted([a for a in A if a[0]==k and a[5]>d0],key=lambda a:a[5],reverse=True)
    if len(arts)<5: arts=sorted([a for a in A if a[0]==k],key=lambda a:a[5],reverse=True)[:10]
    h=head(f'{n}業界のニュース【毎日更新】今週の動き・課題・用語 | BizOrder',f'{n}業界の最新ニュースを毎日まとめて更新。今週の要点3つと業界への影響、業界のしくみ・大事な指標・最近の課題・用語まで、1ページで確認できます。',p)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">業界一覧</a>\n<p><span class="cat">{E(n)}</span></p><h1>{E(n)}業界の今週のニュース</h1><p class="lead">{E(LAST)}更新・{len(arts)}本</p>\n'
    h=h.replace('</style>',ICSS+'</style>',1);pt=points(arts);sk={a[6] for a in pt}
    if len(pt)==3: h+='<h2>今週の要点3つ</h2><ol class="box pt">'+''.join(f'<li><a href="{E(a[6])}" target="_blank" rel="noopener"><b>{E(a[3])}</b></a><small>{E(a[4])} ・ {E(a[5])}</small><small>なぜ:{E(note(a)["w"])}</small><small>業界への影響:{E(note(a)["i"])}</small></li>' for a in pt)+'</ol>\n'+MIT
    else: sk=set()
    if b.get('st'): h+=f'<h2>業界のしくみ</h2><div class="box"><p>{E(b["st"])}</p></div>\n'
    if b.get('kpi'): h+='<h2>大事な指標</h2><ul class="box">'+''.join(f'<li>{E(x)}</li>' for x in b['kpi'])+'</ul>\n'
    if b.get('is'): h+='<h2>最近の論点</h2><ul class="box">'+''.join(f'<li>{E(x)}</li>' for x in b['is'])+'</ul>\n'
    h+='<h2>今週の記事</h2>'+''.join(art_n(a,sk) for a in arts[:5])+'\n'+ad_box(k)+''.join(art_n(a,sk) for a in arts[5:])+'\n'+(FRL if k in FRESH else '')
    if b.get('t'): h+='<h2>業界の用語</h2><ul class="box">'+''.join(f'<li><b>{E(x[0])}</b>:{E(x[1])}</li>' for x in b['t'])+'</ul>\n'
    if k in FRESH: h+='<h2>テーマ別に読む</h2><div class="rel">'+th_l('fresh/t')+'<a href="/shoken/">商圏分析(無料の地図)</a></div>\n'
    h+='<h2>話題別に読む</h2><div class="rel">'+th_l('topic')+'</div>\n<h2>ほかの業界</h2><div class="rel">'+''.join(f'<a href="{x}.html">{E(y)}</a>' for x,y in IND if x!=k)+'</div>\n'
    h+=f'<p class="small">記事ごとに、ビジネスフレームワークへの当てはめまで読めるのは、<a href="../">BizOrderのアプリ</a>です。</p>\n'+FOOT
    open(f'ind/{k}.html','w',encoding='utf8').write(h);urls.append((p,LAST))
h=head('業界別まとめ(19業界の今週のニュース) | BizOrder','自動車・小売・銀行・IT・医薬など19業界の今週のニュースと基本をまとめて確認できます。','/ind/','website')
h+='<a class="top" href="../">← BizOrder トップへ</a>\n<h1>業界別まとめ</h1><p class="lead">19業界の今週のニュースと基本。</p><div class="rel">'+''.join(f'<a href="{k}.html">{E(n)}</a>' for k,n in IND)+'</div>\n'
open('ind/index.html','w',encoding='utf8').write(h+FOOT);urls.append(('/ind/',LAST))
# ---- テーマ別ニュース(/fresh/t/・/topic/)。設定は tools/themes_data.py(2026-12-26 タカさん決定)
exec(open('tools/gen_themes.py',encoding='utf8').read())
# ---- sitemap(固定ページ+fw+kw+ind。fwは既存ファイルから自動)
fw=sorted([f for f in os.listdir('fw') if f.endswith('.html') and f!='index.html'],key=lambda f:int(f[:-5]))
# フレームワークのページは、載せたニュースの実例がいちばん新しい日を更新日にする(実例は tools/seo_post.py が入れる)
FWN={x['n']:i for i,x in enumerate(L['fw'])};FWLM={}
for a in A:
    i=FWN.get(note(a).get('f'))
    if i is not None and note(a).get('a'): FWLM[i]=max(FWLM.get(i,'2026-12-26'),a[5])
rows=[('/',LAST),('/fresh/',LAST),('/kotoba/',LAST),('/yougo/',LAST),('/shoken/','2026-12-26'),*[(f'/shoken/{x}','2026-12-26') for x in sorted(os.listdir('shoken')) if x.endswith('.html') and x!='index.html'],*TH_ROWS,('/kyoyo/','2026-12-26'),('/about.html','2026-12-06'),('/fw/','2026-12-09')]+[(f'/fw/{f}',FWLM.get(int(f[:-5]),'2026-12-26')) for f in fw]+urls
# /yougo/t/(1語1ページ。tools/gen_yougo_pages.py が作る)も、ファイルがあれば入れる。作り直しで翌朝に消えないように(2026-12-18 カルロス点検の必須)
YG_LM='2026-12-19'  # tools/gen_yougo_pages.py の YG_LM と同じ日付
if os.path.isdir('yougo/t'): rows+=[(f'/yougo/t/{n}.html',YG_LM) for n in sorted(int(f[:-5]) for f in os.listdir('yougo/t') if re.fullmatch(r'\d+\.html',f))]
# /mba/(社会人MBA比較。tools/gen_mba_pages.py が作る)も、ファイルがあれば入れる。作り直しで消えないように(2026-12-20 クロ)
MBA_LM='2026-12-20'
if os.path.isdir('mba'): rows+=[('/mba/',MBA_LM),('/mba/c/',MBA_LM)]+[(f'/mba/{d}/{x}',MBA_LM) for d in ('c','s','area') if os.path.isdir(f'mba/{d}') for x in sorted(os.listdir(f'mba/{d}')) if x.endswith('.html') and x!='index.html']
open('sitemap.xml','w',encoding='utf8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in rows)+'</urlset>\n')
# ---- アプリ側の語数表記
s=open('index.html',encoding='utf8').read()
s2=re.sub(r'ニュース用語 \d+語','ニュース用語 ${KW.length}語',s) if 'ニュース用語 100語' in s else s
# ---- 起動画面の本数(記事の総数と「うち新着」)を index.html に書きこむ。記事データの到着を待たずに出すため(2026-12-18)
try:
    _it=json.load(open('news.json',encoding='utf8'))['items'];_c={}
    for _x in _it: _c[_x[5]]=_c.get(_x[5],0)+1
    _d=sorted(k for k in _c if isinstance(k,str) and re.fullmatch(r'\d{4}-\d\d-\d\d',k) and _c[k]>=10)
    s2=re.sub(r'<b id="spn" data-n="\d*" data-nw="\d*">',f'<b id="spn" data-n="{len(_it)}" data-nw="{_c[_d[-1]] if _d else ""}">',s2)
except Exception as _e: print('splash count skip',_e)
if s2!=s: open('index.html','w',encoding='utf8').write(s2)
print('kw',len(KW),'ind',len(IND),'sitemap',len(rows))
# ---- 用語ページの新構成(図解・クイズ等)を上書き(237行。データがあれば必ず実行=新構成が消えないように)
if os.path.exists('tools/kw_v2_data.py'):
    import subprocess;subprocess.run([sys.executable,'tools/gen_kw_v2.py'],check=True)
# ---- 検索向けの仕上げ(構造化データ・フレームワークのニュース実例)。いちばん最後に実行
if os.path.exists('tools/seo_post.py'):
    import subprocess;subprocess.run([sys.executable,'tools/seo_post.py'],check=True)
