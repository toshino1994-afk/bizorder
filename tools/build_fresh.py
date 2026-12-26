import json,sys,re,hashlib,collections,importlib.util
import re
K3={'ret','dine','food'}
_NZ=re.compile(r'[\s【】「」『』()（）、。・／/|｜:：!！?？]')
def _nz(h): return _NZ.sub('',str(h or ''))
def _bgs(h):
  t=_nz(h); return {t[i:i+2] for i in range(len(t)-1)}
def same(x,y):
  a,b=_bgs(x),_bgs(y); m=min(len(a),len(b))
  if m<12 or len(a&b)/m<.5: return False
  p,q=_nz(x)[:6],_nz(y)[:6]
  return any(p[i:i+4] in q for i in range(3))
def k3(a): return bool(K3&set(a.get('k',[])))
OVR=re.compile(r'海外|米国|米(?:食品|大手|社|州|小売|外食)|北米|欧州|英国|中国|台湾|韓国|香港|ベトナム|インドネシア|タイ(?![ミムプル])|シンガポール|マレーシア|フィリピン|アジア|輸出|進出')
OXR=re.compile(r'訪日|インバウンド|観光|免税|特定技能|フードコート|グランプリ')
BZ=[('ma',re.compile(r'買収|TOB|MBO|合併|提携|子会社|社長|倒産|民事再生|撤退|中計|非公開|取締役|ファンド|組織変更|組織再編|経営改革')),
 ('num',re.compile(r'既存店|決算|中間|増益|減益|増収|減収|赤字|黒字|営業益|営業利益|純利益|経常|売上高|予想|見通し|ランキング|\d+月期')),
 ('shop',re.compile(r'出店|開店|開業|閉店|新業態|号店|オープン|改装|リニューアル|転換|体制|進出|店型|実験店|移動スーパー|店舗計画')),
 ('prod',re.compile(r'発売|福袋|コラボ|フェア|限定|新商品|予約|復活|再登場|提供|セール|サンプリング|ギフト|展開|販売|商品|新ブランド|ウイスキー|ラーメン'))]
MV={'fin':'eco','inv':'biz','intl':'gen'}
def finish(items,flash):
  # 1. 重複除去(同じURL・ほぼ同じ見出し)。残す順=本記事→速報→短信
  allx=[a for a in items if not a.get('b')]+flash+[a for a in items if a.get('b')]
  keep,seen=[],{}
  for a in allx:
    k=seen.get(a['u']) or next((k for k in keep if same(k['h'],a['h'])),None)
    if k is not None:
      k.setdefault('_ms',{k.get('m','')}).add(a.get('m',''))  # 同じ話題を報じた媒体を数える
      continue
    seen[a['u']]=a; keep.append(a)
  ks={id(a) for a in keep}
  items=[a for a in items if id(a) in ks]; flash=[a for a in flash if id(a) in ks]
  for a in items:
    # 2. 消した面の振り替え
    a['c']=MV.get(a['c'],a['c'])
    if a['c']=='gm': a['c']='eco'
    # 3. グローバル市場=3業界の海外の話(訪日などは除く)
    if k3(a) and OVR.search(a["h"]) and not OXR.search(a['h']): a['c']='gm'
    # 4. ビジネスの5分解
    if a['c']=='biz':
      a['c']=next((c for c,r in BZ if r.search(a['h'])),'trd')
  # 媒体の数(2以上なら n に入れる。画面に「n媒体が報道」)
  for a in items+flash:
    ms=a.pop('_ms',None)
    if ms and len(ms-{''})>1: a['n']=len(ms-{''})
  # 5. 案B(タカさん決定 12/14 0:33):点数=読みごたえ(0〜20)+同じ話題を報じた媒体1つ増えるごとに3点(最大12点)
  def B(a): return a.get('sc',0)+3*min(a.get('n',1)-1,4)
  # 6. 当日主義(タカさん決定 12/14 0:57):各面は当日の記事を7本。1日たった記事はなるべく面に載せず「この1週間」(wk=1)へ
  #    当日が7本に足りない面だけ、前日の新しい記事で7本まで補う。8日以上前の記事は載せない
  import datetime as _dt,os as _os
  MINN=3
  today=_os.environ.get('BM_TODAY') or (_dt.datetime.utcnow()+_dt.timedelta(hours=9)).strftime('%Y-%m-%d')
  # 夜中〜朝の更新前など、当日の記事が1本もないときは、いちばん新しい日を当日とみなす(紙面が空になるのを防ぐ)
  # 更新が深夜2時の1回(朝刊)になったため、日付が変わった直後の記事が少しだけのときも前日を当日とみなす(2026-12-15)
  if not _os.environ.get('BM_TODAY'):
    ds=[a['d'] for a in items if not a.get('b') and a['d']<=today]
    if ds:
      top=_dt.date.fromisoformat(max(ds));today=max(ds)
      for i in range(3):
        d=(top-_dt.timedelta(days=i)).isoformat()
        if sum(x>=d for x in ds)>=10: today=d;break
  T=_dt.date.fromisoformat(today)
  ago=lambda d:(T-_dt.date.fromisoformat(d)).days
  main=[a for a in items if not a.get('b')]
  fresh=lambda a:ago(a['d'])<=1
  rank=lambda a:(ago(a['d'])<=0,ago(a['d'])<=1,B(a),a['d'])
  # 1面トップ=3業界の記事で、当日→前日→点数の順
  c3=[a for a in main if k3(a) and fresh(a)] or [a for a in main if k3(a)]
  # 12/20:トップはいちばん新しい日付を優先(土日など新しい日の記事が少ないと、一昨日の記事がトップに残っていたため)
  if c3: max(c3,key=lambda a:(a['d'],)+rank(a))['c']='top'
  # 1面「きょうの主な記事」=総合・出店・月次・新商品の各面から1本(当日→前日→3業界→点数)
  for c in ('gen','shop','num','prod'):
    p=[a for a in main if a['c']==c and fresh(a)]
    if p: max(p,key=lambda a:(ago(a['d'])<=0,k3(a),B(a),a['d']))['c']='t2'
  # 各面:当日を全部、足りなければ前日で7本まで。残りは「この1週間」へ
  cnt={}
  for c in sorted({a['c'] for a in main}-{'top','t2'}):
    p=sorted([a for a in main if a['c']==c],key=rank,reverse=True)
    td=[a for a in p if ago(a['d'])<=0]
    keep=td  # 鮮度重視(12/14 1:12):前日で補わない
    ks={id(a) for a in keep}
    for a in p:
      if id(a) in ks: continue
      if ago(a['d'])<=7: a['wk']=1
      else: a['drop']=1
    cnt[c]=len(td)
  items=[a for a in items if not a.pop('drop',None)]
  # 面の中の並び=当日→前日、それぞれ点数順(build順を入れ替える)
  idx=[i for i,a in enumerate(items) if not a.get('b')]
  srt=sorted((items[i] for i in idx),key=rank,reverse=True)
  for i,a in zip(idx,srt): items[i]=a
  # 短信も各面に数える(タカさん 12/14 1:22 案A)。当日の短信は面に載せ(sec=1)、速報からは外す
  sb=[a for a in items if a.get('b') and ago(a['d'])<=0 and a['c'] not in('top','t2')]
  for a in sb: cnt[a['c']]=cnt.get(a['c'],0)+1
  short={c:n for c,n in cnt.items() if n<MINN}
  # 面に載せる短信は各面3本まで(タカさん 12/21):複数の媒体が報じた→3業界→新しい順。残りは速報へ。面の出し分けは上の絞る前の本数のまま
  used={}
  for a in sorted(sb,key=lambda a:(a.get('n',1),k3(a),a['d'],a.get('tm','')),reverse=True):
    if a['c'] not in short and used.get(a['c'],0)<3:
      a['sec']=1;used[a['c']]=used.get(a['c'],0)+1
  # 当日の記事が3本(MINN)に満たない面はタブを出さない(タカさん 12/14 1:07→1:17に7本から3本へ)。その面の記事は「この1週間」へ
  for a in main:
    if a['c'] in short and not a.get('wk'): a['wk']=1
  print('today',today,'当日の本数(短信こみ)',cnt,'3本に足りない面',short)
  finish.report={'today':today,'cnt':cnt,'short':short,'show':sorted(set(cnt)-set(short))}
  return items,flash

src=sys.argv[1]
it=json.load(open(src+'/news.json'))['items']
fl=json.load(open(src+'/flash.json'))
L=json.load(open(src+'/learn.json'))
IND=('ret','dine','food')
# 考え方(f)→BizOrder用語図解の1語ページ。無ければBizOrderの用語ページ(2026-12-20 タカさん指示)
def _nz(x):return re.sub(r'[\s・･\-ー_/／]','',re.sub(r'[（(].*?[）)]','',x)).lower()
FU={}
try:
  for t in json.load(open(src+'/yougo/terms.json',encoding='utf8')):
    FU.setdefault(t['name'],f"/yougo/t/{t['id']}.html");FU.setdefault(_nz(t['name']),f"/yougo/t/{t['id']}.html")
except Exception: pass
for j,k in enumerate(L['kw']):
  FU.setdefault(k['n'],f'/kw/{j}.html');FU.setdefault(_nz(k['n']),f'/kw/{j}.html')
def fu(f):
  if not f: return ''
  return FU.get(f) or FU.get(_nz(f)) or FU.get(re.sub(r'[（(].*?[）)]','',f).strip()) or ''
OV={'ret':[[5,5,3,0],[1,4,3,5],[5,2,2,3],[5,5,5,5],[1,0,2,4]]}
COM=[[5,5,5,3],[4,1,5,5],[5,5,5,5],[5,5,5,5],[0,4,4,2]]
SPEC={'ret':[2,5,5,5],'food':[0,0,1,1],'dine':[3,3,1,5]}
def pov(x):
  k,m,s=x[0],x[1],x[2]
  if re.search('値上げ|値下げ|価格|値引|セール|安く',x[3]): return 1
  if k not in IND: return 5 if m in(0,2,3) else 4
  if m==5: return SPEC[k][s]
  t=OV.get(k,COM)
  try: return t[m][s]
  except: return 5
REL=re.compile('ホームセンター|家電量販|ディスカウント|ドンキ|業務スーパー|生協|ネット通販|楽天市場|ユニクロ|しまむら|ニトリ|無印良品|ダイソー|100円ショップ|マクドナルド|吉野家|すき家|松屋|ゼンショー|すかいらーく|サイゼリヤ|スシロー|くら寿司|はま寿司|ガスト|コメダ|スターバックス|ドトール|ケンタッキー|モスバーガー|日清|味の素|キッコーマン|キリン|アサヒ|サントリー|サッポロ|明治|森永|カルビー|山崎製パン|ハウス食品|ニチレイ|日本ハム|伊藤ハム|カゴメ|ヤクルト|ロッテ|イトーヨーカ|西友|ライフコーポ|ヤオコー|ベルク|オーケー|コスモス薬品|ウエルシア|ツルハ|マツキヨ|スギ薬局|サンドラッグ|パン屋|ベーカリー|食パン|総菜|惣菜|冷凍食品|飲食店|居酒屋|カフェ|ラーメン|回転ずし|回転寿司|牛丼|ファストフード|ファミレス|お菓子|スイーツ|チョコ|アイス|おにぎり|食卓|料理|レシピ|グルメ|フードロス|食品ロス|小売|スーパー(?![ァ-ヶー])|スーパーマーケット|コンビニ|外食|飲食|レストラン|食品|飲料|食料|食材|消費者|個人消費|消費支出|消費税|買い控え|物価|値上げ|コメ|米価|小麦|カカオ|コーヒー|牛乳|生乳|野菜|食肉|ドラッグ|百貨店|ネットスーパー|インバウンド|訪日|最低賃金|賃上げ|人手不足|PB(?![A-Z])|ビール|菓子|弁当|ファミマ|セブン|ローソン|イオン|節約|ボーナス|家計|特定技能|買い物|店舗|宅配|フードデリバリー')
PREF='北海道|青森|岩手|宮城|秋田|山形|福島|茨城|栃木|群馬|埼玉|千葉|神奈川|新潟|富山|石川|福井|山梨|長野|岐阜|静岡|愛知|三重|滋賀|京都府|大阪府|兵庫|奈良|和歌山|鳥取|島根|岡山|広島|山口|徳島|香川|愛媛|高知|福岡|佐賀|長崎|熊本|大分|宮崎|鹿児島|沖縄'
SEC=[('pol','政治・外交','政府|首相|総理|国会|法案|閣議|与党|野党|外交|首脳|大臣|選挙|議員|官房|自民|立憲|維新'),
 ('fin','金融経済','日銀|金利|利上げ|利下げ|銀行|融資|キャッシュレス|決済|クレジット|ポイント経済|保険料|NISA'),
 ('gm','グローバル市場','ダウ|ナスダック|NY|米国株|海外市場|世界株|米金利|ドル|為替|円安|円高|世界経済|米景気|中国景気|株安|株高|日経平均'),
 ('inv','投資','決算|過去最高|MBO|非公開化|最高益|増益|減益|赤字|黒字|株価|上場|株主|配当|M&A|買収|TOB|出資|ファンド|業績'),
 ('com','商品','コメ|米価|小麦|カカオ|コーヒー豆|生乳|牛乳|野菜|食肉|豚肉|牛肉|鶏肉|鶏卵|卵|大豆|食用油|砂糖|原料|原材料|相場|原油|ガソリン|電気代|値上げ|値下げ|価格改定'),
 ('eco','経済・政策','物価|消費者物価|CPI|賃金|賃上げ|最低賃金|GDP|景気|統計|消費支出|家計|補助金|減税|税制|消費税|ボーナス|雇用|求人|制度|義務化|ガイドライン|省|庁|規制'),
 ('intl','国際・アジア','中国|米国|アメリカ|韓国|台湾|(?<![ァ-ヶー])タイ(?![ァ-ヶー])|ベトナム|(?<![ァ-ヶー])インド(?![ァ-ヶー])|アジア|欧州|海外|輸出|輸入|関税|訪日|インバウンド|中東|ASEAN'),
 ('reg','地域経済',PREF+'|地方|地域|商店街|道の駅|ご当地|地元|過疎')]
# 政治・外交と経済・政策:大きな動き(WIDE)は、外食・小売・食品・消費に間接的にでもつながる語(LINK)があるときだけ載せる
# (タカさん指示 12/14 1:04「ほとんど関係ないものは載せない。コンセプトに反する」)
# LINKにはWIDEと同じ語を入れない(同じ語で両方に当たると何でも通るため)
WIDE=re.compile(SEC[0][2]+'|日銀|金利|利上げ|為替|(?<![0-9０-９])円安|(?<![0-9０-９])円高|GDP|景気|関税|貿易|米大統領|トランプ|首脳会談|日米|日中|日韓')
LINK=re.compile(REL.pattern+'|輸入(?:食品|品の価格|牛|豚|小麦|大豆|米)|ガソリン|電気代|光熱費|給付|減税|補助金|賃金|外国人労働|技能実習|育成就労|農|漁|畜産|牛肉|豚肉|鶏|水産|酒|たばこ|容器|包装|物流')
def wide_ok(h,t): return bool(WIDE.search(h) and LINK.search(t))
# 3業界以外の媒体の短信は、見出しの主題が小売・外食・食品のものだけ(タカさん 12/21)。料理・弁当・値上げなどの語1つでは通さない
CORE=re.compile(r'小売|外食|飲食(?:店|業|チェーン)|食品|食料品|缶詰|惣菜|総菜|食肉|生鮮|酪農|乳業|スーパー(?![ァ-ヶー]|戦隊)|スーパーマーケット|コンビニ|百貨店|ドラッグストア|ホームセンター|家電量販|ディスカウント|100円ショップ|商業施設|ショッピングセンター|居酒屋|回転ずし|回転寿司|牛丼|ファストフード|ファミレス|ハンバーガー|ラーメン店'
 r'|ドンキ|ドン・キホーテ|PPIH|(?<!ウム)イオン(?!化|電池|エンジン)|イトーヨーカ|西友|ライフコーポ|ヤオコー|(?<!ハイデル)ベルク|オーケー|(?<!ヨー)ロピア|業務スーパー|生協|ファミマ|ファミリーマート|セブン|ローソン|ユニクロ|しまむら|ニトリ|無印良品|ダイソー|コメ兵|コスモス薬品|ウエルシア|ツルハ(?!シ)|マツキヨ|スギ薬局|サンドラッグ'
 r'|ワタミ|マクドナルド|吉野家|すき家|松屋|ゼンショー|すかいらーく|サイゼ|スシロー|くら寿司|はま寿司|ガスト(?!ロ)|コメダ|スターバックス|ドトール|ケンタッキー|モスバーガー'
 r'|日清|味の素|キッコーマン|キリン|アサヒ(?!ロジ)|サントリー|サッポロビール|明治(?!安田|大学|時代|神宮|維新|生命)|森永|カルビー|山崎製パン|ハウス食品|ニチレイ|日本ハム|伊藤ハム|カゴメ|ヤクルト|ロッテ(?!ルダム)')
NOTMAIN=re.compile(r'作り始め|編む|身なり|富裕層|無料配布|ローグライト|付録')  # 暮らし・ゲーム・雑誌の付録の記事
def main_k3(h): return bool(CORE.search(h)) and not NOTMAIN.search(h)
out=[];seen={}
for x in it:
  t=x[3]+x[7]; n=x[9] or {}
  if x[0] not in IND and not (REL.search(x[3]) or len(set(REL.findall(t)))>=2 or wide_ok(x[3],t)): continue
  key=x[6]
  if key in seen:
    a=out[seen[key]]
    if x[0] not in a['k']: a['k'].append(x[0])
    continue
  sec=None
  for c,_,r in SEC:
    if re.search(r,x[3]): sec=c;break
  if not sec:
    for c,_,r in SEC:
      if c not in('pol','reg','intl') and re.search(r,x[7][:60]): sec=c;break
  if not sec: sec='biz' if x[0] in IND else 'gen'
  seen[key]=len(out)
  out.append({'id':hashlib.md5(key.encode()).hexdigest()[:8],'k':[x[0]],'p':pov(x),'c':sec,'h':x[3],'m':x[4],'d':x[5],'u':x[6],'s':x[7],
   'sc':sum(x[8] or []),'w':n.get('w',''),'i':n.get('i',''),'f':n.get('f',''),'fu':fu(n.get('f','')),'a':n.get('a',''),'q':n.get('q',''),'t':n.get('t',[])})
out.sort(key=lambda a:(a['d'],a['sc']),reverse=True)
# 1面は finish() で選ぶ(案B:読みごたえ+同じ話題を報じた媒体の数)
# 用語:kw_v2の影響に小売・外食・食品があるもの+記事に出る語
spec=importlib.util.spec_from_file_location('k',src+'/tools/kw_v2_data.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
imp={w['j']:' '.join(i[0] for i in w.get('imp',[])) for w in m.W}
used=collections.Counter(t for a in out for t in a['t'])
kw=L['kw'];terms=[]
for j,k in enumerate(kw):
  if re.search('小売|外食|食品|飲食',imp.get(j,'')) or used.get(k['n']):
    terms.append({'j':j,'n':k['n'],'m':k['m'],'i':k['i'],'u':used.get(k['n'],0),'c':k.get('c','')})
terms.sort(key=lambda t:-t['u'])
# RSS候補(feedsブランチのcandidates.json)=見出しだけの短信として追加
try:
  cand=json.load(open(sys.argv[2] if len(sys.argv)>2 else '/tmp/cand.json'))['items']
except Exception: cand=[]
nb=0
for x in cand:
  inds=x['ind'].split(',')
  if x['u'] in seen: continue
  if (not (set(inds)&set(IND)) or 'all' in inds) and not main_k3(x['t']): continue
  sec=None
  for c,_,r in SEC:
    if re.search(r,x['t']): sec=c;break
  if not sec: sec='biz' if set(inds)&set(IND) else 'gen'
  seen[x['u']]=1;nb+=1
  out.append({'id':hashlib.md5(x['u'].encode()).hexdigest()[:8],'k':[i for i in inds if i!='all'] or ['all'],'p':pov([inds[0],9,9,x['t']]),'c':sec,'b':1,'h':x['t'],'m':x['m'],'d':x['d'][:10],'tm':x['d'][11:16],'u':x['u'],'s':(x.get('s') or '')[:90],'sc':0})
print('candidates',nb)
fls=[f for f in fl['items'] if set(f.get('k',[]))&set(IND) or REL.search(f['h']+f.get('s',''))]
out,fls=finish(out,fls)
json.dump({'v':3,'rep':getattr(finish,'report',{}),'upd':fl['updated'],'items':out,'flash':fls,'terms':terms},open(sys.argv[3] if len(sys.argv)>3 else 'data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),len(fls),len(terms),collections.Counter(a['c'] for a in out))

# 検索エンジン向け:index.htmlの<!--SEO-->〜<!--/SEO-->に当日の見出し30本を静的に書き出す(JSなしでも読める)
try:
  import html as _h, os as _os
  ip=_os.path.join(_os.path.dirname(_os.path.abspath(sys.argv[3] if len(sys.argv)>3 else 'data.json')),'index.html')
  NM=dict(top='1面',gen='総合',pol='政治・外交',eco='経済・政策',gm='グローバル市場',shop='出店・新業態',prod='新商品・販促',num='月次・決算',ma='M&A・経営',trd='業界・トレンド',com='値上げ・価格',reg='地域')
  # 2026-12-26 SEO:小売→外食→食品の順に、当サイトの要約と「業界への影響」つきの記事を5本ずつ(直近7日・新しい順)。残りは見出しだけ15本
  day=(fl.get('updated') or '')[:10]
  import datetime as _d2
  lim=(_d2.date.fromisoformat(day)-_d2.timedelta(days=7)).isoformat() if day else ''
  al=sorted([a for a in out if a.get('u') and a.get('h')],key=lambda a:(a.get('d',''),a.get('sc',0)),reverse=True)
  E_=lambda x:_h.escape(str(x or ''),True);used=set();blk=''
  for k,n in (('ret','小売'),('dine','外食'),('food','食品')):
    ar=[a for a in al if not a.get('b') and a.get('s') and k in a.get('k',[]) and a['id'] not in used and a.get('d','')>=lim][:5]
    if not ar: continue
    used|={a['id'] for a in ar}
    blk+='<h2>%s業界の最新ニュース</h2>'%n+''.join('<h3><a href="%s" rel="noopener" target="_blank">%s</a></h3><p>%s</p>%s<p><small>%s・%s</small></p>'%(E_(a['u']),E_(a['h']),E_(a['s']),('<p><b>業界への影響:</b>%s</p>'%E_(a['i']) if a.get('i') else ''),E_(a.get('m')),E_(a.get('d'))) for a in ar)
  ls=[a for a in al if a['id'] not in used][:15]
  li=''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a> <small>(%s・%s)</small></li>'%(E_(a['u']),E_(a['h']),E_(a.get('m')),E_(NM.get(a.get('c'),'ニュース'))) for a in ls)
  blk='<!--SEO--><section id="seo" class="w" aria-label="小売・外食・食品の最新ニュース"><p>BizFreshは、小売・外食・食品のニュースを毎日まとめる無料のサイトです(%s更新)。要約と「業界への影響」は当サイトの文章です。</p>%s<h2>そのほかの見出し</h2><ul>%s</ul><p>テーマ別に読む:<a href="/fresh/t/store.html">出店・閉店</a> ・ <a href="/fresh/t/super.html">スーパー業界</a> ・ <a href="/fresh/t/monthly.html">月次・既存店売上</a> ・ <a href="/fresh/t/price.html">値上げ・値下げ</a> ・ <a href="/fresh/t/ma.html">M&A・再編</a> ・ <a href="/fresh/t/chain.html">外食チェーン</a> ・ <a href="/fresh/t/cvs.html">コンビニ業界</a> ・ <a href="/shoken/">商圏分析(無料の地図)</a></p><p><a href="/ind/ret.html">小売業界の今週のまとめ</a> ・ <a href="/ind/dine.html">外食業界</a> ・ <a href="/ind/food.html">食品業界</a></p></section><!--/SEO-->'%(E_(day),blk,li)
  s=open(ip,encoding='utf-8').read()
  s2=re.sub(r'<!--SEO-->.*?<!--/SEO-->',lambda m:blk,s,flags=re.S)
  if s2!=s: open(ip,'w',encoding='utf-8').write(s2)
  print('seo',len(ls))
except Exception as e: print('seo skip',e)
