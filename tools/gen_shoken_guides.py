#!/usr/bin/env python3
"""商圏日販マップの解説ページ(/shoken/*.html)を作る。文を直すときはこのファイルを直して python3 tools/gen_shoken_guides.py。毎日の更新では動かない。
駅のデータ=tools/shoken_station_1km.json(商圏日販マップと同じ計算で全国の駅を半径1kmで集計。2026-12-26)"""
import json,os,html,math,urllib.parse
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E=html.escape;B='https://bizorder.jp';D='2026-12-26'
CSS=''':root{color-scheme:light;--ink:#1a2238;--navy:#24365e;--sub:#5d6575;--line:#e5e7eb;--red:#8f2a2a;--paper:#f3f5fa;--serif:"Noto Serif JP","Hiragino Mincho ProN","Yu Mincho",serif}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-padding-top:12px}body{margin:0;background:#fff;color:var(--ink);font:16px/1.85 system-ui,-apple-system,"Hiragino Sans","Yu Gothic UI",sans-serif}main{max-width:720px;margin:0 auto;padding:16px 16px 56px}a{color:var(--navy)}h1,h2{font-family:var(--serif);line-height:1.45}h1{font-size:27px;margin:12px 0 4px}h2{font-size:22px;margin:44px 0 12px;padding-bottom:6px;border-bottom:3px double var(--navy)}h3{font-size:17px;margin:26px 0 6px}p{margin:0 0 14px}ul,ol{margin:0 0 16px;padding-left:1.4em}li{margin:6px 0}.bc,.up,.src{font-size:13px;color:var(--sub)}.toc{background:var(--paper);border-radius:10px;padding:14px 18px;margin:20px 0}.toc ol{margin:4px 0 0}.cta a{display:block;background:var(--navy);color:#fff;text-align:center;text-decoration:none;font-weight:700;padding:14px 12px;border-radius:10px}.tw{overflow-x:auto;margin:0 0 16px}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.6}th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{background:var(--paper)}td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.fx{background:var(--paper);border-radius:10px;padding:12px 14px;font-weight:700}.calc{border:1px solid var(--navy);border-radius:10px;padding:14px 16px;margin:0 0 18px}.calc label{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:8px 0;font-size:15px}.calc input{width:130px;height:44px;border:1px solid var(--navy);border-radius:8px;padding:0 10px;font-size:16px;text-align:right}.calc output{display:block;font-weight:700;font-size:19px;color:var(--red);margin-top:8px}.ck{list-style:none;padding:0}.ck label{display:flex;gap:10px;align-items:flex-start;padding:6px 0}.ck input{width:20px;height:20px;margin-top:5px;flex:none}.gl a{display:block;padding:10px 0;border-bottom:1px solid var(--line)}@media print{.cta,.toc,.gl,.np{display:none}}'''
NAV=[('guide','商圏分析とは?やり方を5つの手順で解説'),('range','商圏とは?範囲の決め方と業態別の目安'),('population','商圏人口の調べ方(無料)'),('nippan','日販とは?計算方法と平均の目安'),('tools','無料の商圏分析ツールの選び方'),('checklist','出店の立地調査チェックリスト'),('huff','ハフモデルとは?計算式と計算機'),('station','駅別の商圏人口ランキング')]
SRC='総務省「令和7年国勢調査」「令和2年国勢調査」「家計調査」「2024年全国家計構造調査」、総務省・経済産業省「令和3年経済センサス‐活動調査」を加工して作成。国が作成・保証した数字ではありません。'
CTA='<p class="cta"><a href="./">無料で商圏分析をする(商圏日販マップ)</a></p>\n'
def rel(s): return '<h2>商圏分析の解説</h2><div class="gl">'+''.join(f'<a href="{k}.html">{E(t)}</a>' for k,t in NAV if k!=s)+'</div>\n<p class="src">関連:<a href="/fresh/t/store.html">出店・閉店のニュース</a> ・ <a href="/ind/ret.html">小売業界のニュース</a> ・ <a href="/fresh/">BizFresh(小売・外食・食品のニュース)</a> ・ <a href="/about.html">運営者情報・プライバシーポリシー</a></p>\n'
def page(s,t,d,body,faq=(),toc=(),js='',src=''):
    u=f'{B}/shoken/{s}.html';g=[{'@type':'Article','headline':t,'description':d,'inLanguage':'ja','datePublished':D,'dateModified':D,'mainEntityOfPage':u,'image':B+'/shoken/icon-512.png','author':{'@type':'Organization','name':'BizOrder','url':B+'/about.html'},'publisher':{'@type':'Organization','name':'BizOrder','url':B+'/'}},
      {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':x} for i,(n,x) in enumerate([('BizOrder',B+'/'),('商圏日販マップ',B+'/shoken/'),(dict(NAV)[s],u)])]}]
    h=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(t)} | BizOrder</title><meta name="description" content="{E(d)}"><link rel="canonical" href="{u}">
<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(d)}"><meta property="og:type" content="article"><meta property="og:url" content="{u}"><meta property="og:image" content="{B}/shoken/icon-512.png"><meta property="og:site_name" content="BizOrder"><meta name="twitter:card" content="summary"><link rel="icon" href="icon-192.png" sizes="192x192" type="image/png"><link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="theme-color" content="#ffffff">
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False,separators=(',',':'))}</script>
<style>{CSS}</style></head><body><main>
<p class="bc"><a href="/">BizOrder</a> › <a href="./">商圏日販マップ</a> › {E(dict(NAV)[s])}</p>
<h1>{E(t)}</h1>
<p class="up">2026年12月26日 公開</p>
'''
    if toc: body=body.replace('[[TOC]]','<nav class="toc" aria-label="目次"><b>目次</b><ol>'+''.join(f'<li><a href="#{a}">{E(b)}</a></li>' for a,b in toc)+'</ol></nav>',1)
    if faq: body+='<h2 id="faq">よくある質問</h2>\n'+''.join(f'<h3>{E(q)}</h3><p>{a}</p>\n' for q,a in faq)
    open(f'shoken/{s}.html','w',encoding='utf8').write(h+body+(f'<p class="src">出典:{src}</p>\n' if src else '')+rel(s)+'</main>'+js+'<script src="/share.js" defer></script></body></html>\n')
n=lambda x:f'{round(x):,}'
yen=lambda v:(f'{v/1e4:,.1f}万円' if v<1e5 else f'{v/1e4:,.0f}万円' if v<1e8 else f'{v/1e8:,.2f}億円')
ST=json.load(open('tools/shoken_station_1km.json',encoding='utf8'))
def find(nm,pf): return next(x for x in ST if x[0]==nm and x[1]==pf)
def sl(x,r=1000): return f'./?p={x[3]},{x[4]}&amp;n={urllib.parse.quote(x[0]+"駅")}&amp;r={r}'
ext=lambda u,t:f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'

# ---- 商圏とは
page('range','商圏とは?範囲の決め方と業態別の目安(500m・1km・3km)','商圏とは、店に来るお客さまが住んでいる、または働いている範囲のことです。一次・二次・三次商圏の違い、コンビニ・スーパー・専門店の範囲の目安、徒歩と車の考え方、円では見えない注意点をまとめました。',
'''<p><b>商圏とは、店に来るお客さまが住んでいる、または働いている範囲のことです。</b>範囲を決めると、その中の人口や支出を数えられ、売上の見込みを立てられます。</p>
[[TOC]]
<h2 id="kind">一次商圏・二次商圏・三次商圏</h2>
<div class="tw"><table><thead><tr><th>区分</th><th>来る回数</th><th>売り方の考え方</th></tr></thead><tbody><tr><td>一次商圏</td><td>ふだんから来る</td><td>毎日使う物の品切れをなくす。値段と近さで選ばれる</td></tr><tr><td>二次商圏</td><td>ときどき来る</td><td>まとめ買いや、近くの店にない品ぞろえで来てもらう</td></tr><tr><td>三次商圏</td><td>たまに来る</td><td>専門の商品や催しなど、目的を作る</td></tr></tbody></table></div>
<p>「売上の何割を占める範囲か」で区切る会社もありますが、割合の決め方は会社によって違います。社内で同じ決め方を使うことが大切です。</p>
<h2 id="size">業態別の範囲の目安</h2>
<div class="tw"><table><thead><tr><th>業態</th><th>目安</th><th>おもな来る手段</th></tr></thead><tbody><tr><td>コンビニ</td><td>約500mまで</td><td>徒歩</td></tr><tr><td>食品スーパー(都市部)</td><td>500m〜1kmから確かめる</td><td>徒歩・自転車</td></tr><tr><td>食品スーパー(郊外)</td><td>1〜3kmから確かめる</td><td>車</td></tr><tr><td>ファミリーレストラン</td><td>2〜3km</td><td>車</td></tr><tr><td>大型の総合スーパー</td><td>10〜20km</td><td>車</td></tr></tbody></table></div>
<p class="src">コンビニ・ファミリーレストラン・大型店の目安は'''+ext('https://news.mynavi.jp/article/20220603-2358419/','マイナビニュースの解説')+'''を参考にしました。食品スーパーは、当サイトが最初に比べることをすすめる半径です。</p>
<p>あくまで出発点です。中小機構の'''+ext('https://j-net21.smrj.go.jp/startup/manual/list3/3-2-3.html','J-Net21')+'''は、日常の買い物の範囲を、都市部で徒歩5〜10分、地方で車15分ほどまでと説明しています。</p>
<h2 id="time">「徒歩○分」を距離に直す</h2>
<p>不動産の広告では、徒歩1分を80mとして計算します。これを使うと、次のようになります。</p>
<div class="tw"><table><thead><tr><th>徒歩</th><th class="n">道のり</th></tr></thead><tbody><tr><td>5分</td><td class="n">400m</td></tr><tr><td>10分</td><td class="n">800m</td></tr><tr><td>15分</td><td class="n">1,200m</td></tr></tbody></table></div>
<p>道は曲がっているので、地図の円の半径より、歩く道のりのほうが長くなります。「徒歩10分の商圏」を円で見るなら、800mより小さい半径から始めると実際に近づきます。</p>
<h2 id="cut">円では見えない3つの壁</h2>
<ul><li><b>川と線路</b>:橋や踏切が遠いと、すぐ向こう側の人も来ません</li><li><b>大きな道路</b>:中央分離帯があると、反対の車線の車は入りにくくなります</li><li><b>坂</b>:自転車と徒歩のお客さまは、上り坂の先の店を避けがちです</li></ul>
<p>円の中の人口から、来にくい側の分を引いて考えると、見込みの出しすぎを防げます。</p>
<h2 id="now">今ある店の商圏を確かめる方法</h2>
<ol><li>会員カードや配送の住所を、町ごとに数える</li><li>レジで「どちらから来ましたか」を、平日と休日に分けて聞く</li><li>駐車場と駐輪場の台数を、時間を決めて数える</li><li>多い町から順に地図に印を付け、7〜8割が入る範囲を見る</li></ol>
'''+CTA,
[('商圏と商圏人口の違いは?','商圏は範囲、商圏人口はその範囲に住む人の数です。数え方は<a href="population.html">商圏人口の調べ方</a>で説明しています。'),('半径は1つに決めたほうがよいですか?','決めないほうが安全です。500m・1km・3kmのように複数で比べると、どこまで広げると人口が増えるかがわかります。'),('昼と夜で商圏は変わりますか?','変わります。オフィス街は昼に人が集まり、住宅地は夕方と休日が中心です。昼間人口と夜間人口の両方を見てください。')],
[('kind','一次・二次・三次商圏'),('size','業態別の範囲の目安'),('time','徒歩○分を距離に直す'),('cut','円では見えない3つの壁'),('now','今ある店の商圏を確かめる方法'),('faq','よくある質問')])

# ---- 商圏人口の調べ方
smp=[find('新宿','東京都'),find('中野','東京都'),find('武蔵小杉','神奈川県'),find('大宮','埼玉県'),find('柏','千葉県'),find('仙台','宮城県')]
page('population','商圏人口の調べ方|無料で半径500m・1kmの人口を出す3つの方法','商圏人口の調べ方を、無料の3つの方法で説明します。地図で半径を選ぶだけの方法、国のjSTAT MAPを使う方法、市区町村の町別の人口を足す方法。昼間人口との違いと、6つの駅の実例つき。',
'''<p><b>商圏人口は、店から半径500mや1kmなどの範囲に住んでいる人の数です。</b>国勢調査のデータを使えば、無料で調べられます。いちばん早いのは、地図で場所と半径を選ぶ方法です。</p>
[[TOC]]
<h2 id="map">方法1 地図で場所と半径を選ぶ(登録なし)</h2>
<ol><li><a href="./">商圏日販マップ</a>を開く</li><li>住所・駅名・建物名を入れて「探す」を押す</li><li>半径を選ぶ(500m・1km・3kmなど。自由な数字も入れられます)</li><li>「② 商圏の人口」で、人口・昼間人口・世帯数・年齢を見る</li></ol>
<p>人口は2025年の国勢調査をもとに、円に入る分だけを面積の割合で計算しています。</p>
'''+CTA+'''<h2 id="jstat">方法2 国のjSTAT MAPを使う</h2>
<p>総務省統計局などの'''+ext('https://jstatmap.e-stat.go.jp/','jSTAT MAP')+'''は、統計を地図に重ねる無料のサイトです。円を作って、その中の人口や世帯数を集計できます。</p>
<ul><li><b>シンプルレポート</b>:ログインしなくても作れます('''+ext('https://www.stat.go.jp/info/guide/public/kouhou/img/pdf_10/9.pdf','統計局の手順の資料')+''')</li><li><b>リッチレポート</b>:利用者の登録をしてログインすると、年齢別の人口や事業所の数まで、表とグラフで出せます</li></ul>
<p>どの年の調査を使うかを、集計する前に確かめてください。</p>
<h2 id="town">方法3 市区町村の「町別の人口」を足す</h2>
<p>多くの市区町村が、住民基本台帳の町・丁目別の人口を公開しています。「○○市 町丁別人口」で探し、商圏に入る町の数字を足します。</p>
<ul><li>良い点:更新が早く、毎月または年に数回新しくなります</li><li>注意する点:住民票を移していない人は入りません。町の形が円と合わないので、一部だけ入る町は割合を決めて足します</li></ul>
<h2 id="day">昼間人口も見る</h2>
<p>住んでいる人の数(夜間人口)だけでは、平日の昼に人がいる場所かどうかはわかりません。働く人と学生の出入りを入れた数字が、昼間人口です。同じ半径1kmでも、次のように違います。</p>
<div class="tw"><table><thead><tr><th>駅から半径1km</th><th class="n">夜間人口</th><th class="n">昼間人口</th><th class="n">単身世帯</th></tr></thead><tbody>'''+''.join(f'<tr><td><a href="{sl(x)}">{x[0]}駅</a></td><td class="n">{n(x[5])}人</td><td class="n">{n(x[6])}人</td><td class="n">{x[8]*100:.1f}%</td></tr>' for x in smp)+'''</tbody></table></div>
<p>もっと多くの駅は、<a href="station.html">駅別の商圏人口ランキング</a>で見られます。</p>
<h2 id="miss">数字を読むときの注意</h2>
<ul><li><b>人口より世帯数</b>:食料品のように世帯で買う物は、世帯数のほうが売上に近くなります</li><li><b>小さい半径は誤差が大きい</b>:国の統計は、マス目や町ごとに集めた数字です。500mより小さい円は目安と考えてください</li><li><b>人口は全部が自分の客ではない</b>:競合店と分け合います。シェアをかけて考えます</li></ul>
''',
[('商圏人口は何人いればよいですか?','業態、家賃、競合の数で変わるため、決まった人数はありません。必要な日販を先に決め、それに必要なシェアが無理のない数字かで判断します。'),('半径500mの人口は、1kmの何分の1ですか?','円の面積は4分の1です。人口も均等なら4分の1ですが、駅の前は会社や店が多く、住む人は少なめに出ることがよくあります。'),('データはいつのものですか?','商圏日販マップは、2025年(令和7年)の国勢調査です。昼間人口の計算には、2020年の通勤・通学のデータを使っています。')],
[('map','方法1 地図で場所と半径を選ぶ'),('jstat','方法2 国のjSTAT MAPを使う'),('town','方法3 町別の人口を足す'),('day','昼間人口も見る'),('miss','数字を読むときの注意'),('faq','よくある質問')],src='表の数字は'+SRC)

# ---- 日販
page('nippan','日販とは?計算方法とコンビニ・スーパーの平均日販の目安','日販(にっぱん)とは、店の1日の売上のことです。計算方法、コンビニ大手3社とスーパーの平均日販の目安、客数×客単価への分け方、商圏の人口から目標の日販を出す方法を、計算機つきで説明します。',
'''<p><b>日販(にっぱん)とは、1つの店の1日の売上のことです。</b>月の売上を、営業した日数で割って出します。店の大きさや月の日数が違っても、同じ物差しで比べられます。</p>
[[TOC]]
<h2 id="calc">日販の計算方法</h2>
<p class="fx">日販 = 月の売上 ÷ 営業日数<br>日販 = 1日の客数 × 客単価</p>
<div class="calc np"><b>日販の計算機</b><label>月の売上(万円)<input type="number" inputmode="decimal" id="m" value="1800"></label><label>営業日数(日)<input type="number" inputmode="numeric" id="d" value="30"></label><label>客単価(円)<input type="number" inputmode="numeric" id="t" value="750"></label><output id="o" aria-live="polite"></output></div>
<p>複数の店の平均を出すときは、全店の売上の合計を、店の営業日数の合計で割ります。店ごとの日販をそのまま平均すると、新しい店や休んだ店の影響で、ずれることがあります。</p>
<h2 id="avg">平均日販の目安</h2>
<div class="tw"><table><thead><tr><th>店</th><th class="n">1日の売上</th><th>時期・条件</th></tr></thead><tbody>
<tr><td>セブン-イレブン</td><td class="n">約70万円</td><td>2026年2月期・全店平均('''+ext('https://shokuhin.net/143143/2026/04/20/topnews/','食品新聞')+''')</td></tr>
<tr><td>ローソン</td><td class="n">約60万円</td><td>2026年2月期・ナチュラルローソンを含む('''+ext('https://www.lawson.co.jp/company/ir/financial/monthly/2025/2026_2.html','同社の月次情報')+'''の12か月を平均)</td></tr>
<tr><td>ファミリーマート</td><td class="n">58.5万円</td><td>2026年2月期・全店平均('''+ext('https://diamond-rm.net/market/accounting/549162/','ダイヤモンド・チェーンストア')+''')</td></tr>
<tr><td>まいばすけっと</td><td class="n">71.7万円</td><td>2026年2月期('''+ext('https://biz-journal.jp/company/post_396111.html','ビジネスジャーナル')+''')</td></tr>
<tr><td>食品スーパー</td><td class="n">約300万〜400万円</td><td>標準的な店の中央値('''+ext('https://www.super.or.jp/wp/wp-content/uploads/2026/03/NSAJ-Supermarket-hakusho2026.pdf','スーパーマーケット白書2026')+''')</td></tr></tbody></table></div>
<p>会社によって、数え方(入れる店や商品)が少しずつ違います。1万円単位の差を比べるより、大きな違いと、前の年からの動きを見てください。</p>
<h2 id="split">日販を客数と客単価に分ける</h2>
<p>日販が下がったときは、まず2つに分けます。</p>
<div class="tw"><table><thead><tr><th>下がった方</th><th>考えられる理由</th><th>最初に見る所</th></tr></thead><tbody><tr><td>客数</td><td>競合の出店、品切れ、天気、道路の工事</td><td>時間ごとの客数。減った時間が一部か、全部か</td></tr><tr><td>客単価</td><td>買う点数が減った、安い商品に移った</td><td>1人あたりの点数と、1点の値段</td></tr></tbody></table></div>
<p>値上げをした月は、客単価が上がって日販が伸びて見えます。客数と点数が減っていないかを、いっしょに確かめてください。</p>
<h2 id="goal">商圏の人口から、目標の日販を出す</h2>
<p class="fx">1世帯の1日の支出 × 世帯数 × シェア = 日販の目安</p>
<p>中野駅(東京都)から半径1kmなら、食料品の支出は1世帯で1日1,665円、世帯数は48,953です。シェア5%で、1日およそ408万円になります。反対に、日販100万円に必要なシェアは約1.2%です。</p>
<p>場所と半径を選ぶと、この計算を自動でします。</p>
'''+CTA,
[('日販と日商の違いは?','ほぼ同じ意味で使われます。コンビニやスーパーでは「日販」、飲食店では「日商」と呼ぶことが多い言葉です。会社によって数え方の決まりが違うことがあります。'),('日販は税込ですか、税抜ですか?','会社によって違います。比べるときは、どちらかにそろえてください。'),('日販が高ければ、利益も多いですか?','そうとは限りません。家賃、人件費、廃棄、粗利の割合で、残る利益は変わります。'),('平均日販が高いチェーンなら、どの店も売れますか?','売れるとは限りません。平均は全店の数字で、立地によって大きな差があります。出店の判断は、その場所の商圏で考えます。')],
[('calc','日販の計算方法(計算機つき)'),('avg','平均日販の目安'),('split','客数と客単価に分ける'),('goal','商圏の人口から目標を出す'),('faq','よくある質問')],
js='''<script>(function(){var g=function(i){return document.getElementById(i)},f=function(x){return Math.round(x).toLocaleString('ja-JP')};function c(){var m=+g('m').value,d=+g('d').value,t=+g('t').value,o=g('o');if(!(m>0&&d>0)){o.textContent='月の売上と営業日数を入れてください';return}var n=m*1e4/d;o.textContent='日販 '+f(n)+'円'+(t>0?'(1日の客数 約'+f(n/t)+'人)':'')}['m','d','t'].forEach(function(i){g(i).addEventListener('input',c)});c()})()</script>''',src='商圏の計算例は'+SRC)

# ---- 無料ツール
page('tools','無料の商圏分析ツールの選び方|4つの違いと、有料が必要になる場面','無料で使える商圏分析ツールを、登録の有無・わかること・向いている場面で比べました。商圏日販マップ、jSTAT MAP、RESAS、e-Statの使い分けと、有料ツールを選ぶ前に確かめることをまとめています。',
'''<p><b>人口と世帯、支出の目安までなら、商圏分析は無料のツールで足ります。</b>人の流れや、競合店を入れた売上予測まで必要になったら、有料のツールを考えます。</p>
[[TOC]]
<h2 id="cmp">無料の4つを比べる</h2>
<div class="tw"><table><thead><tr><th>名前</th><th>登録</th><th>わかること</th><th>向いている場面</th></tr></thead><tbody>
<tr><td><a href="./">商圏日販マップ</a><br>(当サイト)</td><td>なし</td><td>半径の中の人口・昼間人口・世帯・年齢、食料品などの支出、必要な日販とシェア</td><td>候補の場所を、すぐ数字で比べたい</td></tr>
<tr><td>'''+ext('https://jstatmap.e-stat.go.jp/','jSTAT MAP')+'''<br>(国)</td><td>一部の機能で必要</td><td>国勢調査や経済センサスなどを、円や自分で描いた範囲で集計</td><td>範囲を細かく決めて、報告書を作りたい</td></tr>
<tr><td>'''+ext('https://resas.go.jp/','RESAS')+'''<br>(国)</td><td>なし</td><td>市区町村の人口や産業の動き</td><td>どの市に出すかを大きく考えたい</td></tr>
<tr><td>'''+ext('https://www.e-stat.go.jp/','e-Stat')+'''<br>(国)</td><td>なし</td><td>国の統計の元の表</td><td>数字の出典を示したい、自分で計算したい</td></tr></tbody></table></div>
<h2 id="order">迷ったら、この順番で</h2>
<ol><li>RESASで、市区町村の人口が増えているか減っているかを見る</li><li>商圏日販マップで、候補の場所を500m・1km・3kmで比べる</li><li>残った2〜3か所を、jSTAT MAPで細かく集計する</li><li>現地を平日と休日に歩く(<a href="checklist.html">立地調査チェックリスト</a>)</li></ol>
'''+CTA+'''<h2 id="pay">有料のツールが必要になる場面</h2>
<ul><li>何時に、どんな人が通るか(人の流れ)を知りたい</li><li>車で10分など、時間で範囲を描きたい</li><li>競合店の場所と大きさを入れて、売上を予測したい</li><li>多くの店を持ち、出店の判断を毎月くり返す</li></ul>
<h3>申し込む前に確かめること</h3>
<ul><li>元のデータは何年のものか、いつ更新されるか</li><li>今ある店で計算して、実際の売上とどれくらい合うか</li><li>月の費用のほかに、データの追加や人数で費用が増えないか</li><li>やめたいときの条件と、データを持ち出せるか</li></ul>
<h2 id="limit">無料ツールの限界</h2>
<p>無料のツールは、国の統計をもとにした「住んでいる人」の数字が中心です。競合店の強さや、商圏の外から来るお客さまは入っていません。出てきた売上は予測ではなく、目安として使ってください。</p>
<p class="src">このページは、当サイトのツールを含めて紹介しています。各サイトの機能は変わることがあるため、公式の案内を確かめてください(2026年12月26日時点)。</p>
''',
[('スマホだけで商圏分析はできますか?','できます。商圏日販マップは、スマホのブラウザで使えます。アプリを入れる必要も、登録も要りません。'),('エクセルに出せますか?','商圏日販マップは、支出の表と自店の売上をエクセルのファイルで保存できます。jSTAT MAPも、レポートをエクセルで出せます。'),('無料のツールの結果を、会社の資料に使えますか?','出典を書いて使ってください。書き方は、それぞれのサイトの利用の決まりを確かめてください。')],
[('cmp','無料の4つを比べる'),('order','迷ったら、この順番で'),('pay','有料のツールが必要になる場面'),('limit','無料ツールの限界'),('faq','よくある質問')])

# ---- チェックリスト
CK=[('地図と数字で見る(行く前)',['半径500m・1km・3kmの人口と世帯数','昼間人口と夜間人口のどちらが多いか','単身・家族・高齢の世帯の割合','5年間で人口が増えたか減ったか','必要な日販に、何%のシェアがいるか','川・線路・大きな道路で分かれていないか','同じ業態と、違う業態の競合の数']),
('道と入りやすさ',['店の前の道は、どちら向きの車が多いか','反対の車線から入れるか','駐車場の台数と、1台の幅','駐輪場を置く場所があるか','歩道の幅と、ベビーカー・車いすの通りやすさ','看板が何m手前から見えるか']),
('人の流れ(平日と休日の2回)',['朝・昼・夕方・夜の、1時間ごとの通行人の数','歩いている人の年齢と、1人か家族か','通り過ぎる人か、買い物をする人か','近くの学校・会社・病院の始まりと終わりの時間','雨の日の変わり方']),
('競合店',['お客さまの数と、かごの中身','いちばん安い商品と、いちばん目立つ売場','品切れと、売場の乱れ','レジの待ち時間','営業時間と、休みの日','できていないこと(自分の店が選ばれる理由になる)']),
('建物と契約',['売場と裏の作業場の広さ','電気の容量・水道・排気','荷物を入れる場所と、できる時間','用途地域と、建物の使い方の決まり','家賃・保証金・契約の年数・途中でやめる条件','前の店が閉めた理由'])]
page('checklist','出店の立地調査チェックリスト|現地で見る30項目(印刷できます)','店を出す前の立地調査で確かめる項目を、商圏の数字・道と入りやすさ・人の流れ・競合店・建物と契約の5つに分けた無料のチェックリストです。スマホで印を付けられ、そのまま印刷もできます。',
'''<p><b>立地調査は、「行く前に数字を見る」「平日と休日に2回行く」「競合の中を歩く」の3つで、大きな見落としを減らせます。</b>下の表は、スマホで印を付けられます。印は、この端末の中だけに残ります。</p>
<p class="np"><button type="button" onclick="print()" style="height:44px;padding:0 18px;border:1px solid #24365e;border-radius:10px;background:#fff;color:#24365e;font-weight:700;font-size:15px">印刷する</button> <button type="button" id="cl" style="height:44px;padding:0 18px;border:1px solid #c5cad6;border-radius:10px;background:#fff;font-size:15px">印を全部消す</button></p>
'''+''.join(f'<h2>{i+1}. {E(t)}</h2><ul class="ck">'+''.join(f'<li><label><input type="checkbox" data-k="{i}-{j}"><span>{E(x)}</span></label></li>' for j,x in enumerate(v))+'</ul>\n' for i,(t,v) in enumerate(CK))+
'''<h2>点の付け方</h2><p>候補が2つ以上あるときは、項目ごとに「良い・ふつう・悪い」を付け、「悪い」が直せるものか、直せないものかで分けます。看板や売場は直せますが、道の向きや人口は直せません。直せない「悪い」が多い場所は、家賃が安くても慎重に考えます。</p>
'''+CTA+'''<p class="src">用途地域や建物の決まり、契約の条件は、市区町村の窓口や専門家に確かめてください。</p>
''',
[('立地調査は何日かけますか?','決まりはありませんが、平日と休日を1日ずつ、朝から夜まで見るのが最低の目安です。給料日のあとや雨の日も見られると、より確かになります。'),('通行人は何分数えればよいですか?','1時間のうち10分だけ数えて6倍にする方法があります。電車が着く時間に合わせると多く出るため、数える時刻をそろえてください。'),('数字と現地の印象が違うときは?','数字の範囲(半径)と、実際に来られる範囲が違うことがよくあります。川や道路で切れていないか、地図で見直してください。')],
js='''<script>(function(){var K='shoken-check',o={};try{o=JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){}var b=[].slice.call(document.querySelectorAll('.ck input'));function s(){try{localStorage.setItem(K,JSON.stringify(o))}catch(e){}}b.forEach(function(x){x.checked=!!o[x.dataset.k];x.addEventListener('change',function(){if(x.checked)o[x.dataset.k]=1;else delete o[x.dataset.k];s()})});document.getElementById('cl').addEventListener('click',function(){o={};b.forEach(function(x){x.checked=false});s()})})()</script>''')
assert sum(len(v) for _,v in CK)==30,sum(len(v) for _,v in CK)

# ---- ハフモデル
page('huff','ハフモデルとは?計算式と計算例(3店舗で試せる計算機つき)','ハフモデルとは、店の大きさと距離から、お客さまがどの店を選ぶかを確率で出す方法です。計算式、修正ハフモデルとの違い、2店舗の計算例、使うときの注意を、その場で試せる計算機つきで説明します。',
'''<p><b>ハフモデルとは、店の魅力(おもに売場の広さ)と店までの距離から、ある町の人がどの店を選ぶかを確率で出す方法です。</b>「大きい店ほど選ばれ、遠い店ほど選ばれにくい」という考えを式にしたものです。'''+ext('https://en.wikipedia.org/wiki/Huff_model','1963年にデイビッド・ハフが発表しました')+'''。</p>
[[TOC]]
<h2 id="fx">計算式</h2>
<p class="fx">ある店を選ぶ確率 = その店の(売場面積 ÷ 距離<sup>λ</sup>) ÷ 全部の店の(売場面積 ÷ 距離<sup>λ</sup>)の合計</p>
<p>λ(ラムダ)は、距離をどれくらいきらうかの数字です。大きいほど、近い店が有利になります。毎日の食品のように近くで済ませたい物は大きく、家具のように遠くまで探しに行く物は小さくなります。</p>
<h2 id="mod">修正ハフモデルとの違い</h2>
<p>日本で広く使われた「修正ハフモデル」は、λを2に決めて計算を簡単にしたものです。魅力には売場面積を使います。旧通商産業省が、大型店の出店の調整で使いました('''+ext('https://www.issoh.co.jp/md/column/7362','参考')+''')。</p>
<h2 id="ex">計算例</h2>
<p>ある町から見て、A店は1,000㎡で1km、B店は2,000㎡で2kmの所にあります(λ=2)。</p>
<div class="tw"><table><thead><tr><th>店</th><th>計算</th><th class="n">強さ</th><th class="n">選ぶ確率</th></tr></thead><tbody><tr><td>A店</td><td>1,000 ÷ 1²</td><td class="n">1,000</td><td class="n">66.7%</td></tr><tr><td>B店</td><td>2,000 ÷ 2²</td><td class="n">500</td><td class="n">33.3%</td></tr></tbody></table></div>
<p>B店は2倍の広さがあっても、2倍遠いので、A店のほうが選ばれやすくなります。この町に1,000世帯あれば、A店を選ぶのは約667世帯です。</p>
<div class="calc" id="hf"><b>計算機(3店舗まで)</b>'''+''.join(f'<label>{x}店の売場(㎡)<input type="number" inputmode="decimal" data-a="{i}" value="{a}"></label><label>{x}店までの距離(km)<input type="number" inputmode="decimal" step="0.1" data-d="{i}" value="{d}"></label>' for i,(x,a,d) in enumerate((('A',1000,1),('B',2000,2),('C','',''))))+'''<label>距離の数字 λ<input type="number" inputmode="decimal" step="0.1" id="lm" value="2"></label><label>町の世帯数<input type="number" inputmode="numeric" id="ho" value="1000"></label><output id="o" aria-live="polite"></output></div>
<h2 id="use">商圏全体で使う手順</h2>
<ol><li>商圏を、町やマス目に分ける</li><li>それぞれの町から、各店までの距離を測る</li><li>町ごとに確率を出し、町の世帯数と支出をかける</li><li>全部の町を足すと、店の売上の目安になる</li></ol>
<p>世帯数と支出は、<a href="./">商圏日販マップ</a>で調べられます。</p>
'''+CTA+'''<h2 id="note">使うときの注意</h2>
<ul><li>値段、品ぞろえ、接客、駐車場は、売場面積だけでは表せません</li><li>距離が0に近いと、確率が大きくなりすぎます。同じ町の中は、0.3kmなどの最低の距離を決めます</li><li>λは、今ある店の実際のお客さまの数に合うように直してから使います</li><li>ネット通販の分は入っていません</li></ul>
''',
[('λはいくつにすればよいですか?','迷ったら2から始めます。今ある店で計算し、実際のお客さまの割合に近づくように、少しずつ動かしてください。'),('エクセルでできますか?','できます。店ごとに「面積÷距離^λ」の列を作り、合計で割るだけです。'),('円で見る商圏との違いは?','円は、範囲の中の人を全部同じに数えます。ハフモデルは、近い町と遠い町で来る割合を変え、競合店も入れて考えます。')],
[('fx','計算式'),('mod','修正ハフモデルとの違い'),('ex','計算例と計算機'),('use','商圏全体で使う手順'),('note','使うときの注意'),('faq','よくある質問')],
js='''<script>(function(){var q=function(s){return document.querySelector(s)},N=['A','B','C'];function c(){var l=+q('#lm').value,h=+q('#ho').value,w=N.map(function(_,i){var a=+q('[data-a="'+i+'"]').value,d=+q('[data-d="'+i+'"]').value;return a>0&&d>0?a/Math.pow(d,l):0}),t=w[0]+w[1]+w[2],o=q('#o');if(!t){o.textContent='売場と距離を入れてください';return}o.innerHTML=N.map(function(n,i){return w[i]?n+'店 '+(w[i]/t*100).toFixed(1)+'%'+(h>0?'('+Math.round(h*w[i]/t).toLocaleString('ja-JP')+'世帯)':''):''}).filter(Boolean).join('<br>')}q('#hf').addEventListener('input',c);c()})()</script>''')

# ---- 駅別ランキング
def far(x,ys,m=700): return all(math.hypot((x[3]-y[3])*110950,(x[4]-y[4])*111320*math.cos(math.radians(x[3])))>m for y in ys)
def top(key,k,f=lambda x:True):
    o=[]
    for x in sorted(filter(f,ST),key=key,reverse=True):
        if far(x,o):o.append(x)
        if len(o)>=k:break
    return o
def tb(rows,hd,cells):
    return '<div class="tw"><table><thead><tr><th class="n">順位</th><th>駅</th>'+''.join(f'<th class="n">{h}</th>' for h in hd)+'</tr></thead><tbody>'+''.join(f'<tr><td class="n">{i+1}</td><td><a href="{sl(x)}">{E(x[0])}</a><br><small>{E(x[1]+x[2])}</small></td>'+''.join(f'<td class="n">{c}</td>' for c in cells(x))+'</tr>' for i,x in enumerate(rows))+'</tbody></table></div>\n'
a=top(lambda x:x[5],30);b=top(lambda x:x[6],30);c=top(lambda x:x[10],20,lambda x:x[5]>=20000 and x[10] is not None);d=top(lambda x:x[11],20)
pf=list(dict.fromkeys(x[1] for x in sorted(ST,key=lambda x:0)))
PO='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
assert set(pf)==set(PO),set(pf)^set(PO)
pr=[]
for q in PO:
    o=[]
    for x in sorted((x for x in ST if x[1]==q),key=lambda x:-x[5]):
        if far(x,o):o.append(x)
        if len(o)==3:break
    pr.append((q,o))
page('station','駅別の商圏人口ランキング|全国の駅から半径1kmの人口・昼間人口','全国の約9,300駅について、駅から半径1kmの人口・昼間人口・食料品の支出を、2025年の国勢調査などから計算したランキングです。人口が増えた駅と、47都道府県それぞれの上位3駅も載せています。',
f'''<p><b>駅から半径1kmに住む人がいちばん多いのは{E(a[0][0])}駅({E(a[0][2])})で約{a[0][5]/1e4:.1f}万人、昼にいる人がいちばん多いのは{E(b[0][0])}駅({E(b[0][2])})で約{b[0][6]/1e4:.1f}万人でした。</b>全国の約9,300駅を、同じ方法で計算した結果です。</p>
<p>駅の名前を押すと、その駅の年齢・世帯・支出・必要な日販まで、地図で見られます。</p>
[[TOC]]
<h2 id="how">計算の方法</h2>
<ul><li>駅の位置から半径1kmの円に入る人口を、面積の割合で計算しました</li><li>近い駅は数字がほとんど同じになるため、700m以内に上の順位の駅があるときは省きました</li><li>昼間人口は、2020年の通勤・通学のデータなどを使った推計です</li><li>推計のため、わずかな差の順位には意味がありません</li></ul>
<h2 id="pop">住んでいる人が多い駅 30</h2>
'''+tb(a,['夜間人口','世帯数','単身世帯'],lambda x:[n(x[5])+'人',n(x[7]),f'{x[8]*100:.0f}%'])+'''<h2 id="day">昼にいる人が多い駅 30</h2>
<p>働く人や学生が集まる駅です。平日の昼食、飲み物、すぐ食べられる物の需要が見こめる一方、休日は人が減りやすい場所です。</p>
'''+tb(b,['昼間人口','夜間人口','昼÷夜'],lambda x:[n(x[6])+'人',n(x[5])+'人',f'{x[6]/x[5]:.1f}倍'])+'''<h2 id="up">5年間で人口が増えた駅 20</h2>
<p>半径1kmに2万人以上が住む駅のうち、2020年から2025年の伸びが大きい順です。大きな住宅の建設などで、短い間に商圏が変わった場所と考えられます。</p>
'''+tb(c,['増えた割合','人口','65歳以上'],lambda x:[f'+{x[10]*100:.1f}%',n(x[5])+'人',f'{x[9]*100:.0f}%'])+'''<h2 id="food">食料品の支出が大きい駅 20</h2>
<p>半径1kmの世帯が、1日に食料品に使う金額の合計です(酒類を含み、外食を除く)。シェア1%を取ったときの日販も並べました。</p>
'''+tb(d,['1日の支出','シェア1%の日販'],lambda x:[yen(x[11]),yen(x[11]*.01)])+'''<h2 id="pref">都道府県別の上位3駅(住んでいる人)</h2>
<div class="tw"><table><thead><tr><th>都道府県</th><th>駅と、半径1kmの人口</th></tr></thead><tbody>'''+''.join(f'<tr><td>{q}</td><td>'+'<br>'.join(f'<a href="{sl(x)}">{E(x[0])}</a> {n(x[5])}人 <small>({E(x[2])})</small>' for x in o)+'</td></tr>' for q,o in pr)+'''</tbody></table></div>
<h2 id="read">ランキングの使い方</h2>
<ul><li><b>人口が多い=売れる、ではありません</b>。人が多い駅には、競合の店も多くあります</li><li>同じ人口なら、世帯の人数で売れる量が変わります。単身が多い駅は、少量とすぐ食べられる物が向いています</li><li>候補の駅を2〜3つ選び、500mと3kmでも比べてください</li></ul>
'''+CTA,
[('載っていない駅の数字も見られますか?','見られます。<a href="./">商圏日販マップ</a>で駅の名前を入れてください。半径も変えられます。'),('駅の利用者の数とは違うのですか?','違います。乗り降りする人の数ではなく、駅の周りに住んでいる人、昼にいる人の数です。'),('この表を引用してもよいですか?','「商圏日販マップ by BizOrder」と、このページへのリンクを書いて引用できます。元のデータは国の統計です。')],
[('how','計算の方法'),('pop','住んでいる人が多い駅'),('day','昼にいる人が多い駅'),('up','人口が増えた駅'),('food','食料品の支出が大きい駅'),('pref','都道府県別の上位3駅'),('read','使い方'),('faq','よくある質問')],src=SRC)
# ---- 商圏分析のやり方
page('guide','商圏分析とは?やり方を5つの手順で解説(無料ツールつき)','商圏分析とは、店に来る人が住む範囲を決め、人口や支出、競合を調べて、売上の見込みや売り方を考えることです。やり方を5つの手順にまとめ、中野駅から半径1kmの計算例と、無料で使える地図ツールを紹介します。',
'''<p><b>商圏分析とは、店に来る人が住んでいる範囲(商圏)を決め、その中の人口・支出・競合を調べて、売上の見込みや売り方を考えることです。</b>新しい店を出すときだけでなく、今ある店の品ぞろえや目標を見直すときにも使えます。</p>
'''+CTA+'''[[TOC]]
<h2 id="what">商圏分析でわかること</h2>
<ul><li>どれくらいの人が住んでいるか、昼に人が集まる場所か</li><li>どんな年齢・世帯の人が多いか</li><li>その範囲で、食料品などに毎月いくら使われているか</li><li>目標の売上に、どれくらいのシェアが必要か</li></ul>
<p>似た言葉に「商圏調査」があります。データを集めることを調査、集めたデータから判断することを分析、と分けて使うことが多い言葉です。</p>
<h2 id="range">商圏の範囲の決め方</h2>
<p>商圏は、店からの近さで3つに分けて考えるのが一般的です。</p>
<svg style="display:block;width:100%;max-width:380px;margin:0 auto 14px" viewBox="0 0 340 214" role="img" aria-label="一次商圏・二次商圏・三次商圏の図"><circle cx="170" cy="107" r="102" fill="#f3f5fa" stroke="#9aa3b5"/><circle cx="170" cy="107" r="70" fill="#e3e9f5" stroke="#5d6575"/><circle cx="170" cy="107" r="36" fill="#24365e"/><g text-anchor="middle" font-weight="700"><text x="170" y="112" font-size="13" fill="#fff">一次商圏</text><text x="170" y="60" font-size="13" fill="#24365e">二次商圏</text><text x="170" y="25" font-size="13" fill="#1a2238">三次商圏</text></g></svg>
<ul><li><b>一次商圏</b>:ふだんから来るお客さまが多く住む、いちばん近い範囲</li><li><b>二次商圏</b>:ときどき来るお客さまが住む範囲</li><li><b>三次商圏</b>:たまに来る、特別な目的で来るお客さまが住む範囲</li></ul>
<p>広さは、店の種類と来る手段で変わります。決まった正解はありません。業態別の目安は<a href="range.html">商圏の範囲の決め方</a>にまとめています。</p>
<h2 id="how">商圏分析のやり方 5つの手順</h2>
<ol><li><b>目的を決める</b><p>「出店するか決める」「日販の目標を決める」など、何を判断するかを1つにします。</p></li>
<li><b>範囲を決める</b><p>半径500m・1km・3kmのように、2〜3通りで比べます。1つの半径だけで決めないのがこつです。</p></li>
<li><b>人口と世帯を調べる</b><p>人口、世帯数、年齢、昼間人口を見ます。市区町村の平均と比べると、その場所の特徴がわかります(<a href="population.html">商圏人口の調べ方</a>)。</p></li>
<li><b>支出から売上の目安を出す</b><p>計算式は「1世帯あたりの1日の支出 × 世帯数 × シェア = 日販の目安」です(<a href="nippan.html">日販の計算と平均</a>)。</p></li>
<li><b>競合と現地を見て判断する</b><p>競合店の数と強さ、駐車場、道路、人の流れは、数字だけではわかりません。平日と休日の両方を見て、シェアの見込みを直します(<a href="checklist.html">立地調査チェックリスト</a>)。</p></li></ol>
<h2 id="ex">計算例:中野駅(東京都)から半径1km</h2>
<p>商圏日販マップで、実際に計算した結果です(2026年12月26日時点。推計のため目安です)。</p>
<div class="tw"><table><thead><tr><th>項目</th><th class="n">中野駅から1km</th><th class="n">中野区の平均</th></tr></thead><tbody><tr><td>人口</td><td class="n">75,043人</td><td class="n">—</td></tr><tr><td>昼間人口</td><td class="n">87,708人</td><td class="n">—</td></tr><tr><td>世帯数</td><td class="n">48,953世帯</td><td class="n">—</td></tr><tr><td>単身世帯の割合</td><td class="n">69.1%</td><td class="n">65.7%</td></tr><tr><td>平均年齢</td><td class="n">43.6歳</td><td class="n">44.0歳</td></tr><tr><td>65歳以上の割合</td><td class="n">17.7%</td><td class="n">19.4%</td></tr></tbody></table></div>
<ul><li>約7割が1人暮らしなので、少量の商品や、すぐ食べられる商品が合いそうです</li><li>昼間人口が夜間人口より約17%多く、平日の昼の買い物も見こめます</li><li>65歳以上の割合は、区の平均より低めです</li></ul>
<h3>日販の目安を出す</h3>
<p>食料品の支出は、1世帯あたり1日1,665円でした(酒類を含み、外食と日用品を除く)。シェア5%を取る場合は、次のようになります。</p>
<p class="fx">1,665円 × 48,953世帯 × 5% = 約408万円(1日)</p>
<div class="tw"><table><thead><tr><th>半径</th><th class="n">世帯数</th><th class="n">1世帯1日の支出</th><th class="n">シェア5%の日販</th></tr></thead><tbody><tr><td>500m</td><td class="n">8,695</td><td class="n">1,655円</td><td class="n">72万円</td></tr><tr><td>1km</td><td class="n">48,953</td><td class="n">1,665円</td><td class="n">408万円</td></tr><tr><td>2km</td><td class="n">193,908</td><td class="n">1,661円</td><td class="n">1,610万円</td></tr><tr><td>3km</td><td class="n">419,671</td><td class="n">1,694円</td><td class="n">3,554万円</td></tr></tbody></table></div>
<p>半径ごとに住む世帯の人数や割合が違うため、1世帯の支出も少し変わります。半径を広げると金額は大きくなりますが、遠くなるほど同じシェアは取りにくくなります。広い半径の数字を、そのまま売上の見込みにしないでください。</p>
<p class="cta"><a href="'''+sl(find('中野','東京都'))+'''">中野駅の商圏を地図で見る</a></p>
<h2 id="data">無料で使えるデータとツール</h2>
<p>当サイトの商圏日販マップのほか、国のjSTAT MAP・RESAS・e-Statが無料で使えます。違いは<a href="tools.html">無料の商圏分析ツールの選び方</a>で比べています。</p>
<h2 id="miss">よくある失敗</h2>
<ul><li><b>範囲を広く取りすぎる</b>:人口も売上も大きく見えてしまいます</li><li><b>人口だけで決める</b>:同じ人口でも、世帯の人数や年齢で売れる物は変わります</li><li><b>競合を入れずに見込みを出す</b>:支出の合計は、商圏の全部の店で分け合う金額です</li><li><b>一度だけで終わる</b>:住む人も競合も変わります。年に1回は見直すと安心です</li></ul>
''',
[('商圏分析は無料でできますか?','できます。人口や支出は国の統計が公開されていて、無料のツールで調べられます。人の流れや競合を入れた詳しい予測は、有料のツールが中心です。'),('半径は何mにすればよいですか?','店の種類と来る手段で変わります。迷ったら500m・1km・3kmの3つで比べてください。半径が小さいほど誤差が大きいため、500m以上をすすめています。'),('出てきた日販は、そのまま売上予測になりますか?','なりません。公的な統計をもとにした目安です。競合店の強さや、商圏の外から来るお客さまは入っていません。'),('データはいつのものですか?','人口は2025年(令和7年)国勢調査、支出は家計調査です。昼間人口の計算には、2020年の通勤・通学のデータを使っています。くわしくは<a href="./#about">計算の方法</a>と<a href="./#src">出典・元データ</a>をご覧ください。')],
[('what','商圏分析でわかること'),('range','商圏の範囲の決め方'),('how','やり方5つの手順'),('ex','計算例:中野駅から半径1km'),('data','無料で使えるデータとツール'),('miss','よくある失敗'),('faq','よくある質問')],src='計算例は'+SRC)
print('shoken guides',len(NAV))
