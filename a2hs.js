/* ホーム画面に追加の案内(2026-12-20 タカさん決定 案1)
   - スマホだけ。ホーム画面から開いているときは出さない
   - 2回目に来たとき、または1回目でも40秒読んだあとに、画面下に小さな帯を出す
   - × で閉じると14日出さない。「今後表示しない」にチェックすると出さない(サイトごと)
   - 端末とブラウザを自動で見分け、その人に合う手順を先に出す(ほかのブラウザの手順もタブで見られる)
   - 設定画面・ページ下のリンクからは A2HS.open() でいつでも開ける
   使い方:<script src="/a2hs.js" data-site="bizorder" data-name="BizOrder" defer></script> */
(function(){
  var me=document.currentScript||{getAttribute:function(){return null}};
  var SITE=me.getAttribute('data-site')||'site',NAME=me.getAttribute('data-name')||document.title;
  var ua=navigator.userAgent||'';
  var iOS=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1);
  var android=/Android/.test(ua);
  var mobile=iOS||android;
  var standalone=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;
  var inApp=/Line\/|FBAN|FBAV|Instagram|Twitter|TwitterAndroid|; wv\)|GSA\//.test(ua);
  var kind=!mobile?'pc':inApp?'inapp':iOS?(/CriOS/.test(ua)?'ios-chrome':/FxiOS|EdgiOS/.test(ua)?'ios-other':'ios-safari'):(/SamsungBrowser/.test(ua)?'and-samsung':/Chrome\//.test(ua)?'and-chrome':'and-other');
  var K='a2hs-'+SITE,deferred=null;
  function get(k){try{return localStorage.getItem(K+k)}catch(e){return null}}
  function set(k,v){try{localStorage.setItem(K+k,v)}catch(e){}}
  function ev(n){try{window.gtag&&gtag('event',n,{a2hs_site:SITE,a2hs_kind:kind})}catch(e){}}
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;var b=document.getElementById('a2hs-inst');if(b)b.hidden=false});
  window.addEventListener('appinstalled',function(){ev('a2hs_installed');set('-off','1');close()});

  var css='#a2hs-bar,#a2hs-pane{font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif;color:#1a1a1a;line-height:1.6}'
  +'#a2hs-bar{position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));z-index:2147483000;background:#fff;border:1px solid #1a1a1a;border-radius:12px;box-shadow:0 6px 24px rgba(0,0,0,.18);padding:12px 40px 10px 14px;font-size:14px;animation:a2hsUp .25s ease-out}'
  +'#a2hs-bar b{display:block;font-size:15px}#a2hs-bar .row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px}'
  +'#a2hs-bar button.go,#a2hs-pane button.go{background:#1a1a1a;color:#fff;border:0;border-radius:8px;padding:8px 14px;font-size:14px;font-weight:700}'
  +'#a2hs-bar .x,#a2hs-pane .x{position:absolute;top:6px;right:6px;width:32px;height:32px;border:0;background:none;font-size:20px;color:#555}'
  +'#a2hs-bar label{font-size:13px;color:#555;display:flex;align-items:center;gap:4px}'
  +'#a2hs-bg{position:fixed;inset:0;z-index:2147483001;background:rgba(0,0,0,.45);display:flex;align-items:flex-end;justify-content:center}'
  +'#a2hs-pane{position:relative;background:#fff;width:min(560px,100%);max-height:85vh;overflow:auto;border-radius:16px 16px 0 0;padding:18px 18px calc(22px + env(safe-area-inset-bottom));font-size:15px;animation:a2hsUp .22s ease-out}'
  +'#a2hs-pane h2{font-size:18px;margin:0 30px 6px 0}#a2hs-pane .sub{font-size:13px;color:#555;margin:0 0 10px}'
  +'#a2hs-pane .tabs{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}#a2hs-pane .tabs button{border:1px solid #bbb;background:#fff;border-radius:999px;padding:5px 11px;font-size:13px;color:#1a1a1a}'
  +'#a2hs-pane .tabs button[aria-pressed=true]{background:#1a1a1a;color:#fff;border-color:#1a1a1a}'
  +'#a2hs-pane ol{margin:0;padding:0;list-style:none;counter-reset:s}#a2hs-pane li{counter-increment:s;position:relative;padding:8px 0 8px 38px;border-top:1px solid #eee}'
  +'#a2hs-pane li:before{content:counter(s);position:absolute;left:0;top:8px;width:26px;height:26px;border-radius:50%;background:#1a1a1a;color:#fff;font-weight:700;font-size:14px;text-align:center;line-height:26px}'
  +'#a2hs-pane .ic{display:inline-block;vertical-align:-4px;width:20px;height:20px}#a2hs-pane .note{font-size:13px;color:#555;margin:10px 0 0}'
  +'#a2hs-pane .you{display:inline-block;font-size:11px;background:#e8f0e8;color:#225522;border-radius:4px;padding:0 5px;margin-left:4px}'
  +'@media(prefers-color-scheme:dark){#a2hs-bar,#a2hs-pane{background:#1e1e1e;color:#eee;border-color:#888}#a2hs-pane .sub,#a2hs-pane .note,#a2hs-bar label{color:#bbb}#a2hs-pane li{border-color:#333}#a2hs-bar button.go,#a2hs-pane button.go,#a2hs-pane li:before,#a2hs-pane .tabs button[aria-pressed=true]{background:#eee;color:#111}#a2hs-pane .tabs button{background:#1e1e1e;color:#eee}#a2hs-bar .x,#a2hs-pane .x{color:#bbb}}'
  +'@keyframes a2hsUp{from{transform:translateY(30px);opacity:0}to{transform:none;opacity:1}}';
  var SHARE='<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="共有ボタン"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5"/><path d="M8 10H6a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-9a1 1 0 0 0-1-1h-2"/></svg>';
  var DOTS='<b>⋮</b>';
  var STEPS={
    'ios-safari':['iPhone・iPadのSafari',[
      '画面の下(または上)にある共有ボタン '+SHARE+' をタップします。見当たらないときは、右下の「…」をタップしてから「共有」を選びます',
      'メニューを下へずらし、「ホーム画面に追加」をタップします',
      '右上の「追加」をタップします。ホーム画面に「'+NAME+'」のアイコンができます']],
    'ios-chrome':['iPhone・iPadのChrome',[
      'アドレスバーの右にある共有ボタン '+SHARE+' をタップします',
      'メニューを下へずらし、「ホーム画面に追加」をタップします(見当たらないときは「その他」の中)',
      '右上の「追加」をタップします']],
    'and-chrome':['AndroidのChrome',[
      '右上の '+DOTS+'(縦の3つの点)をタップします',
      '「ホーム画面に追加」または「アプリをインストール」をタップします',
      '「追加」または「インストール」をタップします']],
    'and-samsung':['Galaxyのブラウザ(Samsung Internet)',[
      '画面下の「≡」をタップします',
      '「ページを追加」→「ホーム画面」をタップします',
      '「追加」をタップします']],
    'inapp':['LINE・Xなどのアプリの中で開いているとき',[
      'アプリの中の画面からは、ホーム画面に追加できません',
      '画面の右上か右下のメニュー(「…」や「⋮」)から、「ブラウザで開く」(LINEは「他のアプリで開く」)を選びます',
      'Safari(iPhone)やChrome(Android)で開いたら、そのブラウザの手順で追加します']]
  };
  var ORDER=['ios-safari','ios-chrome','and-chrome','and-samsung','inapp'];
  var mine=STEPS[kind]?kind:(iOS?'ios-safari':'and-chrome');
  function style(){if(document.getElementById('a2hs-css'))return;var s=document.createElement('style');s.id='a2hs-css';s.textContent=css;document.head.appendChild(s)}
  function close(){var b=document.getElementById('a2hs-bar');if(b)b.remove()}
  function bar(){
    if(document.getElementById('a2hs-bar')||document.getElementById('a2hs-bg'))return;
    style();var d=document.createElement('div');d.id='a2hs-bar';d.setAttribute('role','dialog');d.setAttribute('aria-label','ホーム画面に追加');
    d.innerHTML='<b>'+NAME+'をホーム画面に</b>アプリのように、1タップで開けるようになります(無料・登録不要)'
      +'<div class="row"><button class="go" id="a2hs-inst"'+(deferred?'':' hidden')+'>追加する</button><button class="go" id="a2hs-how">'+(deferred?'方法を見る':'追加の方法を見る')+'</button>'
      +'<label><input type="checkbox" id="a2hs-off">今後表示しない</label></div><button class="x" aria-label="閉じる">×</button>';
    document.body.appendChild(d);ev('a2hs_show');
    d.addEventListener('click',function(e){var t=e.target;
      if(t.id==='a2hs-inst')install();
      else if(t.id==='a2hs-how'){close();open('bar')}
      else if(t.classList.contains('x')){if(document.getElementById('a2hs-off').checked){set('-off','1');ev('a2hs_off')}else set('-snooze',String(Date.now()+14*864e5));close()}});
    d.addEventListener('change',function(e){if(e.target.id==='a2hs-off'&&e.target.checked){set('-off','1');ev('a2hs_off');close()}});
  }
  function install(){if(!deferred){open('bar');return}deferred.prompt();ev('a2hs_prompt');deferred.userChoice.then(function(c){if(c&&c.outcome==='accepted'){ev('a2hs_installed');set('-off','1')}deferred=null;close()})}
  function draw(p,cur){
    var s=STEPS[cur];
    p.innerHTML='<button class="x" aria-label="閉じる">×</button><h2>ホーム画面に追加する方法</h2>'
      +'<p class="sub">追加すると、'+NAME+'をアプリのように1タップで開けます。無料で、登録もいりません。</p>'
      +(deferred?'<p><button class="go" id="a2hs-inst2">今すぐ追加する</button></p>':'')
      +'<div class="tabs">'+ORDER.map(function(k){return '<button data-k="'+k+'" aria-pressed="'+(k===cur)+'">'+STEPS[k][0].replace('のとき','')+(k===mine&&mobile?'<span class="you">あなた</span>':'')+'</button>'}).join('')+'</div>'
      +'<ol>'+s[1].map(function(x){return '<li>'+x+'</li>'}).join('')+'</ol>'
      +(kind==='pc'?'<p class="note">いまはパソコンで開いています。スマホでこのページを開いてから、上の手順で追加してください。</p>':'')
      +'<p class="note">ホーム画面のアイコンを長押しして「削除」(Androidは「アンインストール」)を選ぶと、いつでも消せます。</p>';
  }
  function open(from){
    style();close();if(document.getElementById('a2hs-bg'))return;
    var bg=document.createElement('div');bg.id='a2hs-bg';var p=document.createElement('div');p.id='a2hs-pane';p.setAttribute('role','dialog');p.setAttribute('aria-modal','true');p.setAttribute('aria-label','ホーム画面に追加する方法');
    bg.appendChild(p);document.body.appendChild(bg);draw(p,mine);ev('a2hs_open');
    bg.addEventListener('click',function(e){var t=e.target.closest?e.target.closest('button'):e.target;
      if(e.target===bg||(t&&t.classList.contains('x'))){bg.remove();return}
      if(t&&t.id==='a2hs-inst2'){bg.remove();install();return}
      if(t&&t.getAttribute('data-k'))draw(p,t.getAttribute('data-k'))});
  }
  window.A2HS={open:open,nudge:function(){maybe(0)}};
  function maybe(delay){
    if(!mobile||standalone||get('-off')==='1')return;
    if(+(get('-snooze')||0)>Date.now())return;
    setTimeout(bar,delay);
  }
  // 来た回数(同じタブの中の再読み込みは数えない)
  var n=+(get('-visits')||0);
  try{if(!sessionStorage.getItem(K+'-s')){sessionStorage.setItem(K+'-s','1');n++;set('-visits',String(n))}}catch(e){}
  if(n>=2)maybe(8000);
  else maybe(40000);
})();
