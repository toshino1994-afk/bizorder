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
        return '<div class="fl">'+'<i>↓</i>'.join(f'<span{" class=\"last\"" if i==len(d)-1 else ""}>{E(s)}</span>' for i,s in enumerate(d))+'</div>'
    if t=='relation':
        a,l,b=d;return f'<div class="fl"><span>{E(a)}</span><i>↓ {E(l)}</i><span class="last">{E(b)}</span></div>'
    return svg(t,d)
CSSX2='.num .nv{font-size:17px;font-weight:700;color:#1a2238;margin:4px 0 2px;line-height:1.6}.num .ns{font-size:12px;color:#4a5670;margin:0 0 10px}.num .ns a{color:inherit}.lg{font-size:13px;color:#4a5670;text-align:center;margin:6px 0 0}.fl{display:flex;flex-direction:column;align-items:center;gap:4px}.fl span{border:1.5px solid #24365e;border-radius:10px;padding:6px 10px;width:min(100%,280px);box-sizing:border-box;text-align:center;font-size:15px;color:#24365e;background:#fff}.fl span.last{background:#24365e;color:#fff;font-weight:700}.fl i{font-style:normal;color:#8f2a2a;font-weight:700;font-size:14px;line-height:1.2}.sub{font-size:15px;font-weight:700;color:#24365e;margin:4px 0 8px}'

# ---- 関係の全体像(用語ごとの関係図。tools/kw_rel.txt: j|hub/ring|ノード,...|a>b:ラベル;...)
import math
REL={}
if os.path.exists('tools/kw_rel.txt'):
    for ln in open('tools/kw_rel.txt',encoding='utf8'):
        ln=ln.strip()
        if ln.count('|')<3:continue
        j_,lay,ns,es=ln.split('|',3);ed=[]
        for x in es.split(';'):
            m=re.match(r'(\d+)>(\d+):(.*)',x.strip())
            if m:ed.append((int(m[1]),int(m[2]),m[3]))
        REL[int(j_)]=(lay,ns.split(','),ed)
def _ncol(n,i,lay):
    if lay=='hub' and i==0:return ('#24365e','#24365e','#fff')
    for ks,c in((('家計','消費者','働く','個人','住民','患者','高齢','子','利用者','社員','従業員','パート','学生'),('#e7f6ec','#2f7d4a','#1e5a36')),(('政府','国','省','庁','日銀','自治体','国会','内閣','議','委員会','与党','野党','首相','財務','公取'),('#efeafc','#5b45a8','#3a2a7a')),(('市場','投資家','株主','銀行','証券','保険','金融','為替'),('#fbf3dc','#a6761d','#6b4a0e')),(('海外','米','中国','欧州','産油','新興','各国','外国','相手国','ロシア','台湾','中東'),('#eef0f3','#6b7280','#374151'))):
        if any(k in n for k in ks):return c
    return ('#e8f1fb','#1f5fa8','#163f70')
def rel_svg(name,lay,ns,ed):
    W_,H_=360,330;cx,cy=180,165;k=len(ns);P=[]
    def ring(m,start):
        off=-90 if m%2 else -90+180/m
        return [(cx+126*math.cos(math.radians(off+360*i/m)),cy+132*math.sin(math.radians(off+360*i/m))) for i in range(m)]
    if lay=='hub':P=[(cx,cy)]+ring(k-1,0)
    else:P=ring(k,0)
    P=[(min(max(x,56),304),min(max(y,28),302)) for x,y in P]
    hw,hh=54,24;o=[];lab=[]
    pairs={(a,b) for a,b,_ in ed}
    for a,b,l in ed:
        if a>=k or b>=k:continue
        (x1,y1),(x2,y2)=P[a],P[b];dx,dy=x2-x1,y2-y1;L=math.hypot(dx,dy) or 1
        nx,ny=-dy/L,dx/L;sh=8 if (b,a) in pairs else 0
        x1+=nx*sh;y1+=ny*sh;x2+=nx*sh;y2+=ny*sh
        t=min(hw/abs(dx) if dx else 9,hh/abs(dy) if dy else 9)+0.03
        sx,sy,ex,ey=x1+dx*t,y1+dy*t,x2-dx*t,y2-dy*t
        o.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="#8f2a2a" stroke-width="1.6" marker-end="url(#ra)"/>')
        f_=0.5 if not sh else 0.38;mx,my=sx+(ex-sx)*f_+nx*sh*1.2,sy+(ey-sy)*f_+ny*sh*1.2;w=len(l)*11+8
        lab.append(f'<rect x="{mx-w/2:.0f}" y="{my-9:.0f}" width="{w:.0f}" height="18" rx="4" fill="#fff" fill-opacity=".95"/><text x="{mx:.0f}" y="{my+4:.0f}" font-size="11" fill="#8f2a2a" text-anchor="middle">{E(l)}</text>')
    for i,(n,(x,y)) in enumerate(zip(ns,P)):
        bg,st,tc=_ncol(n,i,lay);ls=[n[q:q+7] for q in range(0,len(n),7)][:2]
        o.append(f'<rect x="{x-hw:.0f}" y="{y-hh:.0f}" width="{2*hw}" height="{2*hh}" rx="10" fill="{bg}" stroke="{st}" stroke-width="1.5"/>')
        for q,l2 in enumerate(ls):o.append(f'<text x="{x:.0f}" y="{y+5+(q-(len(ls)-1)/2)*16:.0f}" font-size="13.5" font-weight="700" fill="{tc}" text-anchor="middle">{E(l2)}</text>')
    return f'<svg viewBox="0 0 {W_} {H_}" width="100%" role="img" aria-label="{E(name)}の関係図" style="max-width:560px;display:block;margin:0 auto"><defs><marker id="ra" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#8f2a2a"/></marker></defs>'+''.join(o)+''.join(lab)+'</svg>'
import kw_fig
FIG=kw_fig.load()
NUM={}
if os.path.exists('tools/kw_num.txt'):
    for _l in open('tools/kw_num.txt',encoding='utf8'):
        _f=_l.rstrip('\n').split('|',2)
        if len(_f)==3 and _f[0].strip().isdigit() and _f[1].strip() not in ('','-'):
            _src,_,_url=_f[2].partition('@');NUM.setdefault(int(_f[0]),[]).append((_f[1].strip(),_src.strip(),_url.strip()))
def numbox(j):
    it=NUM.get(j)
    if not it:return ''
    h='<h2>数字で見る</h2><div class="box num">'
    for t,src,url in it:
        s_=f'<a href="{E(url)}" target="_blank" rel="noopener">{E(src)}</a>' if url.startswith(('https://','http://')) else E(src)
        h+=f'<p class="nv">{E(t)}</p><p class="ns">出典:{s_}</p>'
    return h+'</div>\n'
NOFIG={int(l.split()[0]) for l in open('tools/kw_nofig.txt',encoding='utf8') if l.strip() and not l.startswith('#')}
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
# 検索で6〜11位の10語だけ、題・説明文・最初の答えを差しかえる(12/17 タカさんOK・案1)。tools/kw_seo.json: {j:{t:題,d:説明文,a:答え}}
SEO=json.load(open('tools/kw_seo.json',encoding='utf8')) if os.path.exists('tools/kw_seo.json') else {}
# 検索に出さない語(tools/kw_noindex.txt。サイト内からは読める)
NOIDX={int(l.split()[0]) for l in open('tools/kw_noindex.txt',encoding='utf8') if l.strip() and not l.startswith('#')} if os.path.exists('tools/kw_noindex.txt') else set()
for w in W:
    j=w['j'];t=KW[j];name=t['n'];p=f'/kw/{j}.html'
    seen=set();ra=[]
    for a in rel_articles(t['k'],12):
        if a[3] in seen:continue
        seen.add(a[3]);ra.append(a)
    ra=ra[:3]
    title=f'{name}とは?'+('' if j in NOFIG else '図でわかる')+'意味・仕事への影響・確認クイズ | BizOrder'
    desc=f'{name}とは、{t["m"]}。'+('' if j in NOFIG else '図解・')+'身近な例・業界別の影響・クイズ付きでやさしく解説します。'
    so=SEO.get(str(j))
    if so: title=so['t']+' | BizOrder';desc=so['d']
    h=head(title,desc,p).replace('</style>',CSSX+CSSX2+'</style>',1)
    if j in NOIDX: h=h.replace('<meta name="description"','<meta name="robots" content="noindex,follow"><meta name="description"',1)
    h+=f'<a class="top" href="../">← BizOrder トップへ</a> ・ <a href="index.html">ニュース用語一覧</a>\n<p><span class="cat">{E(t["c"])}</span></p><h1>{E(name)}とは</h1>\n'
    h+=f'<h2>ひとことで</h2><div class="box"><p><b>{E(w["one"])}</b></p><p>{E(so["a"] if so else t["m"]+"。")}</p></div>\n'
    h+=numbox(j)
    rows=IMP.get(j)
    nf=j in NOFIG
    if not nf: h+='<h2>図で見る</h2>'
    fg=None if nf else FIG.get(j)
    if nf: pass
    elif fg: h+=f'<div class="box">{kw_fig.render(fg[0],fg[1],fg[2],name,fg[4] if len(fg)>4 else "")}</div>\n'
    elif j in REL: h+=f'<div class="box"><p class="sub">関係の全体像</p>{rel_svg(name,*REL[j])}</div>\n'
    elif rows: h+=f'<div class="box"><p class="sub">だれにどう効く?</p>{impact_svg(name,rows)}{legend(rows)}</div>\n'
    if not nf and (not fg or fg[0] not in('flow','timeline','cycle','funnel')): h+=f'<div class="box" style="margin-top:12px"><p class="sub">しくみの流れ</p>{flow(w["t"],w["d"])}</div>\n'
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
