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
    S = pg.evaluate("__S.map(s=>({n:s.n,t:s.t,ar:s.ar,loc:s.loc,costT:s.costT,cost:s.cost,ky:s.ky,fmt:s.fmt,url:s.url,deg:s.deg,pg:(s.pg||[]).map(p=>p.n)}))")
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
            f'<section class="box"><h3>ほかのスクールと比べる</h3><ul class="links"><li><a href="/{DIR}/#list">31校の比較表を見る</a></li>{areas}</ul>'
            f'<h3 style="margin-top:14px">近くのスクール</h3><ul class="links">' + ''.join(f'<li><a href="/{DIR}/s/{t["slug"]}.html">{e(t["n"])}</a></li>' for t in same) + '</ul>'
            f'<p class="src" style="margin:10px 0 0">経営の言葉がわからないときは <a href="https://bizorder.jp/yougo/">ビジネス用語図解</a>(500語を図で解説)へ。</p></section></div></main>')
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
# 検索エンジン向け:学校別・地域別ページへの普通のリンク(JSなしでも読める)
idx = ('<section class="wrap" id="schools" style="padding:10px 0 30px"><h2 style="font-size:clamp(22px,3.2vw,30px)">学校別・地域別のページ</h2>'
       '<p class="note">各校の学費・入試・コース・講師を1ページにまとめています。</p><h3 style="margin:14px 0 8px;font-size:17px">地域から探す</h3><ul class="links">'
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
urls = [BASE] + [f'{BASE}area/{v}.html' for k, v in AREA.items() if any(k in s['ar'] for s in S)] + [f'{BASE}s/{s["slug"]}.html' for s in S]
sm = sm.replace('</urlset>', ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>')
(ROOT/'sitemap.xml').write_text(sm, encoding='utf-8')
print('ok', len(S), 'schools', len(urls), 'urls')
