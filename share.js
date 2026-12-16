/* 共有ボタン(2026-12-13 タカさん指示)。押した人だけが共有する。共有ボタンには外部の計測タグを使わない */
/* アクセス解析(GA4・アプリと同じ測定ID)。用語・業界・フレームワークのページ用。すでに読み込み済みのページ(アプリ)では何もしない */
(function(){if(window.gtag)return;var id='G-ECQHBXRWXS';window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};
  var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.appendChild(s);gtag('js',new Date());gtag('config',id);
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[rel~="sponsored"]');if(a)gtag('event','ad_click',{ad_name:a.dataset.ad||'',ad_place:location.pathname.split('/')[1]||'page',transport_type:'beacon'})},true)})();
(function(){
  var css='.shr{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:28px 0 8px;padding-top:16px;border-top:1px solid #e5e7eb}'
  +'.shr b{font-size:14px;margin-right:4px}'
  +'.shr a,.shr button{display:inline-flex;align-items:center;height:40px;padding:0 16px;border-radius:20px;border:1px solid #d1d5db;background:#fff;color:#111;font-size:14px;text-decoration:none;cursor:pointer;font-family:inherit}'
  +'.shr .sx{background:#000;color:#fff;border-color:#000}.shr .sl{background:#06c755;color:#fff;border-color:#06c755}'
  +'.shr-t{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#111;color:#fff;padding:10px 16px;border-radius:8px;font-size:14px;z-index:9999}'
  +'@media (prefers-color-scheme:dark){.shr a:not(.sx):not(.sl),.shr button{background:#1f2937;color:#f3f4f6;border-color:#374151}}';
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  function toast(t){var e=document.createElement('div');e.className='shr-t';e.textContent=t;document.body.appendChild(e);setTimeout(function(){e.remove()},1800)}
  function copy(u){
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(function(){toast('リンクをコピーしました')},function(){prompt('このリンクをコピーしてください',u)})}
    else prompt('このリンクをコピーしてください',u);
  }
  function enc(s){return encodeURIComponent(s)}
  /* 共有の部品を作る。title=共有する文、url=共有するページ */
  function bar(title,url){
    var d=document.createElement('div');d.className='shr';
    d.innerHTML='<b>このページを共有</b>'
      +(navigator.share?'<button type="button" data-s="n">共有…</button>':'')
      +'<a class="sx" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text='+enc(title)+'&url='+enc(url)+'">Xでポスト</a>'
      +'<a class="sl" target="_blank" rel="noopener" href="https://social-plugins.line.me/lineit/share?url='+enc(url)+'">LINEで送る</a>'
      +'<button type="button" data-s="c">リンクをコピー</button>';
    d.addEventListener('click',function(e){
      var b=e.target.closest('button');if(!b)return;
      if(b.dataset.s==='c')copy(url);
      if(b.dataset.s==='n')navigator.share({title:title,url:url}).catch(function(){});
    });
    return d;
  }
  window.bzShareBar=bar;
  /* 解説ページ(用語・業界・フレームワーク・運営者情報以外)は、ページ下の説明文の前に自動で置く */
  if(/\/(kw|ind|fw)\//.test(location.pathname)){
    {
      var add=function(){
        if(document.querySelector('.shr'))return;
        var t=(document.querySelector('h1')||{}).textContent||document.title;
        var c=document.querySelector('link[rel=canonical]');var u=c?c.href:location.href.split('#')[0].split('?')[0];
        var b=bar(t.trim()+' | BizOrder',u);
        var f=document.querySelectorAll('p.small');var last=f[f.length-1];
        if(last)last.parentNode.insertBefore(b,last);else (document.querySelector('.wrap')||document.body).appendChild(b);
      };
      if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();
    }
  }
})();
