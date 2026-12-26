# -*- coding: utf-8 -*-
"""用語ごとの図(型を選んで描く)。tools/kw_fig.txt: j|型|図の説明|中身
型: line bar pie waterfall funnel pyramid tree cycle seesaw matrix flow timeline gauge venn vs hub
数値を使う型(line bar pie waterfall)は「数値はイメージ」と表示する。"""
import html,math,os
E=html.escape
NAVY='#24365e';RED='#b4232a';BLUE='#1f5fa8';GOLD='#8a6d12';GRN='#2f7d4a';INK='#1a2238';SUB='#4a5670';LINE='#9aa3b5'
PAL=['#24365e','#c0563a','#2f7d4a','#c9a227','#6b4fa0','#3a8fb7']
W=340
def T(x,y,s,size=13,col=INK,w=400,anchor='start'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{col}" font-weight="{w}" text-anchor="{anchor}">{E(str(s))}</text>'
def wrap(s,n):
    s=str(s);n=max(1,n)
    if len(s)<=n:return [s]
    k=min(3,-(-len(s)//n));m=-(-len(s)//k);out=[];i=0
    while i<len(s) and len(out)<k:
        j=min(len(s),i+m)
        if j<len(s) and s[j] in ')」、。ー・' and j+1-i<=n:j+=1
        elif j<len(s) and s[j-1] in '(「' and j-1>i:j-=1
        out.append(s[i:j]);i=j
    if i<len(s):out[-1]+=s[i:]
    return out
def TW(x,y,s,n,size=13,col=INK,w=400,anchor='start',lh=17):
    return ''.join(T(x,y+i*lh,l,size,col,w,anchor) for i,l in enumerate(wrap(s,n)))
def tw(s,size):
    return sum(size*(0.6 if ord(c)<256 else 1.0) for c in str(s))
def split2(s):
    s=str(s);n=len(s)
    if n<2:return [s]
    best=None
    for i in range(1,n):
        a,b=s[:i],s[i:];sc=abs(len(a)-len(b))-(3 if s[i-1] in '・、。)」' or s[i] in '(「' else 0)
        if best is None or sc<best[0]:best=(sc,a,b)
    return [best[1],best[2]]
def FT(x,y,s,maxw,size=13,col=INK,w=400,anchor='middle',minsz=11,lh=None):
    """枠からはみ出さないように書く:縮める→それでも無理なら2行(yは1行のときのベースライン)"""
    s=str(s)
    if not s:return ''
    if anchor=='middle':
        L=min(tw(s,size),maxw);x=min(max(x,2+L/2),338-L/2)
    if tw(s,size)<=maxw:return T(x,y,s,size,col,w,anchor)
    z=size*maxw/tw(s,size)
    if z>=minsz:return T(x,y,s,int(z*10)/10,col,w,anchor)
    ls=split2(s);z=min(size,maxw/max(tw(l,1) for l in ls));z=max(int(z*10)/10,8);h=lh or z*1.15
    return ''.join(T(x,y-h/2+k*h,l,z,col,w,anchor) for k,l in enumerate(ls))
def TC(x,y,s,size=13,col=INK,w=400,lo=2,hi=338):
    L=tw(s,size);return T(min(max(x,lo+L/2),hi-L/2),y,s,size,col,w,'middle')
def TWC(x,y,s,n,size=13,col=INK,w=400,lh=17):
    return ''.join(TC(x,y+i*lh,l,size,col,w) for i,l in enumerate(wrap(s,n)))
def box(x,y,w,h,fill='#fff',stroke=NAVY,rx=10,sw=1.5):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def arr(x1,y1,x2,y2,col=RED,sw=2):
    a=math.atan2(y2-y1,x2-x1);L=8
    p1=(x2-L*math.cos(a-0.45),y2-L*math.sin(a-0.45));p2=(x2-L*math.cos(a+0.45),y2-L*math.sin(a+0.45))
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2-4*math.cos(a):.1f}" y2="{y2-4*math.sin(a):.1f}" stroke="{col}" stroke-width="{sw}"/><path d="M{x2:.1f} {y2:.1f}L{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}Z" fill="{col}"/>'
def _cls(c):
    return 'h' if 'ぁ'<=c<='ん' else 'k' if 'ァ'<=c<='ー' else 'j' if '一'<=c<='龥' or c=='々' else 'a' if c.isalnum() or c in '%.,〜~+-' else 'x'
def splitw(s):
    """2行に分ける。数字・カタカナ語・漢字の途中では切らず、ひらがなの後ろ(助詞の切れ目)を優先"""
    best=None
    for i in range(2,len(s)-1):
        a,b=_cls(s[i-1]),_cls(s[i]);d=abs(tw(s[:i],1)-tw(s[i:],1))
        pen=30 if s[i] in '、。)」・ー' or s[i-1] in '(「' else 12 if s[i] in 'をもはがのとるたれてばんっゃゅょ洋' else 0 if s[i-1] in '、。)」・ ' or s[i] in '(「' else 0 if s[i-1] in 'をはがにでのとやもへ' and b!='h' else 1 if s[i-1] in 'をはがにでの' else 4.5 if a=='h' and b!='h' else 12 if a==b=='a' or a==b=='k' else 5 if a==b else 7 if b=='h' else 3
        if best is None or d+pen<best[0]:best=(d+pen,i)
    return [s[:best[1]].rstrip(),s[best[1]:].lstrip()] if best else [s]
def bullets(items,maxw,size=12.5,minsz=11):
    """枠の中の項目を行に分ける。1つだけなら「・」なし。戻り値:[(行のリスト,文字サイズ)]"""
    ind=size if len(items)>1 else 0;out=[]
    for s in items:
        L=tw(s,size);w=maxw-ind
        if L<=w:out.append(([s],size))
        elif size*w/L>=minsz:out.append(([s],int(size*w/L*10)/10))
        else:
            ls=splitw(s);z=min(size,w/max(tw(l,1) for l in ls));out.append((ls,max(int(z*10)/10,8)))
    return out
def bh(rows):
    return sum(len(ls) for ls,_ in rows)*15+max(len(rows)-1,0)*6
def draw_bullets(cx,top,rows,size=12.5):
    """かたまりを枠の左右中央に置く。複数なら「・」の位置をそろえ、折り返しは字下げ。topは上端"""
    o=[];y=top+11.5;many=len(rows)>1
    x=cx-(max([tw(l,z) for ls,z in rows for l in ls]+[0])+size)/2
    for ls,z in rows:
        if many:o.append(T(x,y,'・',size,INK))
        for l in ls:
            o.append(T(x+size,y,l,z,INK) if many else T(cx,y,l,z,INK,400,'middle'));y+=15
        y+=6
    return o
def num(s):
    try:return float(s)
    except Exception:return 0.0
def kv(p):
    out=[]
    for x in p.split(';'):
        if ':' in x:a,b=x.split(':',1);out.append((a.strip(),b.strip()))
        elif x.strip():out.append((x.strip(),''))
    return out
# ---------- 型
def _nice(x):
    if x<=0:return 1
    e=10**math.floor(math.log10(x));f=x/e
    return (1 if f<=1 else 2 if f<=2 else 2.5 if f<=2.5 else 5 if f<=5 else 10)*e
def _fmt(v,step):
    if abs(v)<1e-9:v=0
    if step>=1 and abs(v-round(v))<1e-9:return f'{int(round(v)):,}'
    d=max(0,-math.floor(math.log10(step)+1e-9)) if step<1 else 1
    return f'{v:,.{d}f}'.rstrip('0').rstrip('.') if '.' in f'{v:.{d}f}' else f'{v:,.{d}f}'
def _vfmt(v):
    v=round(v,2)
    return f'{int(round(v)):,}' if abs(v-round(v))<1e-9 else f'{v:,}'
def f_line(p):
    """縦軸に目盛りの数値、1本線なら各点に値も出す"""
    parts=p.split(';');xs=parts[0].split(',');ser=[[num(v) for v in s.split(',')] for s in parts[1:] if s and not s.startswith('#')]
    note=[s[1:] for s in parts[1:] if s.startswith('#')]
    allv=[v for s in ser for v in s];lo=min(allv+[0]);hi=max(allv+[0])
    step=_nice(((hi-lo) or 1)/4);lo=math.floor(lo/step+1e-9)*step;hi=math.ceil(hi/step-1e-9)*step
    if hi<=lo:hi=lo+step
    nt=int(round((hi-lo)/step))
    x0,x1,y0,y1=48,322,18,170;o=[]
    Y=lambda v:y1-(v-lo)/(hi-lo)*(y1-y0)
    for k in range(nt+1):
        v=lo+step*k;yy=Y(v)
        o.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{SUB if abs(v)<1e-9 and lo<0 else "#e5e7eb"}"{" stroke-dasharray=\"3 3\"" if abs(v)<1e-9 and lo<0 else ""}/>')
        o.append(T(x0-6,yy+4,_fmt(v,step),11,SUB,400,'end'))
    n=len(xs)
    for si,s in enumerate(ser):
        pts=[(x0+(x1-x0)*i/max(n-1,1),Y(v)) for i,v in enumerate(s[:n])]
        o.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a,b in pts)}" fill="none" stroke="{PAL[si]}" stroke-width="3" stroke-linejoin="round"/>')
        for a,b in pts:o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3.5" fill="{PAL[si]}"/>')
        if len(ser)==1:
            for i,((a,b),v) in enumerate(zip(pts,s)):
                anc='start' if i==0 else 'end' if i==n-1 and n>1 else 'middle'
                ax=a+5 if anc=='start' else a-5 if anc=='end' else a
                o.append(T(ax,b+17 if v<0 else b-8,_vfmt(v),11.5,PAL[si],700,anc))
    for i,xl in enumerate(xs):o.append(TC(x0+(x1-x0)*i/max(n-1,1),188,xl,12,SUB))
    H=196
    for k,t in enumerate(note):o.append(TW(10,H+16+k*34,t,24,13,INK));H+=34
    return o,H+6,True
def f_bar(p):
    it=[x for x in kv(p) if not x[0].startswith('#')];nt=[x[0][1:] for x in kv(p) if x[0].startswith('#')];n=len(it);mx=max([num(v) for _,v in it]+[1]);o=[];bw=min(60,260/n-14);x0=40
    for i,(l,v) in enumerate(it):
        h=num(v)/mx*130;x=x0+i*(280/n)+(280/n-bw)/2
        o.append(f'<rect x="{x:.1f}" y="{160-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="4" fill="{PAL[i%len(PAL)]}"/>')
        o.append(T(x+bw/2,152-h,v,13,INK,700,'middle'));o.append(TW(x+bw/2,178,l,max(4,int(bw/12)+1),12,SUB,anchor='middle',lh=15))
    o.append(f'<line x1="30" y1="160" x2="330" y2="160" stroke="{SUB}"/>')
    H=214
    for t in nt:o.append(TW(10,H,t,24,13,INK));H+=36
    return o,H,True
def f_pie(p):
    it=[x for x in kv(p) if not x[0].startswith('#')];nt=[x[0][1:] for x in kv(p) if x[0].startswith('#')];tot=sum(num(v) for _,v in it) or 1;cx,cy,r=95,100,80;a=-math.pi/2;o=[]
    for i,(l,v) in enumerate(it):
        da=num(v)/tot*2*math.pi;b=a+da;lg=1 if da>math.pi else 0
        o.append(f'<path d="M{cx} {cy}L{cx+r*math.cos(a):.1f} {cy+r*math.sin(a):.1f}A{r} {r} 0 {lg} 1 {cx+r*math.cos(b):.1f} {cy+r*math.sin(b):.1f}Z" fill="{PAL[i%len(PAL)]}" stroke="#fff" stroke-width="2"/>');a=b
    for i,(l,v) in enumerate(it):
        y=30+i*30;o.append(f'<rect x="196" y="{y-11}" width="12" height="12" rx="2" fill="{PAL[i%len(PAL)]}"/>');o.append(TW(214,y,f'{l} {v}',9,13,INK,lh=15))
    H=204
    for t in nt:o.append(TW(10,H,t,24,13,INK));H+=36
    return o,(H if nt else 200),True
def f_waterfall(p):
    it=kv(p);o=[];run=0;bars=[]
    for l,v in it:
        if l.startswith('='):bars.append((l[1:],0,run,'t'))
        else:
            d=num(v)
            if not bars:bars.append((l,0,d,'s'));run=d
            else:bars.append((l,run,run+d,'u' if d>=0 else 'd'));run+=d
    hi=max([0]+[max(b[1],b[2]) for b in bars]);lo=min([0]+[min(b[1],b[2]) for b in bars]);sp=(hi-lo) or 1
    n=len(bars);bw=min(52,280/n-10);top0=22;y1=top0+135*hi/sp;yb=top0+135
    Y=lambda v:y1-v/sp*135
    for i,(l,a,b,k) in enumerate(bars):
        x=36+i*(290/n)+(290/n-bw)/2;top=Y(max(a,b));h=abs(b-a)/sp*135
        col={'s':NAVY,'t':NAVY,'u':GRN,'d':RED}[k]
        o.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(h,2):.1f}" rx="3" fill="{col}"/>')
        lab=_vfmt(round(b-a,1)) if k in 'ud' else _vfmt(round(b,1));lab=('+' if k=='u' else '')+lab
        ly=top-5 if b>=a and b>=0 else top+max(h,2)+14
        o.append(T(x+bw/2,ly,lab,12,col,700,'middle'));o.append(TWC(x+bw/2,yb+30,l,max(3,int((290/n-6)/12)),12,SUB,lh=14))
        if i<n-1:
            nx=36+(i+1)*(290/n)+(290/n-bw)/2;yy=Y(b)
            o.append(f'<line x1="{x+bw:.1f}" y1="{yy:.1f}" x2="{nx:.1f}" y2="{yy:.1f}" stroke="{LINE}" stroke-dasharray="3 2"/>')
    o.append(f'<line x1="30" y1="{y1:.1f}" x2="330" y2="{y1:.1f}" stroke="{SUB}"/>')
    return o,yb+58,True
def f_funnel(p):
    it=kv(p);n=len(it);o=[];h=34;g=6
    for i,(l,v) in enumerate(it):
        w1=300-i*(200/n);w2=300-(i+1)*(200/n);y=6+i*(h+g);c=PAL[0] if i<n-1 else RED
        x1=(W-w1)/2;x2=(W-w2)/2
        o.append(f'<path d="M{x1:.1f} {y}L{x1+w1:.1f} {y}L{x2+w2:.1f} {y+h}L{x2:.1f} {y+h}Z" fill="{c}" opacity="{1-i*0.12:.2f}"/>')
        mw=min(w1,w2)-16
        o.append(FT(W/2,y+15 if v else y+22,l,mw,14,'#fff',700,'middle',minsz=10.5,lh=13));
        if v:o.append(FT(W/2,y+29,v,mw,11.5,'#fff',400,minsz=9))
    return o,6+n*(h+g)+4,False
def f_pyramid(p):
    it=kv(p);n=len(it);o=[];H=n*44;top=8
    for i,(l,v) in enumerate(it):
        y=top+i*44;wt=40+i*(260/n);wb=40+(i+1)*(260/n)
        o.append(f'<path d="M{(W-wt)/2:.1f} {y}L{(W+wt)/2:.1f} {y}L{(W+wb)/2:.1f} {y+40}L{(W-wb)/2:.1f} {y+40}Z" fill="{PAL[i%len(PAL)]}"/>')
        mw=wt+(wb-wt)*0.3-10
        o.append(FT(W/2,y+18 if v else y+25,l,mw,13.5,'#fff',700,'middle',minsz=10,lh=13))
        if v:o.append(FT(W/2,y+34,v,wb-14,11.5,'#fff',400,minsz=9))
    return o,top+H+6,False
def f_tree(p):
    parts=[x for x in p.split(';') if x.strip()];root=parts[0];kids=[]
    for k in parts[1:]:
        a,_,b=k.partition('>');kids.append((a,[g for g in b.split(',') if g]))
    n=len(kids);o=[];cw=min(100,320/n-8)
    o.append(box(W/2-80,4,160,36,NAVY,NAVY));o.append(FT(W/2,27,root,150,14,'#fff',700,'middle'))
    maxg=max([len(g) for _,g in kids]+[0])
    for i,(k,gs) in enumerate(kids):
        cx=10+(320/n)*i+(320/n)/2
        o.append(f'<path d="M{W/2} 40V56H{cx:.1f}V70" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        o.append(box(cx-cw/2,70,cw,40,'#eef3ff',NAVY));o.append(TW(cx,86 if len(k)>int(cw/13) else 95,k,int(cw/13),12.5,NAVY,700,'middle',15))
        for gi,g in enumerate(gs):
            y=124+gi*34;o.append(f'<line x1="{cx:.1f}" y1="{110+gi*34 if gi==0 else y-6:.1f}" x2="{cx:.1f}" y2="{y:.1f}" stroke="{LINE}"/>')
            o.append(box(cx-cw/2,y,cw,28,'#fff',LINE,8,1));o.append(FT(cx,y+18,g,cw-8,12,INK,anchor='middle',minsz=9.5,lh=11))
    return o,124+maxg*34+6,False
def f_cycle(p):
    it=kv(p);n=len(it);cx,cy,R=170,118,82;o=[];bw,bh=124,44
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#e5e7eb" stroke-width="10"/>')
    pts=[(cx+R*math.cos(-math.pi/2+2*math.pi*i/n),cy+R*math.sin(-math.pi/2+2*math.pi*i/n)) for i in range(n)]
    def edge(x,y,tx,ty,g=5):
        dx,dy=tx-x,ty-y;k=min((bw/2+g)/abs(dx) if dx else 1e9,(bh/2+g)/abs(dy) if dy else 1e9)
        return x+dx*k,y+dy*k
    for i,((l,v),(x,y)) in enumerate(zip(it,pts)):
        o.append(box(x-bw/2,y-bh/2,bw,bh,'#fff' if i else '#eef3ff',NAVY));o.append(FT(x,y-3 if v else y+5,l,bw-10,13,NAVY,700,'middle',minsz=10.5 if v else 11,lh=13))
        if v:o.append(FT(x,y+13,v,bw-10,11,SUB,minsz=9))
    for i in range(n):
        (x1,y1),(x2,y2)=pts[i],pts[(i+1)%n]
        sx,sy=edge(x1,y1,x2,y2);ex,ey=edge(x2,y2,x1,y1)
        if math.hypot(ex-sx,ey-sy)>14:o.append(arr(sx,sy,ex,ey,RED))
    return o,cy+R+30,False
def f_seesaw(p):
    it=kv(p);(la,lb),(ra,rb)=it[0],it[1];o=[]
    o.append(f'<path d="M170 150L156 176H184Z" fill="{NAVY}"/>');o.append(f'<line x1="30" y1="138" x2="310" y2="162" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>')
    for x,t,items,col,bg,yb in((10,la,lb,BLUE,'#e8f1fb',4),(176,ra,rb,RED,'#fdecec',4)):
        rows=bullets([s for s in items.split(',') if s],138);h=38+bh(rows)
        o.append(box(x,yb,154,h,bg,col));o.append(FT(x+77,yb+22,t,144,14,col,700,'middle'))
        o+=draw_bullets(x+77,yb+30,rows)
    return o,186,False
def f_matrix(p):
    q=p.split(';');xa=q[0].split(',');ya=q[1].split(',');cells=q[2:6];o=[]
    x0,y0,s=44,6,140
    cols=['#eef3ff','#e7f6ec','#fdecec','#fbf5df']
    for i,c in enumerate(cells):
        cx=x0+(i%2)*s;cy=y0+(i//2)*s*0.62
        o.append(box(cx,cy,s-4,s*0.62-4,cols[i],LINE,8,1));o.append(TW(cx+(s-4)/2,cy+30,c,9,13,INK,700,'middle',17))
    o.append(T(x0+s,y0+s*1.24+16,f'← {xa[0]}　　{xa[1]} →',12,SUB,anchor='middle'))
    o.append(T(22,y0+20,'↑',13,SUB,anchor='middle'));o.append(TW(22,y0+38,ya[1],1,12,SUB,anchor='middle',lh=14))
    o.append(TW(22,y0+s*1.24-50,ya[0],1,12,SUB,anchor='middle',lh=14))
    return o,y0+s*1.24+26,False
def f_flow(p):
    """縦一列(上→下)。矢印の右に説明"""
    q=p.split(';');nodes=q[0::2];labs=q[1::2];n=len(nodes);o=[];bw=240;cx=W/2;x=cx-bw/2;y=4
    for i,nd in enumerate(nodes):
        end=i in(0,n-1);bh=36 if tw(nd,13)<=bw-16 else 44
        o.append(box(x,y,bw,bh,NAVY if end else '#eef3ff',NAVY))
        o.append(FT(cx,y+bh/2+5,nd,bw-16,13,'#fff' if end else NAVY,700,'middle',minsz=11,lh=15))
        y+=bh
        if i<n-1:
            lab=labs[i] if i<len(labs) else '';g=34 if lab else 24
            o.append(arr(cx,y+3,cx,y+g-3))
            if lab:o.append(FT(cx+10,y+g/2+4,lab,W-cx-14,11.5,RED,700,'start',minsz=9.5,lh=12))
            y+=g
    return o,y+4,False
def f_timeline(p):
    it=kv(p);n=len(it);o=[];x0,x1=24,316
    o.append(f'<line x1="{x0}" y1="60" x2="{x1}" y2="60" stroke="{NAVY}" stroke-width="3"/>');o.append(arr(x1-10,60,x1+8,60,NAVY,3))
    for i,(d,ev) in enumerate(it):
        x=x0+12+(x1-x0-40)*i/max(n-1,1);o.append(f'<circle cx="{x:.1f}" cy="60" r="7" fill="{RED if i==n-1 else NAVY}"/>')
        o.append(FT(x,44,d,(x1-x0-40)/max(n-1,1)-4 if n>1 else 120,12.5,NAVY,700,'middle',minsz=9.5));o.append(TWC(x,84,ev,max(4,int(290/n/12)),12,INK,lh=15))
    return o,140,False
def f_gauge(p):
    q=p.split(';');lo,hi=q[0],q[1];mk=q[2].split(':',1);zones=q[3].split(',') if len(q)>3 else[];o=[]
    o.append(f'<defs><linearGradient id="gg" x1="0" x2="1"><stop offset="0" stop-color="#cfe0f5"/><stop offset="1" stop-color="#f6c9c3"/></linearGradient></defs>')
    o.append(f'<rect x="20" y="50" width="300" height="26" rx="13" fill="url(#gg)" stroke="{LINE}"/>')
    pos=20+300*num(mk[0])/100;o.append(f'<path d="M{pos:.1f} 46L{pos-8:.1f} 32H{pos+8:.1f}Z" fill="{RED}"/>');o.append(f'<line x1="{pos:.1f}" y1="46" x2="{pos:.1f}" y2="80" stroke="{RED}" stroke-width="2.5"/>')
    o.append(T(pos,24,mk[1] if len(mk)>1 else '',13,RED,700,'middle'))
    o.append(T(20,98,lo,12.5,SUB));o.append(T(320,98,hi,12.5,SUB,anchor='end'))
    if len(zones)==2:o.append(TW(95,124,zones[0],12,12.5,BLUE,700,'middle'));o.append(TW(245,124,zones[1],12,12.5,RED,700,'middle'))
    return o,150,False
def f_venn(p):
    q=p.split(';');o=[]
    o.append(f'<circle cx="125" cy="90" r="78" fill="{NAVY}" fill-opacity=".15" stroke="{NAVY}" stroke-width="1.5"/>')
    o.append(f'<circle cx="215" cy="90" r="78" fill="{RED}" fill-opacity=".15" stroke="{RED}" stroke-width="1.5"/>')
    o.append(TW(88,85,q[0],5,13.5,NAVY,700,'middle',17));o.append(TW(252,85,q[1],5,13.5,RED,700,'middle',17));o.append(TW(170,85,q[2],4,12.5,INK,700,'middle',16))
    return o,178,False
def f_vs(p):
    it=kv(p)[:2];o=[];R=[bullets([s for s in items.split(',') if s],140) for _,items in it];mx=max(bh(r) for r in R);h=44+mx
    for k,((t,_),rows) in enumerate(zip(it,R)):
        x=6+k*172;col=[SUB,NAVY][k]
        o.append(box(x,4,156,h,['#f3f4f6','#eef3ff'][k],col));o.append(FT(x+78,26,t,146,14,col,700,'middle'))
        o+=draw_bullets(x+78,36+(mx-bh(rows))/2,rows)
    o.append(arr(163,4+h/2,177.5,4+h/2,RED,3))
    return o,h+8,False
def f_hub(p):
    q=p.split(';');center=q[0];rows=[x.split(':',2) for x in q[1:] if x.count(':')>=2][:4];o=[]
    D={'+':('▲',RED,'#fdecec'),'-':('▼',BLUE,'#e8f1fb'),'~':('◆',GOLD,'#fbf5df')}
    pos=[(4,4),(178,4),(4,154),(178,154)];cx,cy=170,123
    for (x,y) in pos[:len(rows)]:o.append(f'<line x1="{cx}" y1="{cy}" x2="{x+79}" y2="{y+92 if y<100 else y}" stroke="{LINE}" stroke-dasharray="4 3"/>')
    for (x,y),(who,d,txt) in zip(pos,rows):
        s,c,bg=D.get(d,D['~']);o.append(box(x,y,158,92,bg,c));o.append(FT(x+10,y+20,f'{s} {who}',140,14,c,700,'start'));o.append(TW(x+10,y+42,txt,10,13.5,INK,lh=18))
    o.append(f'<rect x="{cx-70}" y="{cy-17}" width="140" height="34" rx="17" fill="{NAVY}"/>');o.append(FT(cx,cy+5,center,128,14,'#fff',700,'middle',minsz=10,lh=13))
    return o,250,False
F={k[2:]:v for k,v in globals().items() if k.startswith('f_')}
EXNOTE='※しくみを説明するための例です(実際の値ではありません)'
def note(numeric,src=''):
    """出典があれば出典、なければ数値の図だけ「しくみの例」。戻り値:(文字, URL)"""
    if src:
        txt,_,url=src.partition('@');return ('出典:'+txt.strip(),url.strip())
    return (EXNOTE,'') if numeric else ('','')
def render(t,cap,p,name='',src=''):
    if t not in F:return ''
    try:o,H,numeric=F[t](p)
    except Exception as e:
        return ''
    svg=f'<svg viewBox="0 0 {W} {H:.0f}" width="100%" role="img" aria-label="{E(cap)}" style="max-width:520px;display:block;margin:0 auto">'+''.join(o)+'</svg>'
    txt,url=note(numeric,src)
    if url.startswith(('https://','http://')):nt=f'<p class="lg"><a href="{E(url)}" target="_blank" rel="noopener">{E(txt)}</a></p>'
    else:nt=f'<p class="lg">{E(txt)}</p>' if txt else ''
    return f'<p class="sub">{E(cap)}</p>{svg}'+nt
def load(path='tools/kw_fig.txt'):
    D={}
    if os.path.exists(path):
        for ln in open(path,encoding='utf8'):
            ln=ln.rstrip('\n')
            if ln.count('|')<3:continue
            f=ln.split('|',4);j,t,c,p=f[:4];src=f[4].strip() if len(f)>4 else ''
            D[int(j)]=(t.strip(),c.strip(),p.strip(),'',src)
    return D
