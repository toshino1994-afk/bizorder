# テーマ別ニュースページ(/fresh/t/ と /topic/)を作る。gen_pages.py の中から exec で呼ぶ(E・head・art・art_n・points・note・A・L・LAST・FOOT・ICSS・MIT・IND を使う)
# 毎日の自動更新でそのまま作り直す。記事が5本より少ない日は、中身が薄いので検索に出さない(noindex・sitemapにも入れない)
exec(open('tools/themes_data.py',encoding='utf8').read())
_IN=dict(IND);TH_ROWS=[]
_ld=lambda o:'<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
_TOP={'fresh/t':('/fresh/','BizFresh','/fresh/t/','テーマ別ニュース'),'topic':('/','BizOrder','/topic/','話題別ニュース')}
_d30=(datetime.date.fromisoformat(LAST)-datetime.timedelta(days=30)).isoformat();_d7=(datetime.date.fromisoformat(LAST)-datetime.timedelta(days=7)).isoformat();_d14=(datetime.date.fromisoformat(LAST)-datetime.timedelta(days=14)).isoformat()
def th_pick(t):
    inds=t.get('i') or (K3 if t['d']=='fresh/t' else None);r=re.compile(t['r']);x=re.compile(t['x']);out=[];seen=set()
    for a in sorted(A,key=lambda a:a[5],reverse=True):
        if a[5]<_d30 or a[6] in seen or (inds and a[0] not in inds) or not r.search(a[3]) or x.search(a[3]):continue
        seen.add(a[6]);out.append(a)
    return out
def th_links(d,me=''):
    return ''.join(f'<a href="/{t["d"]}/{t["s"]}.html">{E(t["n"])}</a>' for t in TH if t['d']==d and t['s']!=me)
_cnt={}
for t in TH:
    top,tn,hub,hn=_TOP[t['d']];os.makedirs(t['d'],exist_ok=True);p=f'/{t["d"]}/{t["s"]}.html';ar=th_pick(t);_cnt[(t['d'],t['s'])]=len(ar)
    lm=ar[0][5] if ar else LAST;wk=sum(a[5]>_d7 for a in ar);ok=len(ar)>=5
    h=head(f'{t["ti"]} | {tn}',t['ds'],p)
    if t['d']=='fresh/t': h=h.replace('content="BizOrder"><meta name="twitter','content="BizFresh"><meta name="twitter',1)
    if not ok: h=h.replace('<link rel="canonical"','<meta name="robots" content="noindex,follow"><link rel="canonical"',1)
    ld={'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':t['ti'],'description':t['ds'],'url':BASE+p,'inLanguage':'ja','dateModified':lm,'isPartOf':{'@type':'WebSite','name':tn,'url':BASE+top}},
      {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':BASE+u} for i,(n,u) in enumerate([(tn,top),(hn,hub),(t['n'],p)])]}]}
    h=h.replace('</style>',ICSS+'.hl{padding-left:1.2em}.hl small{color:#6b7280}</style>'+_ld(ld),1)
    h+=f'<a class="top" href="{top}">← {tn} トップへ</a> ・ <a href="{hub}">{hn}</a>\n<h1>{E(t["n"])}のニュースまとめ</h1><p class="lead">{E(lm)}更新・この30日で{len(ar)}本(この1週間は{wk}本)</p>\n<p>{E(t["ds"])}</p>\n'
    c={}
    for a in ar:c[a[0]]=c.get(a[0],0)+1
    if len(c)>1: h+='<p class="small" style="margin-top:0">業界の内訳:'+'、'.join(f'<a href="/ind/{k}.html">{E(_IN[k])}</a>{v}本' for k,v in sorted(c.items(),key=lambda x:-x[1])[:6])+'</p>\n'
    pt=points([a for a in ar if a[5]>_d14]);sk={a[6] for a in pt} if len(pt)==3 else set()
    if sk: h+='<h2>この2週間の要点3つ</h2><ol class="box pt">'+''.join(f'<li><a href="{E(a[6])}" target="_blank" rel="noopener"><b>{E(a[3])}</b></a><small>{E(a[4])} ・ {E(a[5])}</small><small>なぜ:{E(note(a)["w"])}</small><small>業界への影響:{E(note(a)["i"])}</small></li>' for a in pt)+'</ol>\n'+MIT
    h+=f'<h2>{E(t["n"])}のニュースの読み方</h2><div class="box">'+''.join(f'<p><b>{E(x)}</b><br>{E(y)}</p>' for x,y in t['p'])+'</div>\n'
    rest=[a for a in ar if a[6] not in sk]
    if rest: h+='<h2>新しい記事</h2>'+''.join(art_n(a) for a in rest[:10])+'\n'
    if rest[10:50]: h+='<h2>この30日の見出し</h2><ul class="hl">'+''.join(f'<li><a href="{E(a[6])}" target="_blank" rel="noopener">{E(a[3])}</a> <small>{E(a[4])}・{E(a[5][5:].replace("-","/"))}</small></li>' for a in rest[10:50])+'</ul>\n'
    h+='<h2>関係する用語・ページ</h2><div class="rel">'+''.join(f'<a href="{u}">{E(n)}</a>' for n,u in t['t'])+'</div>\n<h2>ほかの話題</h2><div class="rel">'+th_links(t['d'],t['s'])+'</div>\n'
    h+='<p class="small">要約・「なぜ」「業界への影響」「考える問い」は当サイトの文章です。くわしくは、見出しのリンク先の元の記事をご覧ください。</p>\n'+FOOT
    open(f'{t["d"]}/{t["s"]}.html','w',encoding='utf8').write(h)
    if ok: TH_ROWS.append((p,lm))
for d,ti,ds in (('fresh/t','小売・外食・食品のテーマ別ニュース','出店・閉店、月次、値上げ、M&A、スーパー、コンビニ、外食チェーン。小売・外食・食品のニュースを、テーマごとに毎日まとめています。'),
                ('topic','話題別ビジネスニュース','AI、M&A、決算、物価、金利、賃上げ、倒産、物流、半導体、インバウンド、サイバー攻撃。ビジネスニュースを、話題ごとに毎日まとめています。')):
    top,tn,hub,hn=_TOP[d];h=head(f'{ti}の一覧 | {tn}',ds,hub,'website')
    h=h.replace('</style>','</style>'+_ld({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':tn,'item':BASE+top},{'@type':'ListItem','position':2,'name':hn,'item':BASE+hub}]}),1)
    h+=f'<a class="top" href="{top}">← {tn} トップへ</a>\n<h1>{ti}</h1><p class="lead">{E(LAST)}更新</p><p>{E(ds)}</p>\n'
    for t in TH:
        if t['d']==d: h+=f'<a class="art" href="{t["s"]}.html"><b>{E(t["n"])}</b><small>この30日で{_cnt[(d,t["s"])]}本</small><span>{E(t["ds"])}</span></a>'
    h+='<h2>あわせて読む</h2><div class="rel"><a href="/ind/">業界別まとめ(19業界)</a>'+('<a href="/topic/">話題別ニュース(全業界)</a>' if d=='fresh/t' else '<a href="/fresh/t/">小売・外食・食品のテーマ別</a>')+'<a href="/shoken/">商圏日販マップ</a></div>\n'
    open(f'{d}/index.html','w',encoding='utf8').write(h+FOOT);TH_ROWS.append((hub,LAST))
print('themes',{f'{k[1]}':v for k,v in _cnt.items()})
