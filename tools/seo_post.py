#!/usr/bin/env python3
"""検索向けの仕上げ。gen_pages.py の最後に毎日動く。何度実行しても同じ結果。
1. /fw/・/kw/・/yougo/t/・/ind/ に構造化データ(パンくず・用語)を入れる
2. /fw/ に、最近のニュースの実例を最大3つ入れる(news.json のオーダーノート=当サイトの文章)。題を「例・使い方」を探す人向けにする"""
import json,re,os,html
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E=html.escape;U=html.unescape;B='https://bizorder.jp'
A=json.load(open('news.json',encoding='utf8'))['items'];L=json.load(open('learn.json',encoding='utf8'))
M0,M1='<!--LD-->','<!--/LD-->';N0,N1='<!--NEWS-->','<!--/NEWS-->'
def g(r,s):
    m=re.search(r,s,re.S);return U(re.sub('<[^>]+>','',m.group(1))).strip() if m else ''
def put(s,ld):
    s=re.sub(re.escape(M0)+'.*?'+re.escape(M1),'',s,flags=re.S)
    b=M0+'<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':ld},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+M1
    return s.replace('</head>',b+'</head>',1)
def bc(*x): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':B+u} for i,(n,u) in enumerate(x)]}
ex={}
for a in sorted(A,key=lambda a:a[5],reverse=True):
    o=a[9] if len(a)>9 and isinstance(a[9],dict) else {}
    if o.get('f') and o.get('a'):
        v=ex.setdefault(o['f'],[])
        if len(v)<3 and all(a[6]!=y[6] for y in v): v.append(a)
n=0
def save(p,s0,s):
    global n
    if s!=s0: open(p,'w',encoding='utf8').write(s);n+=1
for i,f in enumerate(L['fw']):
    p=f'fw/{i}.html';s0=s=open(p,encoding='utf8').read();h=g('<h1>(.*?)</h1>',s);t=f'{h}の例と使い方|手順と業界別の活用例 | BizOrder'
    s=re.sub('<title>.*?</title>',lambda m:f'<title>{E(t)}</title>',s,count=1);s=re.sub('<meta property="og:title" content="[^"]*">',lambda m:f'<meta property="og:title" content="{E(t)}">',s,count=1)
    s=re.sub(re.escape(N0)+'.*?'+re.escape(N1)+'\n?','',s,flags=re.S);v=ex.get(f['n'],[])
    if v:
        k='<h2>最近のニュースで見る実例</h2>'+''.join(f'<div class="ex"><b>{E(a[9]["a"])}</b><a href="{E(a[6])}" target="_blank" rel="noopener">{E(a[3])}</a><br><small>{E(a[4])} ・ {E(a[5])}</small></div>' for a in v)+'<p class="small" style="margin-top:0">当てはめは、記事をもとにした当サイトの見立てです。</p>'
        m='<h2>よくある失敗と注意点</h2>' if '<h2>よくある失敗と注意点</h2>' in s else '<h2>あわせて学びたい'
        assert s.count(m)==1,p
        s=s.replace(m,N0+k+N1+'\n'+m,1)
    save(p,s0,put(s,[bc(('BizOrder','/'),('ビジネスフレームワーク一覧','/fw/'),(h,'/'+p))]))
for j,k in enumerate(L['kw']):
    p=f'kw/{j}.html';s0=open(p,encoding='utf8').read()
    save(p,s0,put(s0,[bc(('BizOrder','/'),('ニュース用語一覧','/kw/'),(k['n'],'/'+p)),{'@type':'DefinedTerm','name':k['n'],'description':k['m'],'url':B+'/'+p,'inDefinedTermSet':{'@type':'DefinedTermSet','name':'ニュース用語の解説','url':B+'/kw/'}}]))
for t in json.load(open('yougo/terms.json',encoding='utf8')):
    p=f"yougo/t/{t['id']}.html"
    if not os.path.exists(p):continue
    s0=open(p,encoding='utf8').read();d=g('<meta name="description" content="([^"]*)"',s0)
    if 'application/ld+json' in s0 and M0 not in s0:continue
    save(p,s0,put(s0,[bc(('BizOrder','/'),('BizOrder用語図解','/yougo/'),(t['name'],'/'+p)),{'@type':'DefinedTerm','name':t['name'],'description':d,'url':B+'/'+p,'inDefinedTermSet':{'@type':'DefinedTermSet','name':'BizOrder用語図解','url':B+'/yougo/'}}]))
for x in os.listdir('ind'):
    if x=='index.html' or not x.endswith('.html'):continue
    p='ind/'+x;s0=open(p,encoding='utf8').read();save(p,s0,put(s0,[bc(('BizOrder','/'),('業界別まとめ','/ind/'),(g('<h1>(.*?)</h1>',s0),'/'+p))]))
print('seo_post 書きかえ',n,'fw実例',sum(1 for f in L['fw'] if ex.get(f['n'])))
