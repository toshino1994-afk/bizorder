#!/usr/bin/env python3
"""用語ページ新構成(237行・12/13)。gen_pages.py のあとに実行: python3 tools/gen_kw_v2.py
tools/kw_v2_data.py の W にある語だけ kw/<j>.html を新構成で上書き(冪等)。
構成:①ひとこと②図解(SVG自動生成:chain/updown/relation/timeline)③身近な例④仕事への影響⑤よくある誤解⑥ニュースでの使われ方⑦確認クイズ3問⑧次に読む"""
import os,sys,json,html,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path.insert(0,'tools')
from kw_v2_data import W
E=html.escape
src=open('tools/gen_pages.py',encoding='utf8').read().split('# ---- 用語ページ')[0]
src=src.replace('if len(sys.argv)>1:','if False:')
g={'__file__':os.path.abspath('tools/gen_pages.py')};exec(compile(src,'gp','exec'),g)
KW=g['KW'];head=g['head'];FOOT=g['FOOT'];rel_articles=g['rel_articles'];art=g['art']
NM={t['n']:i for i,t in enumerate(KW)}
NAVY='#24365e';RED='#8f2a2a'
def box(x,y,w,h,s,fill='#fff',stroke=NAVY,col=NAVY,bold=False):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/><text x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle" font-size="15" fill="{col}"{" font-weight=\"700\"" if bold else ""}>{E(s)}</text>'
def arrow(x,y1,y2):
    return f'<path d="M{x} {y1}V{y2-6}" stroke="{RED}" stroke-width="2"/><path d="M{x-6} {y2-9}L{x} {y2}L{x+6} {y2-9}Z" fill="{RED}"/>'
def svg(t,d):
    W_=340;o=[]
    if t in('chain','timeline'):
        n=len(d);h=n*44+(n-1)*22+4;y=2
        for i,s in enumerate(d):
            last=i==n-1
            o.append(box(20,y,300,44,(f'{i+1}. ' if t=='timeline' else '')+s,fill=NAVY if last else '#fff',col='#fff' if last else NAVY,bold=last))
            if not last:o.append(arrow(170,y+44,y+66))
            y+=66
        H=h
    elif t=='updown':
        a,ai,b,bi=d;rows=max(len(ai),len(bi));H=40+rows*56+4
        o.append(box(6,2,160,36,a,fill=NAVY,col='#fff',bold=True));o.append(box(174,2,160,36,b,fill=RED,stroke=RED,col='#fff',bold=True))
        for i,s in enumerate(ai):o.append(box(6,46+i*56,160,48,s))
        for i,s in enumerate(bi):o.append(box(174,46+i*56,160,48,s,stroke=RED,col=RED))
    else:
        a,l,b=d;H=44*3+2*50+4
        o.append(box(20,2,300,44,a,fill=NAVY,col='#fff',bold=True));o.append(arrow(170,46,96))
        o.append(f'<text x="182" y="76" font-size="14" fill="{RED}">{E(l)}</text>')
        o.append(box(20,96,300,44,b))
        H=144
    return f'<svg viewBox="0 0 {W_} {H}" width="100%" role="img" aria-label="図解" style="max-width:420px;display:block;margin:0 auto">'+''.join(o)+'</svg>'

# ---- だれにどう効く?(多面的な影響マップ。tools/kw_impact.txt: j|主体:+/-/~:説明;...)
IMP={}
if os.path.exists('tools/kw_impact.txt'):
    for ln in open('tools/kw_impact.txt',encoding='utf8'):
        ln=ln.strip()
        if not ln or '|' not in ln:continue
        j_,r=ln.split('|',1);IMP[int(j_)]=[x.split(':',2) for x in r.split(';') if x.count(':')>=2][:4]
DIR={'+':('▲','#b4232a','#fdecec','プラス・増える'),'-':('▼','#1f5fa8','#e8f1fb','マイナス・減る'),'~':('◆','#6b5b16','#fbf5df','変化・両面')}
def _wrap(t,n):
    return [t[i:i+n] for i in range(0,len(t),n)][:3]
def impact_svg(name,rows):
    W_=340;cw=158;ch=92;o=[]
    pos=[(4,4),(178,4),(4,154),(178,154)]
    cx,cy=170,123
    for (x,y) in pos:
        ex=x+cw/2;ey=y+ch if y<100 else y
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{ex}" y2="{ey}" stroke="#9aa3b5" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for (x,y),(who,d,txt) in zip(pos,rows):
        sym,col,bg,_=DIR.get(d,DIR['~'])
        o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        o.append(f'<text x="{x+10}" y="{y+20}" font-size="14" font-weight="700" fill="{col}">{sym} {E(who)}</text>')
        for i,l in enumerate(_wrap(txt,10)):
            o.append(f'<text x="{x+10}" y="{y+42+i*18}" font-size="13.5" fill="#1a2238">{E(l)}</text>')
    nm=name if len(name)<=9 else name[:8]+'…'
    o.append(f'<rect x="{cx-70}" y="{cy-17}" width="140" height="34" rx="17" fill="#24365e"/><text x="{cx}" y="{cy+5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{E(nm)}</text>')
    return f'<svg viewBox="0 0 {W_} 250" width="100%" role="img" aria-label="{E(name)}がだれにどう影響するかの図" style="max-width:520px;display:block;margin:0 auto">'+''.join(o)+'</svg>'
def legend(rows):
    used=[d for _,d,_ in rows]
    return '<p class="lg">'+'　'.join(f'<span style="color:{DIR[k][1]}">{DIR[k][0]}</span>{DIR[k][3]}' for k in ('+','-','~') if k in used)+'</p>'
def flow(t,d):
    if t in('chain','timeline'):
        return '<div class="fl">'+'<i>→</i>'.join(f'<span{" class=\"last\"" if i==len(d)-1 else ""}>{E(s)}</span>' for i,s in enumerate(d))+'</div>'
    if t=='relation':
        a,l,b=d;return f'<div class="fl"><span>{E(a)}</span><i>→ {E(l)} →</i><span class="last">{E(b)}</span></div>'
    return svg(t,d)
CSSX2='.lg{font-size:13px;color:#4a5670;text-align:center;margin:6px 0 0}.fl{display:flex;flex-wrap:wrap;align-items:center;gap:6px;justify-content:center}.fl span{border:1.5px solid #24365e;border-radius:10px;padding:6px 10px;font-size:15px;color:#24365e;background:#fff}.fl span.last{background:#24365e;color:#fff;font-weight:700}.fl i{font-style:normal;color:#8f2a2a;font-weight:700;font-size:14px}.sub{font-size:15px;font-weight:700;color:#24365e;margin:4px 0 8px}'
def quiz(j,qs):
    h='';
    for qi,(q,ch,a,ex) in enumerate(qs):
        k=(j+qi)%3;order=list(range(3));order=order[k:]+order[:k]  # 正解位置をずらす
        h+=f'<div class="qz" data-a="{order.index(a)}"><b>Q{qi+1}. {E(q)}</b>'
        for pos,ci in enumerate(order):h+=f'<button type="button" data-i="{pos}">{E(ch[ci])}</button>'
        h+=f'<p class="rs" hidden>{E(ex)}</p></div>'
    return h
CSSX='.qz{border:1px solid #e5e7eb;border-radius:14px;padding:12px 16px;margin:12px 0}.qz b{display:block;margin-bottom:6px}.qz button{display:block;width:100%;text-align:left;font:inherit;font-size:16px;padding:10px 12px;margin:6px 0;border:1px solid #24365e;border-radius:10px;background:#fff;color:#24365e;cursor:pointer}.qz button.ok{background:#e7f3ea;border-color:#2f7d4a}.qz button.ng{background:#fbeaea;border-color:#8f2a2a}.rs{font-size:15px;color:#374151;margin:6px 0 0}'
JS='<script>document.querySelectorAll(".qz").forEach(function(q){var a=+q.dataset.a;q.querySelectorAll("button").forEach(function(b){b.onclick=function(){if(q.dataset.done)return;q.dataset.done=1;q.querySelectorAll("button").forEach(function(x,i){if(i==a)x.className="ok"});if(+b.dataset.i!=a)b.className="ng";q.querySelector(".rs").hidden=false}})})</script>'
for w in W:
    j=w['j'];t=KW[j];name=t['n'];p=f'/kw/{j}.html'
    seen=set();ra=[]
    for a in rel_articles(t['k'],12):
        if a[3] in seen:continue
        seen.add(a[3]);ra.append(a)
    ra=ra[:3]
    title=f'{name}とは?図でわかる意味・仕事への影響・確認クイズ | BizOrder'
    desc=f'{name}とは、{t["m"]}。図解・身近な例・業界別の影響・クイズ付きでやさしく解説します。'
    h=head(title,desc,p).replace('</style>',CSSX+CSSX2+'</style>',1)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">ニュース用語一覧</a>\n<p><span class="cat">{E(t["c"])}</span></p><h1>{E(name)}とは</h1>\n'
    h+=f'<h2>ひとことで</h2><div class="box"><p><b>{E(w["one"])}</b></p><p>{E(t["m"])}。</p></div>\n'
    rows=IMP.get(j)
    h+='<h2>図で見る</h2>'
    if rows: h+=f'<div class="box"><p class="sub">だれにどう効く?</p>{impact_svg(name,rows)}{legend(rows)}</div>\n'
    h+=f'<div class="box" style="margin-top:12px"><p class="sub">しくみの流れ</p>{flow(w["t"],w["d"])}</div>\n'
    h+=f'<h2>身近な例</h2><div class="box"><p>{E(w["ex"])}</p></div>\n'
    h+='<h2>仕事への影響</h2><div class="box"><ul>'+''.join(f'<li><b>{E(a)}</b>:{E(b)}</li>' for a,b in w['imp'])+'</ul></div>\n'
    h+=f'<h2>よくある誤解</h2><div class="box"><p>{E(w["mis"])}</p></div>\n'
    if ra:
        h+='<h2>ニュースでの使われ方</h2><p>'+E(f'ニュースでは、{name}は「{w["ctx"]}」場面で使われます。')+'</p>'+''.join(art(a) for a in ra)+'\n'
    h+='<h2>確認クイズ</h2>'+quiz(j,w['q'])+'\n'
    h+=f'<div class="aff" data-cat="{E(t["c"])}"></div>\n'
    nx=[(NM[n],n) for n in w['nx'] if n in NM]
    h+='<h2>次に読む用語</h2><div class="rel">'+''.join(f'<a href="{i}.html">{E(n)}</a>' for i,n in nx)+'</div>\n'
    h+=FOOT.replace('</body>',JS+'</body>')
    open(f'kw/{j}.html','w',encoding='utf8').write(h)
print('v2 pages',len(W))
