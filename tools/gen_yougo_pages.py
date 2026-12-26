#!/usr/bin/env python3
"""BizOrder用語図解(/yougo/)の500語を 1語1ページ(/yougo/t/{id}.html)で書き出す。
使い方(リポジトリ直下): python3 tools/gen_yougo_pages.py   (何度実行しても同じ結果)
- 元データ: yougo/terms.json(基本)+ yougo/detail.json(くわしい中身・本の広告)
- 作り: /kw/ と同じ head()/FOOT を gen_pages.py から借りる。今の /yougo/ の画面は変えない
- 本の広告は1ページ1枠(その語の bk があればその本、なければ分野の本)
- sitemap.xml へ /yougo/t/{id}.html を追記(既存の /yougo/t/ 行は消してから入れ直す)
- 毎日の gen_pages.py も sitemap.xml を作り直すときに yougo/t/ のファイルを数えて入れる(翌朝に消えないように。2026-12-18 カルロス点検の必須)。lastmod は両方とも YG_LM"""
import os,sys,json,html,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
E=html.escape
YG_LM='2026-12-19'  # gen_pages.py の YG_LM と同じ日付にする(中身を直したら両方を進める)
_gp=open('tools/gen_pages.py',encoding='utf8').read()
assert '# ---- 用語ページ' in _gp, 'gen_pages.py に目印「# ---- 用語ページ」がない'
src=_gp.split('# ---- 用語ページ')[0]
src=src.replace('if len(sys.argv)>1:','if False:')
g={'__file__':os.path.abspath('tools/gen_pages.py')};exec(compile(src,'gp','exec'),g)
head=g['head'];FOOT=g['FOOT'];BASE=g['BASE']
T=json.load(open('yougo/terms.json',encoding='utf8'))
D=json.load(open('yougo/detail.json',encoding='utf8'))
DT,BK,BC=D['t'],D['b'],D['c']
NM={t['id']:t['name'] for t in T}
EXTRA='.qz{border:1px solid #e5e7eb;border-radius:14px;padding:12px 16px;margin:12px 0}.qz b{display:block;margin-bottom:6px}.qz button{display:block;width:100%;text-align:left;font:inherit;font-size:16px;padding:10px 12px;margin:6px 0;border:1px solid #cbd2e0;border-radius:10px;background:#fff}.qz button.ok{background:#e7f6ec;border-color:#2f7d4a}.qz button.ng{background:#fdecec;border-color:#b4232a}.qz .rs{font-size:14px;color:#4a5670;margin:6px 0 0}.adc{display:flex;gap:10px;align-items:center;text-decoration:none;color:inherit;border:1px solid #e5e7eb;border-radius:12px;padding:12px 14px;margin:10px 0}.adc b{display:block;color:#24365e}.adc small{color:#6b7280}.adc .go{margin-left:auto;color:#24365e;font-weight:700}'
JS='<script>document.querySelectorAll(".qz").forEach(function(q){var a=+q.dataset.a;q.querySelectorAll("button").forEach(function(b,i){b.onclick=function(){if(q.dataset.done)return;q.dataset.done=1;b.classList.add(i===a?"ok":"ng");q.querySelectorAll("button")[a].classList.add("ok");q.querySelector(".rs").hidden=false}})})</script>'
def book(t):
    b=BK.get(t)
    if not b:return ''
    return f'<a class="adc" href="{E(b[2])}" target="_blank" rel="nofollow sponsored noopener" data-ad="{E(b[0])}" data-place="yougo_page"><span class="pr">PR</span><span><b>『{E(b[0])}』</b><small>{E(b[1])}|楽天ブックスで見る</small></span><span class="go">見る ›</span></a>'
def quiz(qs):
    h=''
    for qi,(q,ch,a,ex) in enumerate(qs):
        h+=f'<div class="qz" data-a="{a}"><b>Q{qi+1}. {E(q)}</b>'+''.join(f'<button type="button">{E(c)}</button>' for c in ch)+f'<p class="rs" hidden>{E(ex)}</p></div>'
    return h
os.makedirs('yougo/t',exist_ok=True)
for t in T:
    i=t['id'];d=DT.get(str(i),{});name=t['name'];p=f'/yougo/t/{i}.html'
    title=f'{name}とは?意味・例・確認クイズ | BizOrder用語図解'
    desc=f'{name}とは、{t["one"]}。身近な例・よくある誤解・確認クイズ付きでやさしく解説します。'
    h=head(title,desc,p).replace('</style>',EXTRA+'</style>',1)
    h+=f'<a class="top" href="/yougo/">← BizOrder用語図解 トップへ</a>\n<p><span class="cat">{E(t["cat"])}</span></p><h1>{E(name)}とは</h1>\n'
    h+=f'<div class="one">{E(t["one"])}</div>\n'
    ps=d.get('d') or [t.get('e','')]
    h+='<h2>くわしく</h2><div class="box">'+''.join(f'<p>{E(x)}</p>' for x in ps if x)+'</div>\n'
    if d.get('fs'):h+=f'<h2>図で見る</h2><div class="box">{d["fs"]}'+(f'<p class="sub">{E(d["g"])}</p>' if d.get('g') else '')+'</div>\n'  # fs は自作SVG(detail.json内)
    if d.get('st'):h+='<h2>進め方</h2><div class="box"><ol>'+''.join(f'<li>{E(x)}</li>' for x in d['st'])+'</ol></div>\n'
    if d.get('ex'):h+='<h2>身近な例</h2>'+''.join(f'<div class="ex"><b>{E(a)}</b>{E(b)}</div>' for a,b in d['ex'])+'\n'
    if d.get('ms'):h+='<h2>よくある誤解・つまずき</h2><div class="box"><ul>'+''.join(f'<li>{E(x)}</li>' for x in d['ms'])+'</ul></div>\n'
    if d.get('w') or d.get('nw'):h+='<h2>使う場面</h2><div class="box"><ul>'+(f'<li><b>向く</b>:{E(d["w"])}</li>' if d.get('w') else '')+(f'<li><b>向かない</b>:{E(d["nw"])}</li>' if d.get('nw') else '')+'</ul></div>\n'
    if t.get('q'):h+='<h2>確認クイズ</h2>'+quiz(t['q'])+'\n'
    bk=(d.get('bk') or [None])[0] or BC.get(t['cat'])
    ad=book(bk) if bk else ''
    if ad:h+='<div class="aff" data-place="yougo_page">'+ad+'</div>\n'  # 本が見つからないときは枠ごと出さない
    rel=[r for r in t.get('rel',[]) if r in NM and r!=i][:5]
    if rel:h+='<h2>つながる用語</h2><div class="rel">'+''.join(f'<a href="/yougo/t/{r}.html">{E(NM[r])}</a>' for r in rel)+'</div>\n'
    h+=FOOT.replace('</body>',JS+'</body>')
    open(f'yougo/t/{i}.html','w',encoding='utf8').write(h)
# sitemap(入れ直し)
s=open('sitemap.xml',encoding='utf8').read()
s=re.sub(r'<url><loc>'+re.escape(BASE)+r'/yougo/t/\d+\.html</loc>.*?</url>\n?','',s)
add=''.join(f'<url><loc>{BASE}/yougo/t/{t["id"]}.html</loc><lastmod>{YG_LM}</lastmod></url>\n' for t in sorted(T,key=lambda t:t['id']))
s=s.replace('</urlset>',add+'</urlset>')
open('sitemap.xml','w',encoding='utf8').write(s)
print('yougo pages',len(T))
