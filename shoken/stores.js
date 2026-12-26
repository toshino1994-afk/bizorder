'use strict';
// 商圏日販マップ ④競合店。app.js のあとに読みこむ。データは data/s/(OpenStreetMap・ODbL。作り方は tools/build_shoken_stores.py)
const ST = [['食品スーパー', '食', '#2e6b34'], ['ディスカウントストア', '安', '#b4510b'], ['コンビニ', 'コ', '#1f5fa8'], ['ドラッグストア', '薬', '#7a2f8f']];
let SIX = null, sSeq = 0, sNow = [], sPop = null, sAdd = null, sReady = false; const sch = {}, sMore = new Set();
S.sadd = S.sadd.filter(x => Array.isArray(x) && x.length === 4 && ST[x[0]] && isFinite(x[2]) && isFinite(x[3]));
const sKey = x => `${x[0]},${x[2]},${x[3]}`, sName = x => x[1] || '店名の登録なし', sBadge = k => `<i class="sb" style="background:${ST[k][2]}" aria-hidden="true">${ST[k][1]}</i>`;
const sDist = d => d < 1000 ? n0(Math.round(d / 10) * 10) + 'm' : (d / 1000).toFixed(1) + 'km';
function sLoad(m) { return sch[m] || (sch[m] = (SIX.f.includes(m) ? J(`data/s/${m}.json?v=${SIX.v || SIX.t}`) : Promise.resolve([])).catch(e => { delete sch[m]; throw e; })); }
async function drawStores() {
  const my = ++sSeq, { lat, lon, r } = S;
  try { if (!SIX) SIX = await fetch('data/s/index.json', { cache: 'no-cache' }).then(q => { if (!q.ok) throw 0; return q.json(); }); const L = (await Promise.all(around(lat, lon, r).map(sLoad))).flat(); if (my !== sSeq) return;
    const kx = 111320 * Math.cos(lat * Math.PI / 180), del = new Set(S.sdel), D = x => Math.hypot((x[2] / 1e5 - lat) * 110950, (x[3] / 1e5 - lon) * kx);
    sNow = [...L.filter(x => !del.has(sKey(x))), ...S.sadd.map(x => [...x, 1])].map(x => ({ x, k: x[0], d: D(x), own: x.length > 4 })).filter(q => q.d <= r).sort((a, b) => a.d - b.d); sReady = true; $('sterr').textContent = '';
  } catch (e) { if (my !== sSeq) return; sNow = []; sReady = false; $('sterr').textContent = '店のデータを読み込めませんでした。半径を押し直してください。'; }
  if (sPop) { sPop.remove(); sPop = null; } sShow();
}
function sShow() {
  const src = map && map.getSource('st'); if (src) src.setData(fc(sNow.filter(q => !S.soff.includes(q.k)).map((q, i) => ({ type: 'Feature', properties: { k: q.k, i: sNow.indexOf(q) }, geometry: { type: 'Point', coordinates: [q.x[3] / 1e5, q.x[2] / 1e5] } })).reverse()));
  const n = ST.map((_, k) => sNow.filter(q => q.k === k).length), num = v => sReady ? n0(v) : '—';
  $('stf').innerHTML = ST.map((s, k) => `<button type="button" data-k="${k}" aria-pressed="${!S.soff.includes(k)}">${sBadge(k)}<span>${s[0].replace('トストア', 'ト<wbr>ストア').replace('グストア', 'グ<wbr>ストア')}</span><b>${num(n[k])}</b></button>`).join('');
  if (!cur) return; const a = cur.a, sp = spend(), food = DAYV(mk(sp, '食料', a) - mk(sp, '外食', a)), m = n[0] + n[1];
  $('stt').tBodies[0].innerHTML = ST.map((s, k) => `<tr><td>${sBadge(k)}${s[0]}</td><td><b>${num(n[k])}</b>店</td><td>${sReady && n[k] ? n0(a.hh / n[k]) + '世帯' : '—'}</td></tr>`).join('');
  $('stp').innerHTML = !sReady ? '' : m ? `食品スーパーとディスカウントストアは、合わせて<b>${n0(m)}店</b>です。商圏の食料品の支出(外食を除く)を店の数で割ると、1店あたり1日<b>${yen(food / m)}</b>です。` : '食品スーパーとディスカウントストアの登録は、この円の中にありません。';
  $('stl').innerHTML = ST.map((s, k) => { const L = sNow.filter(q => q.k === k); if (!L.length) return ''; const all = sMore.has(k);
    return `<h3>${sBadge(k)}${s[0]} ${n0(L.length)}店</h3><ul class="sl">${(all ? L : L.slice(0, 5)).map(q => `<li><button type="button" class="sn" data-i="${sNow.indexOf(q)}">${E(sName(q.x))}${q.own ? '<small>自分で足した店</small>' : ''}</button><span>${sDist(q.d)}</span><button type="button" class="sx" data-i="${sNow.indexOf(q)}" aria-label="${E(sName(q.x))}を消す">消す</button></li>`).join('')}</ul>${L.length > 5 ? `<button type="button" class="lnk" data-more="${k}">${all ? '5店だけにする' : `残りの${n0(L.length - 5)}店も見る`}</button>` : ''}`; }).join('');
  $('strs').hidden = !S.sdel.length; $('strs').textContent = `消した店を戻す(${n0(S.sdel.length)}店)`;
}
function sHide(i) { const q = sNow[i]; if (!q) return; if (q.own) S.sadd = S.sadd.filter(x => sKey(x) !== sKey(q.x)); else S.sdel.push(sKey(q.x)); save(); drawStores(); }
// 姉妹サイト「商圏チラシ比較」の、この店のページへ(食品スーパーとディスカウントストアだけ)
const sFlyer = q => E(`https://bizorder.jp/chirashi/?p=${S.lat},${S.lon}&r=${Math.min(S.r, 5000)}&n=${encodeURIComponent(S.name || '選んだ場所')}&s=${q.x[2] / 1e5},${q.x[3] / 1e5}&sn=${encodeURIComponent(sName(q.x))}`);
const sKanto = q => { let b = '', m = 1e9; for (const c of CITY) { const d = (c[2] - q.x[2] / 1e5) ** 2 + ((c[3] - q.x[3] / 1e5) * .81) ** 2; if (d < m) { m = d; b = c[0]; } } const p = +b.slice(0, 2); return p >= 8 && p <= 14; };
function sOpen(i, back) {
  const q = sNow[i]; if (!q || !map) return; if (sPop) sPop.remove(); const el = document.createElement('div'); el.className = 'sp';
  el.innerHTML = `<b>${E(sName(q.x))}</b><p>${sBadge(q.k)}${ST[q.k][0]}<br>ピンから${sDist(q.d)}</p>${q.k < 2 && sKanto(q) ? `<a class="fl" href="${sFlyer(q)}" target="_blank" rel="noopener">チラシを見る</a>` : ''}<button type="button">この店を消す</button>${back != null ? '<button type="button" class="bk">一覧に戻る</button>' : ''}`; el.querySelector('button').onclick = () => sHide(i);
  if (back != null) el.querySelector('.bk').onclick = () => { if (sPop) { sPop.remove(); sPop = null; } scrollTo({ top: back, behavior: 'smooth' }); };   // スマホ:押した店の行まで戻る
  sPop = new maplibregl.Popup({ offset: 14, maxWidth: '240px', locale: {}, focusAfterOpen: false }).setLngLat([q.x[3] / 1e5, q.x[2] / 1e5]).setDOMContent(el).addTo(map);
}
function storeLayer() {   // 地図の準備ができたら app.js から呼ばれる
  ST.forEach((s, k) => { const c = document.createElement('canvas'); c.width = c.height = 52; const g = c.getContext('2d'); g.beginPath(); g.arc(26, 26, 23, 0, 7); g.fillStyle = s[2]; g.fill(); g.lineWidth = 4; g.strokeStyle = '#fff'; g.stroke(); g.fillStyle = '#fff'; g.font = '700 27px "Hiragino Sans","Yu Gothic UI","Noto Sans CJK JP",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s[1], 26, 27.5); map.addImage('st' + k, g.getImageData(0, 0, 52, 52), { pixelRatio: 2 }); });
  // 道路地図があるときは、地図の側にOpenStreetMapの出典が出るので重ねない
  map.addSource('st', { type: 'geojson', data: fc([]), ...(plain ? { attribution: '店舗 © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>' } : {}) });
  map.addLayer({ id: 'st', type: 'symbol', source: 'st', layout: { 'icon-image': ['concat', 'st', ['to-string', ['get', 'k']]], 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'icon-size': ['interpolate', ['linear'], ['zoom'], 11, .32, 13, .55, 15, .9, 17, 1.1] } });
  map.on('mousemove', e => { map.getCanvas().style.cursor = sAdd ? 'crosshair' : sHit(e).length ? 'pointer' : ''; }); sShow();
}
const sHit = e => map.getLayer('st') ? map.queryRenderedFeatures([[e.point.x - 9, e.point.y - 9], [e.point.x + 9, e.point.y + 9]], { layers: ['st'] }) : [];
function storeClick(e) {   // true=店を押した・店を足した(ピンは動かさない)
  if (sAdd) { S.sadd.push([sAdd.k, sAdd.n, Math.round(e.lngLat.lat * 1e5), Math.round(e.lngLat.lng * 1e5)]); save(); const o = S.sadd[S.sadd.length - 1], kx = 111320 * Math.cos(S.lat * Math.PI / 180), out = Math.hypot((o[2] / 1e5 - S.lat) * 110950, (o[3] / 1e5 - S.lon) * kx) > S.r; sEnd(); $('sn').value = ''; $('sterr').textContent = out ? '足しました。円の外なので、半径を広げると出ます。' : ''; if (out) say('足しました。円の外なので、半径を広げると出ます。'); drawStores(); return true; }
  const h = sHit(e); if (!h.length) return false; const p = e.point, f = h.map(x => { const q = map.project(x.geometry.coordinates); return [Math.hypot(q.x - p.x, q.y - p.y), x.properties.i]; }).sort((a, b) => a[0] - b[0]); sOpen(f[0][1]); return true;
}
function sEnd() { sAdd = null; $('stadd').hidden = true; }
const toMap = () => { if (innerWidth < 960) $('map').scrollIntoView({ block: 'start', behavior: 'smooth' }); };
$('sk').innerHTML = ST.map((s, k) => `<option value="${k}">${s[0]}</option>`).join('');
$('stf').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = +b.dataset.k; S.soff = S.soff.includes(k) ? S.soff.filter(x => x !== k) : [...S.soff, k]; save(); if (sPop) { sPop.remove(); sPop = null; } sShow(); $('stf').querySelector(`[data-k="${k}"]`).focus({ preventScroll: true }); });
$('stl').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.more) { const k = +b.dataset.more; const close = sMore.has(k), y = b.getBoundingClientRect().top; close ? sMore.delete(k) : sMore.add(k); sShow(); const nb = $('stl').querySelector(`[data-more="${k}"]`); if (nb) { if (close) scrollBy({ top: nb.getBoundingClientRect().top - y, behavior: 'instant' }); nb.focus({ preventScroll: true }); } return; } const i = +b.dataset.i; if (b.className === 'sx') return sHide(i); const q = sNow[i]; if (S.soff.includes(q.k)) { S.soff = S.soff.filter(x => x !== q.k); save(); sShow(); } if (map) { map.easeTo({ center: [q.x[3] / 1e5, q.x[2] / 1e5], zoom: Math.max(map.getZoom(), 15) }); sOpen(i, innerWidth < 960 ? scrollY : null); toMap(); } });
$('saf').addEventListener('submit', e => { e.preventDefault(); const n = $('sn').value.trim().slice(0, 40); if (!n) { $('sterr').textContent = '店の名前を入れてください。'; $('sn').focus(); return; } if (!map) return; $('sterr').textContent = ''; $('sn').blur(); sAdd = { n, k: +$('sk').value }; $('stadd').hidden = false; $('staddt').textContent = `「${n}」の場所を、地図で押してください`; toMap(); });
$('stcan').addEventListener('click', sEnd);
$('strs').addEventListener('click', () => { S.sdel = []; save(); drawStores(); });
