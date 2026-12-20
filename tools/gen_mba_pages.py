# 社会人MBA比較(bizorder.jp/mba/)を作る。
# 入力:tools/mba_src/index.html と fac.js(マイクのArtifactの最新版をそのまま置く)
# 出力:mba/index.html・mba/fac.js・mba/style.css・mba/s/*.html(学校別)・mba/area/*.html(地域別)・sitemap.xml の /mba/ 行
# 使い方:python3 tools/gen_mba_pages.py (Playwright の chromium が要る)
import json, re, os, html, datetime, pathlib
from playwright.sync_api import sync_playwright

# ===== サイト名はここだけで決める =====
SITE = '社会人MBA比較'
BRAND = 'BizOrder'
DIR = 'mba'
# =====================================
BASE = f'https://bizorder.jp/{DIR}/'
GA = 'G-ECQHBXRWXS'
UPD = '2026年12月'
TODAY = datetime.date.today().isoformat()
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / 'mba_src'
OUT = ROOT / DIR

def ttl(x): return f'{x}|{SITE}({BRAND})'

SLUG = ['nucb','kbs','hub','wbs','kyoto','kobe','globis','abs','tsukuba','tmu','meiji','ritsumeikan','hosei','chuo','rikkyo','doshisha','kwansei','mpd','bbt','sbi','kaishi','kit',
        'globis-tanka','nucb-tanka','hosei-manager','kwansei-recurrent','chuo-tanka','bbt-opencollege','kbs-seminar','nikkei-bs','keio-mcc']
AREA = {'東京':'tokyo','神奈川':'kanagawa','茨城':'ibaraki','宮城':'miyagi','愛知':'aichi','京都':'kyoto','大阪':'osaka','兵庫':'hyogo','福岡':'fukuoka','オンライン':'online'}
AREA_T = {k:(k+'で通える' if k!='オンライン' else 'オンラインで受けられる') for k in AREA}

GA_JS = ("<script>(function(){if(window.gtag)return;var id='"+GA+"';window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};"
 "var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.appendChild(s);gtag('js',new Date());gtag('config',id);"
 "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[rel~=\"sponsored\"]');if(a)gtag('event','ad_click',{ad_name:a.dataset.ad||'',ad_place:'"+DIR+"',transport_type:'beacon'})},true)})();</script>")

e = lambda s: html.escape(str(s), quote=True)
def jld(o): return '<script type="application/ld+json">'+json.dumps(o, ensure_ascii=False)+'</script>'
def crumbs(items):  # [(name,url)]
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}
def head(title, desc, url, extra=''):
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{e(SITE)}({BRAND})"><meta property="og:title" content="{e(title)}">'
            f'<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary">\n'
            f'<link rel="icon" href="/favicon.ico">\n{extra}{GA_JS}\n')
def cut(s, n): s = re.sub(r'\s+', ' ', s); return s if len(s) <= n else s[:n-1]+'…'

src = (SRC/'index.html').read_text(encoding='utf-8')
styles = re.findall(r'<style>(.*?)</style>', src, re.S)
css = '\n'.join(styles)
stack_js = re.search(r'<script>new MutationObserver.*?</script>', src).group(0)
footer = re.search(r'<footer class="wrap">.*?</footer>', src, re.S).group(0)

# ---- JSでデータと詳細画面を取り出す ----
probe = src.replace("addEventListener('hashchange',route);route();", "addEventListener('hashchange',route);route();window.__S=S;window.__detail=detail;", 1)
tmp = SRC / '_probe.html'; tmp.write_text(probe, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.route('**/fonts.googleapis.com/**', lambda r: r.abort()); pg.route('**/googletagmanager.com/**', lambda r: r.abort())
    pg.goto(tmp.as_uri())
    S = pg.evaluate("__S.map(s=>({n:s.n,t:s.t,ar:s.ar,loc:s.loc,costT:s.costT,cost:s.cost,ky:s.ky,fmt:s.fmt,url:s.url,deg:s.deg,cert:s.cert,tanka:s.tanka,time:s.time,fields:s.fields,pg:(s.pg||[]).map(p=>p.n)}))")
    DET = []
    for i in range(len(S)):
        pg.evaluate(f'__detail({i})'); DET.append(pg.inner_html('#dBody'))
    b.close()
tmp.unlink()
assert len(S) == len(SLUG), (len(S), len(SLUG))
for s, sl in zip(S, SLUG): s['slug'] = sl

OUT.mkdir(exist_ok=True); (OUT/'s').mkdir(exist_ok=True); (OUT/'area').mkdir(exist_ok=True)
(OUT/'style.css').write_text(css + '\n.pg h3{font-size:16px;border:0;padding:0;margin:0}.crumb{font-size:13px;color:var(--mute);padding:10px 0 0}.crumb a{color:var(--acc)}.lead{color:var(--mute);margin:6px 0 0}.links{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}.links a{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:6px 12px;text-decoration:none;color:var(--ink);font-size:14px}.links a:hover{border-color:var(--acc);color:var(--acc)}.sl{display:grid;gap:10px}.sl a{color:var(--ink)}\n', encoding='utf-8')
(OUT/'fac.js').write_text((SRC/'fac.js').read_text(encoding='utf-8'), encoding='utf-8')

def topbar():
    return f'<div class="top"><div class="wrap"><b><a href="/{DIR}/" style="color:inherit">{e(SITE)}</a><em>by {BRAND}</em></b><a href="/{DIR}/#list">比較表</a><a href="/{DIR}/#fac">講師</a><a href="/{DIR}/#prep">予備校</a><a href="https://bizorder.jp/">{BRAND} ›</a></div></div>'
FUJI_AD = '<section class="box"><h3>ビジネス誌を定期購読で読む<span class="pr">PR</span></h3><p class="src" style="margin:0 0 6px">各校とは関係のない広告です(Fujisan.co.jp)。</p><ul class="links"><li><a href="https://px.a8.net/svt/ejp?a8mat=4BIV7W+5B45YQ+13X8+5ZU2A" rel="nofollow sponsored noopener" target="_blank">週刊ダイヤモンド</a><img border="0" width="1" height="1" src="https://www10.a8.net/0.gif?a8mat=4BIV7W+5B45YQ+13X8+5ZU2A" alt="" style="position:absolute"></li><li><a href="https://px.a8.net/svt/ejp?a8mat=4BIV7W+5B45YQ+13X8+609HU" rel="nofollow sponsored noopener" target="_blank">PRESIDENT(プレジデント)</a><img border="0" width="1" height="1" src="https://www14.a8.net/0.gif?a8mat=4BIV7W+5B45YQ+13X8+609HU" alt="" style="position:absolute"></li></ul></section>'


def page(title, desc, url, crumb, body):
    return (head(title, desc, url, f'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@600;700&display=swap" rel="stylesheet">\n<link rel="stylesheet" href="/{DIR}/style.css">\n{stack_js}\n' + jld(crumbs(crumb)) + '\n')
            + '</head>\n<body>\n' + topbar() + '\n' + body + '\n' + footer + '\n</body>\n</html>\n')

def courses(s): return '・'.join(s['pg'])
def short_desc(s):
    c = f"コース:{courses(s)}。" if s['pg'] else ''
    return cut(f"{s['n']}の学費({re.split(r'[((]', s['costT'] or '公式で確認')[0]})・受け方({'・'.join(s['fmt'])})・場所・入試と日程・講師を、ほかの社会人MBA・ビジネススクールと同じ14項目で比較。{c}", 150)

# ---- 学校別ページ ----
for i, s in enumerate(S):
    d = DET[i]
    d = d.replace('<h2 id="dTitle">', '<h1 id="dTitle" style="font-size:clamp(24px,3.6vw,34px)">', 1).replace('</h2>', '</h1>', 1)
    d = re.sub(r'<article class="pg"><h4>(.*?)</h4>', lambda m: f'<article class="pg"><h3>{e(s["n"])} {m.group(1)}</h3>', d)
    same = [t for t in S if t is not s and set(t['ar']) & set(s['ar']) - {'オンライン'}][:10] or [t for t in S if t is not s and 'オンライン' in t['ar']][:10]
    lead = f'<p class="lead">{e(s["n"])}の学費・入試・講師を、14の項目でまとめました({UPD}時点)。' + (f'コース:{e(courses(s))}' if s['pg'] else '') + '</p>'
    areas = ''.join(f'<li><a href="/{DIR}/area/{AREA[a]}.html">{e(AREA_T[a])}スクール</a></li>' for a in s['ar'] if a in AREA)
    body = (f'<main class="wrap"><nav class="crumb"><a href="https://bizorder.jp/">{BRAND}</a> › <a href="/{DIR}/">{e(SITE)}</a> › {e(s["n"])}</nav>'
            f'<div id="dBody" style="padding:14px 0 30px">{d}{lead}'
            f'<section class="box"><h3>ほかのスクールと比べる</h3><ul class="links"><li><a href="/{DIR}/#list">31件(MBA22校+単科・短期講座)の比較表を見る</a></li>{areas}</ul>'
            f'<h3 style="margin-top:14px">近くのスクール</h3><ul class="links">' + ''.join(f'<li><a href="/{DIR}/s/{t["slug"]}.html">{e(t["n"])}</a></li>' for t in same) + '</ul>'
            f'<p class="src" style="margin:10px 0 0">経営の言葉がわからないときは <a href="https://bizorder.jp/yougo/">ビジネス用語図解</a>(500語を図で解説)へ。</p></section>' + FUJI_AD + '</div></main>')
    url = f'{BASE}s/{s["slug"]}.html'
    (OUT/'s'/f'{s["slug"]}.html').write_text(page(ttl(f'{s["n"]}の学費・入試・講師'), short_desc(s), url,
        [(BRAND,'https://bizorder.jp/'),(SITE,BASE),(s['n'],url)], body), encoding='utf-8')

# ---- 地域別ページ ----
def li(s):
    c = f'<br><small>コース:{e(courses(s))}</small>' if s['pg'] else ''
    return f'<li><a href="/{DIR}/s/{s["slug"]}.html"><b>{e(s["n"])}</b></a>({e(s["t"])}・{e("・".join(s["fmt"]))})<br><small>費用:{e(s["costT"] or "-")}/場所:{e(s["loc"] or "-")}</small>{c}</li>'
for a, sl in AREA.items():
    L = [s for s in S if a in s['ar']]
    if not L: continue
    mba = [s for s in L if s['t'] == 'MBA']; tk = [s for s in L if s['t'] != 'MBA']
    title = ttl(f'{AREA_T[a]}社会人MBA・ビジネススクール{len(L)}件の学費・入試')
    desc = cut(f'{AREA_T[a]}社会人向けMBA大学院{len(mba)}校と単科・短期講座{len(tk)}件を、学費・受け方・入試・講師で比較({UPD}時点)。' + '・'.join(s['n'] for s in mba[:6]), 150)
    url = f'{BASE}area/{sl}.html'
    body = (f'<main class="wrap"><nav class="crumb"><a href="https://bizorder.jp/">{BRAND}</a> › <a href="/{DIR}/">{e(SITE)}</a> › {e(a)}</nav>'
            f'<div id="dBody" style="padding:14px 0 30px"><h1 style="font-size:clamp(24px,3.6vw,34px)">{e(AREA_T[a])}社会人MBA・ビジネススクール</h1>'
            f'<p class="lead">{len(L)}件({UPD}時点。サテライト校を含む)。学費は各校の公表値です。出願前に必ず公式の募集要項を確認してください。</p>'
            + (f'<section class="box"><h3>MBA(学位が取れる大学院)</h3><ul class="sl">' + ''.join(li(s) for s in mba) + '</ul></section>' if mba else '')
            + (f'<section class="box"><h3>単科・短期講座</h3><ul class="sl">' + ''.join(li(s) for s in tk) + '</ul></section>' if tk else '')
            + f'<section class="box"><h3>ほかの地域</h3><ul class="links">' + ''.join(f'<li><a href="/{DIR}/area/{v}.html">{e(k)}</a></li>' for k, v in AREA.items() if k != a and any(k in s['ar'] for s in S)) + f'<li><a href="/{DIR}/#list">比較表で絞り込む</a></li></ul></section></div></main>')
    (OUT/'area'/f'{sl}.html').write_text(page(title, desc, url, [(BRAND,'https://bizorder.jp/'),(SITE,BASE),(a,url)], body), encoding='utf-8')

# ---- 切り口ページ(/mba/c/。検索されやすい条件ごとの一覧。2026-12-20 クロ) ----
(OUT/'c').mkdir(exist_ok=True)
NATL = ('一橋大学','京都大学','神戸大学','筑波大学','東京都立大学')
MBA_ = lambda s: s['t'] == 'MBA'
WORK = lambda s: bool(set(s['fmt']) & {'夜間','土日','オンライン'})
def cert(s, k): return bool(s.get('cert')) and k in s['cert'] and MBA_(s)
ANG = [  # (slug, 見出し, 説明, 条件, 並びを学費順に, 選び方のポイント)
 ('cheap', '学費が安い社会人MBA', '学位が取れる国内MBAを、学費(総額)の安い順に並べました。', lambda s: MBA_(s) and s['cost'] is not None, 1,
  ['国立は入学料と授業料が国の標準額で、2年で約130万円台です。','私立は300万円前後が多く、給付金で負担を減らせる学校があります。','学費のほかに、教材費や通う交通費も見ておきましょう。']),
 ('under150', '学費150万円以下で通えるMBA', '2年の学費総額が150万円以下の国内MBAです。', lambda s: MBA_(s) and s['cost'] is not None and s['cost'] <= 150, 1,
  ['ほとんどが国公立です。入試の倍率が高めなので、早めに準備しましょう。','平日夜や土曜に通える学校もあります。']),
 ('under200', '学費200万円以下の社会人MBA', '2年の学費総額が200万円以下のMBAです。', lambda s: MBA_(s) and s['cost'] is not None and s['cost'] <= 200, 1,
  ['国公立のほか、学費を抑えた私立も入ります。','給付金の対象かどうかで、実際の負担は大きく変わります。']),
 ('under300', '学費300万円以下の社会人MBA', '2年の学費総額が300万円以下のMBAです。', lambda s: MBA_(s) and s['cost'] is not None and s['cost'] <= 300, 1,
  ['私立の多くがこの価格帯です。','給付金の対象なら、最大で学費の一部が戻ります。']),
 ('kokuritsu', '国公立の社会人MBA', '国立大学・公立大学の経営大学院です。学費が安く、研究にも強いのが特徴です。', lambda s: MBA_(s) and s['n'].startswith(NATL), 1,
  ['学費は2年で約130万〜160万円です。','入試の倍率が高い学校が多くあります。','平日夜に通えるかは学校ごとに違います。']),
 ('shiritsu', '私立の社会人MBA', '私立大学・大学院大学のMBAです。', lambda s: MBA_(s) and not s['n'].startswith(NATL), 1,
  ['夜間・土日・オンラインなど、働きながら通える形が多くあります。','給付金の対象校が多いのも特徴です。']),
 ('online', 'オンラインで取れるMBA', 'オンラインで授業を受けられる国内MBAです。通学と組み合わせられる学校もあります。', lambda s: MBA_(s) and 'オンライン' in s['fmt'], 1,
  ['授業がリアルタイムか、録画かで学び方が変わります。','オンラインでも学位は通学と同じです。','地方に住んでいても、東京の学校で学べます。']),
 ('yakan', '平日夜に通える社会人MBA', '平日の夜に授業がある国内MBAです。', lambda s: MBA_(s) and '夜間' in s['fmt'], 1,
  ['職場から授業に間に合うか、校舎の場所を確かめましょう。','土日と組み合わせる学校が多くあります。']),
 ('donichi', '土日に通える社会人MBA', '土曜・日曜に授業がある国内MBAです。', lambda s: MBA_(s) and '土日' in s['fmt'], 1,
  ['平日が忙しい人や、地方から通う人に向きます。','週末がまるごと埋まる期間があるので、家族とも相談しましょう。']),
 ('zenjitsu', '全日制のMBA', '平日の昼間に学ぶ全日制のMBAです。仕事を休んで集中して学ぶ人向けです。', lambda s: MBA_(s) and '全日' in s['fmt'], 1,
  ['1年で修了できるコースもあります。','会社の派遣や休職制度を使う人が多くいます。']),
 ('yakan-online', '夜間とオンラインを組み合わせられるMBA', '平日夜の通学とオンラインの両方で学べるMBAです。', lambda s: MBA_(s) and {'夜間','オンライン'} <= set(s['fmt']), 1,
  ['出張や残業の日はオンラインに切り替えられます。','振替受講の決まりは学校ごとに確かめましょう。']),
 ('hatarakinagara', '働きながら通える社会人MBA', '平日夜・土日・オンラインのどれかで学べる、仕事を続けたまま通えるMBAです。', lambda s: MBA_(s) and WORK(s), 1,
  ['仕事と両立できるかは、週に何時間あけられるかで決まります。','2年で修了するには、週15〜20時間ほどの勉強時間を見ておきましょう。']),
 ('1nen', '1年で取れるMBA', '1年(または1年半)で修了できるコースがあるMBAです。', lambda s: MBA_(s) and bool(re.search(r'1年|１年', s.get('time') or '')), 1,
  ['短く修了できるぶん、授業の密度は高くなります。','全日制が多いので、仕事との両立は難しくなります。']),
 ('kyufukin', '教育訓練給付金の対象になるMBA・講座', '国の教育訓練給付金の対象になるMBA・講座です。条件を満たすと学費の一部が戻ります。', lambda s: bool(s['ky']), 1,
  ['給付を受けるには、雇用保険の加入期間などの条件があります。','申請はハローワークで行います。受講前の手続きが必要なものもあります。']),
 ('kokusai-ninsho', '国際認証を受けたMBA', 'AACSB・EQUIS・AMBAなど、国際認証を受けた国内MBAです。', lambda s: MBA_(s) and bool(s.get('cert')) and bool(re.search('AACSB|EQUIS|AMBA|EFMD', s['cert'])), 1,
  ['国際認証は、教育の質を外部の機関が認めたしるしです。','海外で働きたい人や、転職で学歴を示したい人に向きます。']),
 ('aacsb', 'AACSB認証のMBA', '国際認証AACSBを受けた国内MBAです。', lambda s: cert(s, 'AACSB'), 1, ['AACSBは、世界で最も知られたビジネススクールの認証です。']),
 ('equis', 'EQUIS認証のMBA', '国際認証EQUISを受けた国内MBAです。', lambda s: cert(s, 'EQUIS'), 1, ['EQUISは、ヨーロッパの機関による国際認証です。']),
 ('amba', 'AMBA認証のMBA', '国際認証AMBAを受けた国内MBAです。', lambda s: cert(s, 'AMBA'), 1, ['AMBAは、MBAの課程そのものを審査するイギリスの認証です。']),
 ('tanka', '1科目から始められるビジネススクール', '学位を取る前に、1科目から受講できる講座です。単科で取った単位を本科に生かせるものもあります。', lambda s: s['t'] != 'MBA' or bool(s.get('tanka')), 1,
  ['まず1科目受けて、続けられるか試せます。','本科に進んだとき、単位を移せるかは学校ごとに違います。']),
 ('tanki', 'ビジネススクールの短期講座', '学位なしで受けられる、ビジネススクールの短期講座・セミナーです。', lambda s: s['t'] != 'MBA', 1,
  ['数日〜数か月で、経営の考え方をまとめて学べます。','会社の研修費で受けられることもあります。']),
]
for f in ['経営戦略','マーケティング','ファイナンス・会計','起業・新規事業','人と組織・リーダーシップ','事業承継','グローバル','データサイエンス']:
    sl = {'経営戦略':'senryaku','マーケティング':'marketing','ファイナンス・会計':'finance','起業・新規事業':'kigyo','人と組織・リーダーシップ':'soshiki','事業承継':'shokei','グローバル':'global','データサイエンス':'data'}[f]
    ANG.append((f'field-{sl}', f'{f}に強いMBA', f'{f}に力を入れている国内MBA・講座です(看板講座や専任教員の専門をもとにした編集部の判断)。',
                (lambda f: lambda s: f in (s.get('fields') or []) or (f=='人と組織・リーダーシップ' and '人と組織' in (s.get('fields') or [])))(f), 1,
                [f'{f}の科目がどれだけあるか、ゼミで深められるかを確かめましょう。']))
for a, asl in AREA.items():
    if a == 'オンライン': continue
    for fm, fsl in (('夜間','yakan'),('土日','donichi')):
        ANG.append((f'{asl}-{fsl}', f'{a}で{"平日夜" if fm=="夜間" else "土日"}に通えるMBA', f'{a}の校舎(サテライト校を含む)で、{"平日夜" if fm=="夜間" else "土日"}に授業がある社会人向けMBA・講座です。',
                    (lambda a, fm: lambda s: a in s['ar'] and fm in s['fmt'])(a, fm), 1, ['職場や自宅から校舎まで、通いやすいかを確かめましょう。']))
    ANG.append((f'{asl}-cheap', f'{a}で学費が安いMBA', f'{a}で通える国内MBAを、学費の安い順に並べました。', (lambda a: lambda s: a in s['ar'] and MBA_(s) and s['cost'] is not None)(a), 1, ['国公立があれば、学費は大きく下がります。']))
REG = {'kanto': ('首都圏', {'東京','神奈川','茨城'}), 'kansai': ('関西', {'京都','大阪','兵庫'})}
for rsl, (rn, rs) in REG.items():
    ANG.append((f'{rsl}', f'{rn}の社会人MBA', f'{rn}({"・".join(sorted(rs))})で通える社会人向けMBA・講座です。', (lambda rs: lambda s: bool(rs & set(s['ar'])))(rs), 1, ['勤め先と自宅の間にある校舎を選ぶと続けやすくなります。']))
    ANG.append((f'{rsl}-yakan', f'{rn}で平日夜に通えるMBA', f'{rn}で平日夜に授業がある社会人向けMBA・講座です。', (lambda rs: lambda s: bool(rs & set(s['ar'])) and '夜間' in s['fmt'])(rs), 1, ['仕事帰りに間に合う時間か、確かめましょう。']))

def row(s):
    return (f'<tr><td data-l="学校・講座"><a href="/{DIR}/s/{s["slug"]}.html"><b>{e(s["n"])}</b></a><br><small>{e(s["t"])}{"・給付金対象" if s["ky"] else ""}</small></td>'
            f'<td data-l="学費">{e(s["costT"] or "-")}</td><td data-l="受け方">{e("・".join(s["fmt"]))}</td><td data-l="場所">{e(s["loc"] or "-")}</td></tr>')
made = []
for sl, h1, lead, cond, by_cost, tips in ANG:
    L = [s for s in S if cond(s)]
    if len(L) < 3: continue
    if by_cost: L = sorted(L, key=lambda s: (s['cost'] is None, s['cost'] if s['cost'] is not None else 0))
    made.append((sl, h1, len(L)))
for sl, h1, lead, cond, by_cost, tips in ANG:
    if sl not in {m[0] for m in made}: continue
    L = [s for s in S if cond(s)]
    if by_cost: L = sorted(L, key=lambda s: (s['cost'] is None, s['cost'] if s['cost'] is not None else 0))
    url = f'{BASE}c/{sl}.html'
    cheapest = next((s for s in L if s['cost'] is not None), None)
    summ = f'{len(L)}件。' + (f'学費がいちばん安いのは{cheapest["n"]}({re.split(r"[((]", cheapest["costT"])[0]})です。' if cheapest else '')
    title = ttl(f'{h1}{len(L)}選【{UPD}】学費・受け方で比較')
    desc = cut(f'{h1}を{len(L)}件、学費・受け方・場所で比較({UPD}時点)。{summ}' + '・'.join(s['n'] for s in L[:4]), 150)
    rel = [m for m in made if m[0] != sl]
    near = [m for m in rel if m[0].split('-')[0] == sl.split('-')[0]][:6] + [m for m in rel if m[0] in ('cheap','online','hatarakinagara','kyufukin','kokuritsu','yakan','donichi','tanka')][:8]
    seen=set(); near=[m for m in near if not (m[0] in seen or seen.add(m[0]))]
    body = (f'<main class="wrap"><nav class="crumb"><a href="https://bizorder.jp/">{BRAND}</a> › <a href="/{DIR}/">{e(SITE)}</a> › <a href="/{DIR}/c/">条件から探す</a> › {e(h1)}</nav>'
            f'<div id="dBody" style="padding:14px 0 30px"><h1 style="font-size:clamp(24px,3.6vw,34px)">{e(h1)}{len(L)}選</h1>'
            f'<p class="lead">{e(lead)}{e(summ)}({UPD}時点。学費は各校の公表値)</p>'
            f'<section class="box"><h3>一覧(学費の安い順)</h3><ul class="sl">' + ''.join(li(s) for s in L) + '</ul></section>'
            f'<section class="box"><h3>選び方のポイント</h3><ul class="ft">' + ''.join(f'<li>{e(t)}</li>' for t in tips) + '<li>出願の前に、必ず各校の募集要項で最新の情報を確かめてください。</li></ul></section>'
            f'<section class="box"><h3>ほかの条件で探す</h3><ul class="links"><li><a href="/{DIR}/#list">31件(MBA22校+単科・短期講座)の比較表(絞り込み)</a></li>' + ''.join(f'<li><a href="/{DIR}/c/{m[0]}.html">{e(m[1])}</a></li>' for m in near) + f'<li><a href="/{DIR}/c/">条件の一覧</a></li></ul></section></div></main>')
    il = jld({"@context":"https://schema.org","@type":"ItemList","name":h1,"itemListElement":[{"@type":"ListItem","position":i+1,"name":s['n'],"url":f"{BASE}s/{s['slug']}.html"} for i,s in enumerate(L)]})
    (OUT/'c'/f'{sl}.html').write_text(page(title, desc, url, [(BRAND,'https://bizorder.jp/'),(SITE,BASE),('条件から探す',BASE+'c/'),(h1,url)], body).replace('</head>', il+'\n</head>',1), encoding='utf-8')
url = f'{BASE}c/'
body = (f'<main class="wrap"><nav class="crumb"><a href="https://bizorder.jp/">{BRAND}</a> › <a href="/{DIR}/">{e(SITE)}</a> › 条件から探す</nav>'
        f'<div id="dBody" style="padding:14px 0 30px"><h1 style="font-size:clamp(24px,3.6vw,34px)">条件から探す社会人MBA・ビジネススクール</h1>'
        f'<p class="lead">学費・受け方・場所・国際認証・得意分野など、{len(made)}の条件で一覧にしました({UPD}時点)。</p>'
        f'<section class="box"><ul class="links">' + ''.join(f'<li><a href="/{DIR}/c/{m[0]}.html">{e(m[1])}({m[2]})</a></li>' for m in made) + '</ul></section></div></main>')
(OUT/'c'/'index.html').write_text(page(ttl('条件から探す社会人MBA・ビジネススクール'), cut(f'学費が安い・オンライン・夜間・土日・給付金・国際認証・地域など{len(made)}の条件で、国内MBAとビジネススクールを一覧にしました({UPD}時点)。',150), url,
    [(BRAND,'https://bizorder.jp/'),(SITE,BASE),('条件から探す',url)], body), encoding='utf-8')
for old in (OUT/'c').glob('*.html'):
    if old.stem != 'index' and old.stem not in {m[0] for m in made}: old.unlink()
ANGLE_LINKS = ''.join(f'<li><a href="/{DIR}/c/{m[0]}.html">{e(m[1])}</a></li>' for m in made)

# ---- トップ(Artifactの版に SEO 用の手当て) ----
h = src
h = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', h)
h = re.sub(r"addEventListener\('claude:export'.*?\n", '', h)
top_title = ttl('国内MBA・ビジネススクールの学費・入試・講師')
m = re.search(r'<meta name="description" content="([^"]*)">', h); top_desc = html.unescape(m.group(1))
h = h.replace('<title>社会人のビジネススクール比較</title>', head(top_title, top_desc, BASE, '').split('initial-scale=1">\n',1)[1].split('<link rel="icon"')[0].replace(f'<meta name="description" content="{e(top_desc)}">\n',''), 1)
h = h.replace('</head>', jld({"@context":"https://schema.org","@type":"ItemList","name":SITE,"itemListElement":[{"@type":"ListItem","position":i+1,"name":s['n'],"url":f"{BASE}s/{s['slug']}.html"} for i,s in enumerate(S)]})
              + '\n' + jld(crumbs([(BRAND,'https://bizorder.jp/'),(SITE,BASE)])) + '\n' + GA_JS + '\n</head>', 1)
h = h.replace('<small>BIZORDER</small><b>ビジネススクール比較</b>', f'<small>BIZORDER</small><b>{e(SITE)}</b>', 1)
h = h.replace('<b>ビジネススクール比較<em>by BizOrder</em></b>', f'<b>{e(SITE)}<em>by {BRAND}</em></b>', 1)
# 一覧の「詳しく」→学校別ページへ(連絡帳438行)。mba_src は変えず、ここで差し替える
# ・slug は学校名で引く(並びが変わっても別の学校へ飛ばない)
# ・旧URL /mba/#s-N は、公開時(2026-12)の並び OLD で学校ページへ転送(以後この表は変えない)
# ・戻ったとき絞り込みと位置を復元(sessionStorage・30分・try/catch。bfcache=pageshow はそのまま)
OLD = ['nucb','kbs','hub','wbs','kyoto','kobe','globis','abs','tsukuba','tmu','meiji','ritsumeikan','hosei','chuo','rikkyo','doshisha','kwansei','mpd','bbt','sbi','kaishi','kit',
       'globis-tanka','nucb-tanka','hosei-manager','kwansei-recurrent','chuo-tanka','bbt-opencollege','kbs-seminar','nikkei-bs','keio-mcc']
SLMAP = {s['n']: s['slug'] for s in S}
def rep1(h, a, b):
    assert h.count(a) == 1, ('差し替え先が見つからない/複数', a[:60]); return h.replace(a, b, 1)
h = rep1(h, "S.forEach(s=>{if(UQ[s.n])s.uq=UQ[s.n];});",
         "S.forEach(s=>{if(UQ[s.n])s.uq=UQ[s.n];});\nconst SLM=" + json.dumps(SLMAP, ensure_ascii=False) + ";S.forEach(s=>{s.slug=SLM[s.n]||''});")
h = rep1(h, '<a class="sn" href="#s-${S.indexOf(s)}">', '<a class="sn" href="${s.slug?`/' + DIR + '/s/${s.slug}.html`:`#s-${S.indexOf(s)}`}">')
h = rep1(h, "function route(){const m=location.hash.match(/^#s-(\\d+)$/);if(m)detail(+m[1]);else close_();}",
         "const OLD=" + json.dumps(OLD) + ";\nfunction route(){const m=location.hash.match(/^#s-(\\d+)$/);if(m&&OLD[+m[1]]){location.replace('/" + DIR + "/s/'+OLD[+m[1]]+'.html');return}if(m)detail(+m[1]);else close_();}")
FS = "['f-sp','f-area','f-tanka','f-fmt','f-cost','f-kyufu','f-sort']"
h = rep1(h, "addEventListener('hashchange',route);route();",
         "addEventListener('hashchange',route);route();\n"
         "{const K_='mba-list',ids=" + FS + ";"
         "document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a.sn');if(!a||a.getAttribute('href').startsWith('#'))return;"
         "try{sessionStorage.setItem(K_,JSON.stringify({t:Date.now(),y:scrollY,f:ids.map(i=>$(i).value)}))}catch(_){}});"
         "let st=null;try{st=JSON.parse(sessionStorage.getItem(K_)||'null');sessionStorage.removeItem(K_)}catch(_){}"
         "if(st&&Date.now()-st.t<18e5&&!location.hash.startsWith('#s-')){ids.forEach((i,k)=>{const o=$(i);if(o&&st.f[k]!=null&&[...o.options].some(x=>x.value===st.f[k]))o.value=st.f[k]});draw();"
         "if('scrollRestoration' in history)history.scrollRestoration='manual';requestAnimationFrame(()=>scrollTo(0,st.y))}"
         "addEventListener('pageshow',e=>{if(e.persisted)try{sessionStorage.removeItem(K_)}catch(_){}});}")
# 検索エンジン向け:学校別・地域別ページへの普通のリンク(JSなしでも読める)
idx = ('<section class="wrap" id="schools" style="padding:10px 16px 30px"><h2 style="font-size:clamp(22px,3.2vw,30px)">学校別・地域別のページ</h2>'
       '<p class="note">各校の学費・入試・コース・講師を1ページにまとめています。</p><h3 style="margin:14px 0 8px;font-size:17px">条件から探す</h3><ul class="links">' + ANGLE_LINKS + f'<li><a href="/{DIR}/c/">条件の一覧</a></li></ul>' + '<h3 style="margin:14px 0 8px;font-size:17px">地域から探す</h3><ul class="links">'
       + ''.join(f'<li><a href="/{DIR}/area/{v}.html">{e(k)}</a></li>' for k, v in AREA.items() if any(k in s['ar'] for s in S))
       + '</ul><h3 style="margin:14px 0 8px;font-size:17px">MBA(大学院)</h3><ul class="links">' + ''.join(f'<li><a href="/{DIR}/s/{s["slug"]}.html">{e(s["n"])}</a></li>' for s in S if s['t']=='MBA')
       + '</ul><h3 style="margin:14px 0 8px;font-size:17px">単科・短期講座</h3><ul class="links">' + ''.join(f'<li><a href="/{DIR}/s/{s["slug"]}.html">{e(s["n"])}</a></li>' for s in S if s['t']!='MBA')
       + f'</ul><p class="src" style="margin-top:10px">最終更新:{UPD}</p></section>\n')
h = h.replace('<style>\n#prep{', idx + '<style>\n.links{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}.links a{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:6px 12px;text-decoration:none;color:var(--ink);font-size:14px}.links a:hover{border-color:var(--acc);color:var(--acc)}\n#prep{', 1)
assert 'id="schools"' in h and 'claude:' not in h
(OUT/'index.html').write_text(h, encoding='utf-8')

# ---- sitemap ----
sm = (ROOT/'sitemap.xml').read_text(encoding='utf-8')
sm = re.sub(rf'<url><loc>https://bizorder\.jp/{DIR}/[^<]*</loc><lastmod>[^<]*</lastmod></url>\n', '', sm)
urls = [BASE, BASE+'c/'] + [f'{BASE}c/{m[0]}.html' for m in made] + [f'{BASE}area/{v}.html' for k, v in AREA.items() if any(k in s['ar'] for s in S)] + [f'{BASE}s/{s["slug"]}.html' for s in S]
sm = sm.replace('</urlset>', ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>')
(ROOT/'sitemap.xml').write_text(sm, encoding='utf-8')
print('ok', len(S), 'schools', len(urls), 'urls')
