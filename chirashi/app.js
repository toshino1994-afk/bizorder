'use strict';
// かごくらべ(旧仮称 商圏チラシ比較)。価格=data/offers.json(tools/build.py で作る)。店舗・駅・市区町村は商圏日販マップのデータを共用する
const PROD = /(^|\.)bizorder\.jp$/.test(location.hostname), SK = PROD ? '../shoken/data/' : 'shoken/';
const $ = i => document.getElementById(i), E = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const J = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); }), n0 = x => Math.round(x).toLocaleString('ja-JP');
let pick = null;
const KEY = 'chirashi-v7', S = { mode: 'area', lat: 35.3276, lon: 139.3495, r: 10000, name: '平塚駅', ch: ['ビッグ・エー', 'コモディイイダ', '食品館あおば', 'フレッセイ', 'タイヨー・ビッグハウス'], day: '', cat: '', cmp: false, home: '', fav: [], my: [], fc: [] };
try { if (PROD) { const o = JSON.parse(localStorage.getItem('shoken-v1') || 'null'); if (o && isFinite(o.lat) && isFinite(o.lon)) Object.assign(S, { lat: o.lat, lon: o.lon,  name: o.name || '選んだ場所' }); } const o = JSON.parse(localStorage.getItem(KEY) || '{}'); for (const k in S) if (typeof o[k] === typeof S[k] && Array.isArray(o[k]) === Array.isArray(S[k])) S[k] = o[k]; } catch (e) {}
{ const q = new URLSearchParams(location.search), m = /^(\d+(?:\.\d+)?),(\d+(?:\.\d+)?)$/.exec(q.get('p') || ''), r = +q.get('r'); if (m) { S.mode = 'area'; S.lat = +m[1]; S.lon = +m[2]; S.name = (q.get('n') || '選んだ場所').slice(0, 30); if (r >= 100 && r <= 10000) S.r = r; } const t = /^(\d+(?:\.\d+)?),(\d+(?:\.\d+)?)$/.exec(q.get('s') || ''); if (t) { S.mode = 'area'; if (!m) { S.lat = +t[1]; S.lon = +t[2]; S.name = (q.get('sn') || '選んだ店').slice(0, 40); } pick = { n: (q.get('sn') || '店名の登録なし').slice(0, 40), la: +t[1], lo: +t[2] }; } if (m || t) S.home = S.name; }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
let HIST = null, D, SEA, CHN, LNK, small = 0, PREF, CITY, STN, SIX, map, all = false, near = [], word = '', seq = 0, labs = []; const chunk = {};
const pad = x => String(x).padStart(2, '0'), iso = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, TODAY = iso(new Date());
const day = s => { const d = new Date(s + 'T00:00'); return `${d.getMonth() + 1}/${d.getDate()}(${'日月火水木金土'[d.getDay()]})`; };
const nz = s => s.normalize('NFKC').replace(/\s/g, '').replace(/[ヶヵがケ]/g, 'ケ').replace(/[之のノ]/g, 'ノ'), kana = s => s.normalize('NFKC').toLowerCase().replace(/[ぁ-ん]/g, c => String.fromCharCode(c.charCodeAt(0) + 96));
// ---------- 店 ----------
const cityOf = (la, lo) => { let b = null, m = 1e9; for (const c of CITY) { const d = (c[2] - la) ** 2 + ((c[3] - lo) * .81) ** 2; if (d < m) { m = d; b = c; } } return b; };
// 関東限定(茨城・栃木・群馬・埼玉・千葉・東京・神奈川)
const kanto = (la, lo) => { const p = +cityOf(la, lo)[0].slice(0, 2); return p >= 8 && p <= 14; }, OUT = 'いまは関東(1都6県)だけに対応しています。関東の駅名か市区町村で探してください。';
const sload = m => chunk[m] || (chunk[m] = SIX.f.includes(m) ? J(`${SK}s/${m}.json`).catch(e => { delete chunk[m]; throw e; }) : Promise.resolve([]));
// 店ごとの対象:only があるチェーンは、チラシに店名が載っている店だけに価格を付ける
const chainOf = (n, pf) => D.chains.find(c => c.rx.test(n) && c.pref.includes(pf) && (!c.ox || c.ox.test(nz(n))));
const official = n => LNK.find(l => l.rx.test(n)), big = n => CHN.some(c => n.normalize('NFKC').startsWith(c[0])) || !!official(n);
// 名前のない店に、公式の位置(200m以内)から店名を付ける
const named = (n, la, lo) => { const h = (D.names || []).find(x => x[0] === n && Math.hypot((x[1] - la) * 110950, (x[2] - lo) * 90500) < 250); return h ? h[3] : n; };
async function stores() {
  const my = ++seq, { lat, lon, r } = S, a = r / 111000, kx = 111320 * Math.cos(lat * Math.PI / 180), b = r / kx, ms = [];
  for (let i = Math.floor((lat - a) * 1.5); i <= Math.floor((lat + a) * 1.5); i++) for (let j = Math.floor(lon - b - 100); j <= Math.floor(lon + b - 100); j++) ms.push(pad(i) + pad(j));
  try {
    const L = (await Promise.all(ms.map(sload))).flat(); if (my !== seq) return; const pf = +cityOf(lat, lon)[0].slice(0, 2);
    near = L.filter(x => x[0] < 2 && x[1] && (!PROD || kanto(x[2] / 1e5, x[3] / 1e5))).map(x => { const n = named(x[1], x[2] / 1e5, x[3] / 1e5); return n === x[1] ? x : [x[0], n, x[2], x[3]]; }).map(x => ({ n: x[1], la: x[2] / 1e5, lo: x[3] / 1e5, d: Math.hypot((x[2] / 1e5 - lat) * 110950, (x[3] / 1e5 - lon) * kx), c: chainOf(x[1], pf), f: official(x[1]) })).filter(q => q.d <= r).sort((p, q) => !!q.c - !!p.c || p.d - q.d); const all0 = near.length; near = near.filter(q => big(q.n)); small = all0 - near.length; $('msg').textContent = '';
  } catch (e) { if (my !== seq) return; near = []; $('msg').textContent = '店のデータを読み込めませんでした。半径を押し直してください。'; }
  draw();
}
// ---------- 価格 ----------
const lastDay = () => D.offers.reduce((m, o) => o[2] > m ? o[2] : m, ''), tax = (c, p, t) => { const v = p * (t ? 110 : 108) / 100; return c.tax === 'exact' ? v.toLocaleString('ja-JP', { maximumFractionDigits: 2 }) : n0(Math.ceil(v - 1e-9)); };
const unitOf = o => o[8] === 'g' || o[8] === 'ml' ? ['100' + o[8], o[9] / o[7] * 100] : o[8] === '袋' || o[8] === 'パック' || o[8] === '束' ? [null, o[9]] : ['1' + o[8], o[9] / o[7]];
const on = o => S.day === 'all' || (o[1] <= S.day && o[2] >= S.day);
const favTop = L => [...L].sort((x, y) => S.fc.includes(y.name) - S.fc.includes(x.name));
const picked = () => favTop(picks()), picks = () => S.mode === 'area' && pick ? (pick.c ? [pick.c] : []) : S.mode === 'area' ? D.chains.filter(c => near.some(q => q.c === c)) : D.chains.filter(c => S.ch.includes(c.name));
const offers = () => { const ids = picked().map(c => c.id); return D.offers.filter(o => ids.includes(o[0]) && on(o)); };
const rows = L => { const m = new Map(); for (const o of L) { const k = o[3] + o[4]; m.has(k) ? m.get(k).push(o) : m.set(k, [o]); } return [...m.values()]; };
// 2チェーン以上・同じ単位のときだけ、割安を付ける
const cheap = g => { const u = g.map(unitOf); if (new Set(g.map(o => o[0])).size < 2 || u.some(x => !x[0] || x[0] !== u[0][0])) return null; const m = Math.min(...u.map(x => x[1])), w = g.filter((o, i) => u[i][1] <= m + 1e-9); return new Set(w.map(o => o[0])).size > 1 ? null : new Set(w); };
const price = (o, c) => { const u = unitOf(o), one = o[7] === 1; return `<div class="pr"><b>${n0(o[9])}</b>円 <small>税込${tax(c, o[9], o[10] === '酒')}円</small></div>${u[0] && !(one || o[8] === 'g' && o[7] === 100) ? `<small class="sub">${u[0]}あたり${u[1] < 100 ? (Math.round(u[1] * 10) / 10) : n0(u[1])}円</small>` : ''}`; };
const span = o => o[1] === o[2] ? day(o[1]) + '限り' : `${day(o[1])}〜${day(o[2])}`, C = id => D.chains.find(c => c.id === id);
function draw() {
  if (S.day !== 'all' && (!S.day || S.day < TODAY)) S.day = TODAY;
  save(); document.body.classList.toggle('first', !S.home); $('hn').textContent = S.home ? S.name : ''; const area = S.mode === 'area', P = picked(); $('area').hidden = !area; $('chain').hidden = area; for (const b of $('tab').children) b.setAttribute('aria-pressed', b.dataset.m === S.mode);
  drawFc(); if (area) drawArea(); else { drawChain(); $('rest').hidden = false; }
  // 日付:今日から登録のある日まで
  const end = lastDay(), ds = []; for (let d = new Date(TODAY + 'T00:00'); iso(d) <= end && ds.length < 7; d.setDate(d.getDate() + 1)) ds.push(iso(d));
  if (S.day !== 'all' && !ds.includes(S.day)) S.day = ds[0] || 'all';
  $('day').innerHTML = ds.map(d => `<button type="button" data-d="${d}" aria-pressed="${d === S.day}">${d === TODAY ? '今日 ' : ''}${day(d)}</button>`).join('') + `<button type="button" data-d="all" aria-pressed="${S.day === 'all'}">登録した期間ぜんぶ</button>`;
  // 今日の価格がなく、明日からの特売があるときは、その日を開く(選んだ日は変えない)
  let keep = null; if (S.day === TODAY && P.length && !offers().length) { const f = D.offers.filter(o => P.some(c => c.id === o[0]) && o[1] > TODAY).map(o => o[1]).sort()[0]; if (f) { keep = S.day; S.day = f; for (const b of $('day').children) b.setAttribute('aria-pressed', b.dataset.d === f); } }
  const L = offers(), mon = +(S.day === 'all' ? TODAY : S.day).slice(5, 7); $('sh').textContent = `${mon}月が旬の商品`;
  const sea = SEA[mon].map(k => [k, L.filter(o => 'vf'.includes(o[3]) && o[4] === k).sort((a, b) => a[9] - b[9])]).sort((a, b) => !!b[1].length - !!a[1].length), hit = sea.filter(x => x[1].length), no = sea.filter(x => !x[1].length);
  $('sea').innerHTML = hit.map(([k, g]) => `<div>${icon(k)}<strong>${E(k)}</strong>${g.slice(0, 3).map(o => `<div style="border:0;padding:2px 0" class="pr"><b>${n0(o[9])}</b>円 <small>${E(o[6])}<br>${E(C(o[0]).name)}・${span(o)}</small></div>`).join('')}</div>`).join('') || '<p class="emp" style="grid-column:1/-1">選んだ日と店のチラシには、旬の商品がありません。日付を変えてみてください。</p>';
  $('sn').textContent = no.length ? `この日のチラシに載っていない旬の商品:${no.map(x => x[0]).join('、')}` : '';
  table(L, P);
  $('src').innerHTML = '価格を読んだチラシ:' + D.chains.filter(c => !c.my).map(c => `<a href="${c.page}" target="_blank" rel="noopener">${E(c.name)} 公式サイト</a>「${E(c.flyer)}」(${E(c.area)}・${day(c.seen)}に確認)`).join(' / ');
  if (keep) S.day = keep;
}
// ---------- お気に入りと、お知らせメールの見本 ----------
const fid = q => q.n + '@' + Math.round(q.la * 1e4) + ',' + Math.round(q.lo * 1e4), isF = q => S.fav.some(f => f.id === fid(q));
function star(q) { if (isF(q)) S.fav = S.fav.filter(f => f.id !== fid(q)); else if (S.fav.length < 5) S.fav = [...S.fav, { id: fid(q), n: q.n, la: q.la, lo: q.lo }]; else { $('msg').textContent = 'お気に入りは5店までです。'; return; } draw(); }
const sbtn = q => `<button type="button" class="star" data-s="${near.indexOf(q)}" aria-pressed="${isF(q)}" aria-label="${E(q.n)}をお気に入りに${isF(q) ? '登録済み。押すと外す' : '入れる'}">${isF(q) ? '★' : '☆'}</button>`;
const live = o => o[2] >= TODAY, per = (u, x) => `${u}あたり${x < 100 ? Math.round(x * 10) / 10 : n0(x)}円`;
// 商品ごとに、チェーン別の最安(同じ量に直した税別)を出す
function versus(ids) {
  const out = []; for (const g of rows(D.offers.filter(o => ids.includes(o[0]) && live(o)))) {
    const by = new Map(); for (const o of g) { const u = unitOf(o); if (!u[0]) continue; const k = u[0]; if (!by.has(k)) by.set(k, new Map()); const m = by.get(k); if (!m.has(o[0]) || m.get(o[0])[0] > u[1]) m.set(o[0], [u[1], o]); }
    for (const [u, m] of by) if (m.size > 1) out.push({ k: g[0][4], u, l: [...m].map(([id, x]) => ({ id, p: x[0], o: x[1] })).sort((a, b) => a.p - b.p) });
  } return out;
}
const week = (id, o) => { if (!HIST) return null; const u = unitOf(o), h = HIST.rows.filter(r => r[0] === id && r[1] === o[4]).map(r => unitOf([0, 0, 0, 0, 0, 0, 0, r[3], r[4], r[5]])).filter(x => x[0] === u[0]); return h.length && u[0] ? u[1] - Math.min(...h.map(x => x[1])) : null; };
// 自分で見つけた価格(値札・レシート)。この端末に残し、1週間だけ比較に入れる
function mine() {
  D.offers = D.offers.filter(o => !o[11]); D.chains = D.chains.filter(c => !c.my); S.my = S.my.filter(m => (new Date(TODAY) - new Date(m.d)) / 864e5 < 7);
  for (const m of S.my) {
    let c = D.chains.find(x => x.name === m.c); if (!c) { c = { id: 'my:' + m.c, my: 1, name: m.c, rx: new RegExp('^' + m.c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')), pref: [8, 9, 10, 11, 12, 13, 14], ox: null, area: '自分で入れた価格', flyer: '自分で入れた価格', page: (official(m.c) || [])[2] || '#', seen: m.d }; D.chains.push(c); }
    const e = new Date(m.d + 'T00:00'); e.setDate(e.getDate() + 6); const old = D.offers.find(o => o[4] === m.k); D.offers.push([c.id, m.d, iso(e), old ? old[3] : 'g', m.k, m.k, m.a + m.u, m.a, m.u, m.p, '自分で入れた価格', 1]);
  }
  $('ml').innerHTML = S.my.map((m, i) => `<li><span>${E(m.c)} ${E(m.k)} ${m.a}${E(m.u)} <b>${n0(m.p)}円</b></span><button type="button" class="star" data-i="${i}" aria-label="消す">×</button></li>`).join('');
}
// お気に入りのチェーン(5つまで)。最初の画面と、選んだあとの上の帯で同じ部品を使う
let ed = false;
function drawFc() {
  const open = !S.home || ed, reg = D.chains.filter(c => !c.my).map(c => c.name), w = kana($('fcq').value.trim()); $('fch').classList.toggle('open', open);
  $('fct').textContent = open ? 'お気に入りのチェーンを選ぶ' : 'お気に入りのチェーン';
  const L = open ? CHN.filter(c => !w || kana(c[0]).includes(w)).sort((x, y) => reg.includes(y[0]) - reg.includes(x[0]) || y[1] - x[1]).slice(0, w ? 24 : reg.length + 5).map(c => c[0]) : S.fc;
  $('fcl').innerHTML = (open ? [...new Set([...S.fc, ...L])] : L).map(n => `<button type="button" data-c="${E(n)}" ${open ? `aria-pressed="${S.fc.includes(n)}"` : `aria-label="${E(n)}の特売だけを見る"`}>${reg.includes(n) ? '<i class="dot on"></i>' : ''}${E(n)}</button>`).join('') || (open ? '<p class="sub">見つかりませんでした。</p>' : '');
  const no = S.fc.filter(n => !reg.includes(n)); $('fcm').textContent = open ? `${S.fc.length}/5 選択中。赤い丸は、特売の価格を見られるチェーンです。${no.length ? no.join('・') + 'は公式チラシへのリンクだけです。' : ''}` : S.fc.length ? '名前を押すと、そのチェーンだけの特売を見られます' : 'よく行くチェーンを選ぶと、いつも先頭に並びます';
  $('fcgo').hidden = !S.fc.length; $('fcgo').textContent = S.fc.length > 1 ? `選んだ${S.fc.length}つの特売を見くらべる` : 'このチェーンの特売を見る'; $('fce').hidden = !S.home; $('fce').textContent = ed ? '閉じる' : S.fc.length ? '選び直す' : 'チェーンを選ぶ';
}
function goFc(L) { S.ch = [...L]; S.mode = 'chain'; S.home ||= S.name; S.cat = ''; ed = false; pick = null; $('fcq').value = $('cq').value = ''; draw(); $('rest').scrollIntoView({ block: 'start' }); }
function drawFav() {
  $('favl').innerHTML = S.fav.map((f, i) => `<li><button type="button" class="lnk" data-g="${i}">${E(f.n)}</button><button type="button" class="star" data-x="${i}" aria-label="${E(f.n)}を外す">×</button></li>`).join('') || '<li class="sub">まだありません。近所の店の ☆ を押すと、ここに並びます(5店まで)。</li>';
  const F = S.fav.map(f => ({ ...f, c: chainOf(f.n, +cityOf(f.la, f.lo)[0].slice(0, 2)) })), ok = F.filter(f => f.c), ids = [...new Set([...ok.map(f => f.c.id), ...near.filter(q => q.c).map(q => q.c.id)])];
  if (!ok.length) { $('mail').innerHTML = `<p class="sub">${F.length ? '選んだ店は、まだ価格を登録していません。赤い丸の店を ☆ に入れると、見本が出ます。' : '価格のある店(赤い丸)を ☆ に入れると、届くメールの見本が出ます。'}</p>`; return; }
  const V = versus(ids), nm = id => E(C(id).name), seen = new Set();
  const win = V.map(v => ({ v, d: v.l[1].p - v.l[0].p })).filter(x => x.d > 0 && ok.some(f => f.c.id === x.v.l[0].id)).sort((a, b) => b.d / b.v.l[1].p - a.d / a.v.l[1].p).slice(0, 5);
  const lose = V.filter(v => !ok.some(f => f.c.id === v.l[0].id) && v.l.some(x => ok.some(f => f.c.id === x.id))).map(v => { const m = v.l.find(x => ok.some(f => f.c.id === x.id)); return { v, m, d: m.p - v.l[0].p }; }).filter(x => x.d > 0).sort((a, b) => b.d / b.m.p - a.d / a.m.p).slice(0, 3);
  const wk = HIST ? D.offers.filter(o => live(o) && ok.some(f => f.c.id === o[0])).map(o => ({ o, d: week(o[0], o) })).filter(x => x.d).sort((a, b) => a.d - b.d) : [];
  const wl = [...wk.filter(x => x.d < 0).slice(0, 3), ...wk.filter(x => x.d > 0).slice(-2)];
  $('mail').innerHTML = `<div class="ml"><p class="sub">件名</p><p><b>${win[0] ? `${E(win[0].v.k)}は${nm(win[0].v.l[0].id)}が安い` : 'お気に入り店の今週のチラシ'}|${ok.length}店のくらべ便</b></p>
<h3>この店で買うとお得</h3>${win.map(x => `<p><b>${E(x.v.k)}</b> … ${nm(x.v.l[0].id)} ${per(x.v.u, x.v.l[0].p)}<br><small>${nm(x.v.l[1].id)}より${n0(Math.max(1, x.d))}円安い(${span(x.v.l[0].o)})</small></p>`).join('') || '<p>今回は、ほかの店より安い物が見つかりませんでした。</p>'}
<h3>これは別の店が安い</h3>${lose.map(x => `<p><b>${E(x.v.k)}</b> … ${nm(x.v.l[0].id)} ${per(x.v.u, x.v.l[0].p)}<br><small>${nm(x.m.id)}より${n0(Math.max(1, x.d))}円安い(${span(x.v.l[0].o)})</small></p>`).join('') || '<p>お気に入りの店だけで足ります。</p>'}
<h3>先週とくらべて</h3>${HIST ? wl.map(x => `<p><b>${E(x.o[4])}</b> … ${nm(x.o[0])}で${n0(Math.abs(x.d))}円${x.d < 0 ? '値下がり' : '値上がり'}<br><small>${per(unitOf(x.o)[0], unitOf(x.o)[1])}</small></p>`).join('') || '<p>大きな動きはありません。</p>' : '<p>価格の記録を始めました。次の更新から、値上がり・値下がりが出ます。</p>'}<p class="sub">税別。同じ量に直した比較です。品質や銘柄の違いは考えていません。</p></div>`;
}
function choose(q, jump) { pick = q; S.cat = ''; draw(); if (jump) $('shop').scrollIntoView({ block: 'start', behavior: 'smooth' }); }
function drawShop() {
  $('shop').hidden = !pick; $('rest').hidden = !!pick && !pick.c; if (!pick) return; const c = pick.c, ct = cityOf(pick.la, pick.lo);
  $('shop').innerHTML = `<h2>${E(pick.n)}のチラシ</h2>${c ? `<p><b>${E(c.flyer)}</b>から${n0(D.offers.filter(o => o[0] === c.id).length)}品を登録しています。下に、この店の旬の商品と部門別のセール品だけを出しています。</p>` : `<p>${D.chains.some(x => x.rx.test(pick.n)) ? 'この店は、登録したチラシの対象かどうかを確かめられていません。同じチェーンでも内容が違うことがあります。' : 'この店の価格は、まだ登録していません。'}${official(pick.n) ? '公式サイトのチラシを見てください。' : '下のリンクから探せます。'}</p>`}<div class="go">${c || official(pick.n) ? `<a class="of" href="${c ? c.page : official(pick.n)[2]}" target="_blank" rel="noopener">公式のチラシを見る</a>` : ''}${c ? '' : `<a href="https://www.google.com/search?q=${encodeURIComponent(pick.n + ' チラシ')}" target="_blank" rel="noopener">この店のチラシを検索する</a><a href="https://tokubai.co.jp/prefectures/${+ct[0].slice(0, 2)}/cities/${encodeURIComponent(ct[1])}/supermarket/leaflet" target="_blank" rel="noopener">トクバイで見る(${E(ct[1])}付近)</a>`}<button type="button" class="lnk" id="back">商圏の店をまとめて見る</button></div>`;
  $('back').onclick = () => choose(null);
}
function drawArea() {
  drawShop(); drawFav();
  for (const b of $('rad').children) b.setAttribute('aria-pressed', +b.dataset.r === S.r); const n = near.filter(q => q.c).length;
  $('ah').textContent = `${S.name}から${S.r < 1000 ? S.r + 'm' : S.r / 1000 + 'km'}に、チェーンのスーパー${n0(near.length)}店`;
  $('stl').innerHTML = (all ? near : near.slice(0, 7)).map(q => `<li><i class="dot${q.c ? ' on' : ''}"></i><button type="button" class="sn" data-i="${near.indexOf(q)}"><b>${E(q.n)}</b><span>${q.d < 1000 ? n0(Math.round(q.d / 10) * 10) + 'm' : (q.d / 1000).toFixed(1) + 'km'}・チラシを見る</span></button>${sbtn(q)}${q.c ? `<em>${n0(D.offers.filter(o => o[0] === q.c.id && on(o)).length)}品</em>` : `<em class="no">${q.f ? '公式へ' : '未登録'}</em>`}</li>`).join('') || '<li><span></span><span>この円の中に、登録された食品スーパーはありません。半径を広げてみてください。</span></li>';
  $('more').hidden = near.length <= 7; $('more').textContent = all ? '7店だけにする' : `残りの${n0(near.length - 7)}店も見る`;
  const c = cityOf(S.lat, S.lon); $('go').innerHTML = `<a href="https://bizorder.jp/shoken/?p=${S.lat},${S.lon}&r=${Math.min(S.r, 5000)}&n=${encodeURIComponent(S.name)}" target="_blank" rel="noopener">この商圏の人口と日販を見る(商圏日販マップ)</a><a href="https://tokubai.co.jp/prefectures/${+c[0].slice(0, 2)}/cities/${encodeURIComponent(c[1])}/supermarket/leaflet" target="_blank" rel="noopener">未登録の店のチラシを見る(トクバイ・${E(c[1])}付近)</a>`;
  if (map && map.getSource('st')) { map.getSource('st').setData(fc(near.map(q => pt(q.lo, q.la, { on: q.c ? 1 : 0, i: near.indexOf(q) })).reverse())); map.getSource('ci').setData(circle()); }
}
// 店名でも探せる(例:イオン○○店)。関東の店の一覧は、最初に入力したときだけ読む
let ALL = null, sh = 0; async function shopHits(w) {
  const my = ++sh, el = $('ch'); if (w.length < 2) { el.innerHTML = ''; return; }
  try { ALL ||= Object.values(await J('shoken/stores_food.json')).flat().filter(x => x[1] && x[0] < 2 && big(x[1])).map(x => [x[0], named(x[1], x[2] / 1e5, x[3] / 1e5), x[2], x[3]]).map(x => ({ n: x[1], k: kana(nz(x[1])), la: x[2] / 1e5, lo: x[3] / 1e5 })); } catch (e) { return; } if (my !== sh) return;
  const k = kana(nz(w)).replace(/店$/, ''), L = ALL.filter(q => q.k.includes(k) && q.k.replace(/店$/, '') !== kana(nz(CHN.find(c => q.n.startsWith(c[0]))?.[0] || ''))).slice(0, 12);
  el.innerHTML = L.length ? '<h3>店で見る</h3>' + L.map((q, i) => `<button type="button" data-i="${i}"><b>${E(q.n)}</b><span>${E(cityOf(q.la, q.lo)[1])}</span></button>`).join('') : ($('cl').innerHTML ? '' : '<p class="sub">見つかりませんでした。チェーン名か店名で入れてみてください。</p>');
  el.onclick = e => { const b = e.target.closest('button'); if (!b) return; const q = L[+b.dataset.i]; Object.assign(S, { mode: 'area', lat: q.la, lon: q.lo, name: q.n, home: S.home || q.n }); pick = { ...q, c: chainOf(q.n, +cityOf(q.la, q.lo)[0].slice(0, 2)) }; $('cq').value = ''; fit(); stores().then(() => $('shop').scrollIntoView({ block: 'start' })); };
}
function drawChain() {
  const w = kana($('cq').value.trim()), reg = D.chains.map(c => c.name), L = CHN.filter(c => !w || kana(c[0]).includes(w) || w.startsWith(kana(c[0]))).sort((a, b) => S.ch.includes(b[0]) - S.ch.includes(a[0]) || reg.includes(b[0]) - reg.includes(a[0]) || b[1] - a[1]).slice(0, 24);
  $('cl').innerHTML = L.map(c => `<button type="button" data-c="${E(c[0])}" aria-pressed="${S.ch.includes(c[0])}">${reg.includes(c[0]) ? '<i class="dot on"></i>' : ''}${E(c[0])}</button>`).join('') || (w ? '' : '<p class="sub">見つかりませんでした。</p>');
  shopHits(w); const no = S.ch.filter(x => !reg.includes(x)); $('cn').textContent = `赤い丸=価格を登録済み。5つまで選べます。${no.length ? `${no.join('・')}は、まだ価格を登録していません。` : ''}`;
}
const SYM = { leaf: '<path d="M24 45C8 40 6 18 24 4c18 14 16 36 0 41z" fill="#5cc27a"/><path d="M24 45V18M24 32l-8-8M24 32l8-8" stroke="#fff" stroke-width="3" fill="none"/>', root: '<path d="M15 16c0-7 18-7 18 0 0 12-4 22-9 30-5-8-9-18-9-30z" fill="#fff" stroke="#d9d3c2" stroke-width="2"/><path d="M24 14C16 10 14 5 15 2c5 1 8 5 9 9 1-4 4-8 9-9 1 3-1 8-9 12z" fill="#3fae62"/>', earth: '<ellipse cx="24" cy="28" rx="16" ry="14" fill="#b98554"/><path d="M12 24c8 4 16 4 24 0M11 31c8 4 18 4 26 0" stroke="#8d5f36" stroke-width="2.5" fill="none"/>', lotus: '<circle cx="24" cy="25" r="18" fill="#f3e3c3" stroke="#d6bd8e" stroke-width="2"/><g fill="#b99c66"><circle cx="24" cy="25" r="3"/><circle cx="24" cy="14" r="3"/><circle cx="34" cy="20" r="3"/><circle cx="34" cy="31" r="3"/><circle cx="24" cy="36" r="3"/><circle cx="14" cy="31" r="3"/><circle cx="14" cy="20" r="3"/></g>', negi: '<path d="M20 46V22L10 4l12 12 2-13 2 13L38 4 28 22v24z" fill="#3fae62"/><path d="M20 46V28h8v18z" fill="#fff" stroke="#d9d3c2" stroke-width="2"/>', orange: '<circle cx="24" cy="27" r="18" fill="#ff9d2e"/><path d="M24 10c2-6 8-7 12-6-1 5-6 7-12 6z" fill="#3fae62"/>', apple: '<path d="M24 14c-6-5-18-3-18 11 0 11 8 20 14 20 2 0 3-1 4-1s2 1 4 1c6 0 14-9 14-20 0-14-12-16-18-11z" fill="#e8442a"/><path d="M24 14V5" stroke="#7a4b2a" stroke-width="3"/>', berry: '<path d="M8 16c4-6 28-6 32 0 2 12-8 26-16 29C16 42 6 28 8 16z" fill="#e8344a"/><path d="M12 13l12 5 12-5-8-3-4-7-4 7z" fill="#3fae62"/><path d="M17 26h.1M31 26h.1M24 33h.1M24 23h.1" stroke="#ffe08a" stroke-width="3.5" stroke-linecap="round"/>', fish: '<path d="M4 25C12 10 28 10 36 25 28 40 12 40 4 25zM34 25l11-10v20z" fill="#4d9ad0"/><circle cx="13" cy="22" r="2.5" fill="#fff"/>', crab: '<ellipse cx="24" cy="29" rx="14" ry="10" fill="#e8442a"/><path d="M11 25C4 20 5 11 11 9l1 7 6-3M37 25c7-5 6-14 0-16l-1 7-6-3M13 36l-6 6M35 36l6 6M18 39l-3 6M30 39l3 6" stroke="#e8442a" stroke-width="4" fill="none" stroke-linecap="round"/>' };
const SYN = { '大根': 'root', 'ごぼう': 'earth', '里芋': 'earth', 'さつまいも': 'earth', '新じゃがいも': 'earth', 'れんこん': 'lotus', '長ねぎ': 'negi', 'みかん': 'orange', '柿': 'orange', 'りんご': 'apple', 'トマト': 'apple', 'いちご': 'berry', 'かに': 'crab', 'ぶり': 'fish', 'たら': 'fish', 'さけ': 'fish', 'さんま': 'fish', 'さば': 'fish', 'あじ': 'fish', 'いわし': 'fish', 'かつお': 'fish', 'たい': 'fish', 'さわら': 'fish', 'いさき': 'fish', 'うなぎ': 'fish' }, icon = k => `<svg viewBox="0 0 48 48" aria-hidden="true">${SYM[SYN[k] || 'leaf']}</svg>`;
// 店名と価格を押すと、その会社の公式チラシのページへ
const out = (c, h) => c.page && c.page !== '#' ? `<a class="out" href="${E(c.page)}" target="_blank" rel="noopener" title="${E(c.name)}の公式チラシを開く">${h}</a>` : h;
function table(L, P) {
  const cs = new Set(L.map(o => o[3])); if (S.cat && !cs.has(S.cat)) S.cat = '';
  $('cat').innerHTML = `<button type="button" data-k="" aria-pressed="${!S.cat}">すべて</button>` + D.cats.map(c => `<button type="button" data-k="${c[0]}" aria-pressed="${S.cat === c[0]}"${cs.has(c[0]) ? '' : ' disabled style="opacity:.45"'}>${c[1]}</button>`).join(''); $('cmp').checked = S.cmp;
  if (!P.length) { $('tb').innerHTML = `<p class="emp">${S.mode === 'area' ? 'この商圏には、価格を登録した店がまだありません。半径を広げるか、「チェーンで見る」を使ってください。' : '価格を登録したチェーンを選ぶと、ここに一覧が出ます。'}</p>`; return; }
  const w = kana(word), G = rows(L.filter(o => (!S.cat || o[3] === S.cat) && (!w || kana(o[4] + o[5]).includes(w)))).filter(g => !S.cmp || new Set(g.map(o => o[0])).size > 1);
  const show = D.cats.map(c => [c, G.filter(g => g[0][3] === c[0]).sort((a, b) => new Set(b.map(o => o[0])).size - new Set(a.map(o => o[0])).size)]).filter(x => x[1].length);
  $('tb').innerHTML = !show.length ? '<p class="emp">条件に合う商品がありません。日付か、しぼりこみを変えてみてください。</p>' : `<table style="min-width:${120 + P.length * 118}px"><thead><tr><th>商品</th>${P.map(c => `<th>${out(c, E(c.name))}<small>${n0(L.filter(o => o[0] === c.id).length)}品</small></th>`).join('')}</tr></thead><tbody>${show.map(([c, gs]) => `<tr class="cat"><td colspan="${P.length + 1}">${c[1]}</td></tr>` + gs.map(g => { const b = cheap(g); return `<tr><th scope="row">${E(g[0][4])}</th>${P.map(p => { const os = g.filter(o => o[0] === p.id); return `<td class="${b && os.some(o => b.has(o)) ? 'best' : ''}">${os.map(o => `<div class="o${b && b.has(o) ? ' w' : ''}">${price(o, p).replace(/<b>.*?<\/b>円/, s => out(p, s)).replace(/(円<\/a>|<\/b>円)(?= )/, `$1${b && b.has(o) ? '<span class="tag">割安</span>' : ''}`)}<p>${E(o[5])}<br><span class="sub">${E(o[6])}・${span(o)}</span></p>${o[10] && o[10] !== '酒' ? `<p class="c">${E(o[10])}</p>` : ''}</div>`).join('') || '<span class="sub">—</span>'}</td>`; }).join('')}</tr>`; }).join('')).join('')}</tbody></table>`;
}
// ---------- 地図 ----------
const fc = f => ({ type: 'FeatureCollection', features: f }), pt = (lo, la, p) => ({ type: 'Feature', properties: p, geometry: { type: 'Point', coordinates: [lo, la] } });
function circle() { const c = [], k = 111320 * Math.cos(S.lat * Math.PI / 180); for (let i = 0; i <= 72; i++) { const t = i * Math.PI / 36; c.push([S.lon + S.r * Math.cos(t) / k, S.lat + S.r * Math.sin(t) / 110950]); } return fc([{ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [c] } }]); }
const fit = () => { if (!map) return; const c = circle().features[0].geometry.coordinates[0]; map.fitBounds([[c[36][0], c[54][1]], [c[0][0], c[18][1]]], { padding: 24, duration: 0 }); };
async function initMap() {
  let st, plain = false; try { if (!PROD) throw 0; st = await fetch('https://tiles.openfreemap.org/styles/liberty', { signal: AbortSignal.timeout(10000) }).then(r => { if (!r.ok) throw 0; return r.json(); }); for (const l of st.layers) if (l.type === 'symbol' && l.layout && /name/.test(JSON.stringify(l.layout['text-field'] || ''))) l.layout['text-field'] = ['coalesce', ['get', 'name:ja'], ['get', 'name']]; }
  catch (e) { plain = true; st = { version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#eef4e4' } }] }; }
  map = new maplibregl.Map({ container: 'map', style: st, center: [S.lon, S.lat], zoom: 13, minZoom: 4, dragRotate: false, pitchWithRotate: false, cooperativeGestures: false, attributionControl: { compact: true } }); map.touchZoomRotate.disableRotation(); map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-left');
  map.on('load', () => {
    map.addSource('ci', { type: 'geojson', data: circle() }); map.addLayer({ id: 'cf', type: 'fill', source: 'ci', paint: { 'fill-color': '#16784a', 'fill-opacity': .08 } }); map.addLayer({ id: 'cl', type: 'line', source: 'ci', paint: { 'line-color': '#16784a', 'line-width': 2 } });
    map.addSource('st', { type: 'geojson', data: fc([]), attribution: '店舗 © OpenStreetMap' }); map.addLayer({ id: 'st', type: 'circle', source: 'st', paint: { 'circle-radius': ['case', ['==', ['get', 'on'], 1], 9, 6], 'circle-color': ['case', ['==', ['get', 'on'], 1], '#d4351c', '#8f8a7d'], 'circle-stroke-color': '#fff', 'circle-stroke-width': 2 } }); drawArea(); fit();
  });
  map.on('click', e => { const h = map.queryRenderedFeatures([[e.point.x - 8, e.point.y - 8], [e.point.x + 8, e.point.y + 8]], { layers: ['st'] }); if (h.length) { const q = near[h[0].properties.i], el = document.createElement('div'); el.className = 'pop'; el.innerHTML = `<b>${E(q.n)}</b><button type="button">チラシを見る</button>`; const p = new maplibregl.Popup({ offset: 12, focusAfterOpen: false }).setLngLat([q.lo, q.la]).setDOMContent(el).addTo(map); el.querySelector('button').onclick = () => { p.remove(); choose(q, true); }; return; } move(e.lngLat.lat, e.lngLat.lng, '選んだ場所'); });
  if (plain) map.on('moveend', () => { labs.forEach(m => m.remove()); labs = []; const b = map.getBounds(), put = []; for (const x of STN) { if (labs.length > 24) break; if (!b.contains([x[2], x[1]])) continue; const p = map.project([x[2], x[1]]); if (put.some(q => Math.abs(q.x - p.x) < 70 && Math.abs(q.y - p.y) < 18)) continue; put.push(p); const el = document.createElement('div'); el.className = 'lab'; el.textContent = x[0] + '駅'; labs.push(new maplibregl.Marker({ element: el }).setLngLat([x[2], x[1]]).addTo(map)); } });
}
function move(la, lo, n) { if (!kanto(la, lo)) { $('msg').textContent = OUT; return; } pick = null; S.lat = +la.toFixed(6); S.lon = +lo.toFixed(6); S.name = n; all = false; fit(); return stores(); }
const KJ = '〇一二三四五六七八九', kn = t => t.includes('十') ? ((a, b) => (a ? KJ.indexOf(a) : 1) * 10 + (b ? KJ.indexOf(b) : 0))(...t.split('十')) : KJ.indexOf(t);
const adr = s => nz(s).replace(/([一二三四五六七八九十]+)丁目/g, (_, t) => kn(t) + '丁目').replace(/(\d)[‐−ー–—ｰ―－](?=\d)/g, '$1-').replace(/^日本国?/, '').replace(/大字|^字/g, ''), AD = {}, ad = p => AD[p] || (AD[p] = J(`data/a/${p}.json`).catch(e => { delete AD[p]; throw e; }));
const pn = c => +c[0].slice(0, 2), KC = () => CITY.filter(c => pn(c) >= 8 && pn(c) <= 14);
// 郵便番号 → 町の位置
async function zip(q) { const t = q.normalize('NFKC').replace(/[〒\s]/g, '').replace(/[‐−ー–—ｰ―]/g, '-'); if (!/^\d{3}-?\d{4}$/.test(t)) return null; const z = t.replace('-', ''), m = await J(`data/z/${z.slice(0, 2)}.json`).catch(() => ({})), r = m[z]; return r ? [[r[0], r[1] / 1e4, r[2] / 1e4, r[0]]] : []; }
// 町名・丁目:rest の先頭に合う、いちばん長い町名を選ぶ
function towns(o, rest) {
  let b = null; const hit = (n, f) => { const k = adr(n); if (k && rest.startsWith(k) && (!b || k.length > b.k.length)) b = { k, n, f }; };
  for (let i = 0; i < o[0].length; i += 3) hit(o[0][i], () => [o[0][i], o[0][i + 1], o[0][i + 2]]);
  for (const n in o[1]) hit(n, () => { const l = o[1][n], g = /^(\d+)/.exec(rest.slice(adr(n).length)); let i = 0; if (g) for (let j = 0; j < l.length; j += 3) if (l[j] === +g[1]) i = j; return [g && l[i] === +g[1] ? n + l[i] + '丁目' : n, l[i + 1], l[i + 2]]; });
  return b && b.f();
}
async function address(q) {
  let s = adr(q), pf = 0; PREF.forEach((p, i) => { if (s.startsWith(p)) { pf = i + 1; s = s.slice(p.length); } }); if (pf && (pf < 8 || pf > 14)) return [];
  const L = KC().filter(c => !pf || pn(c) === pf), full = L.map(c => [c, [adr(c[1]), adr(c[1]).replace(/^.+?郡/, '')].find(k => s.startsWith(k))]).filter(x => x[1]).sort((a, b) => b[1].length - a[1].length); let W = full.length ? [full[0]] : [];
  if (!W.length) { const g = /^(.+?市)/.exec(s); if (g) W = L.filter(c => adr(c[1]).startsWith(g[1])).map(c => [c, g[1]]); }
  const out = []; for (const [c, k] of W) { const rest = s.slice(k.length); if (!rest) continue; const o = (await ad(pn(c)))[c[1]], t = o && towns(o, rest); if (t) out.push([PREF[pn(c) - 1] + c[1] + t[0], t[1] / 1e4, t[2] / 1e4, c[1] + t[0]]); }
  if (!out.length && full.length && s.length > full[0][1].length) { const c = full[0][0]; out.push([PREF[pn(c) - 1] + c[1] + 'の中心(町名が見つからないため)', c[2], c[3], c[1]]); }
  // 市区町村を省いて町名だけ入れたとき
  if (!out.length && !W.length && s.length > 1) for (const p of pf ? [pf] : [14, 13, 11, 12, 10, 9, 8]) { const a = await ad(p); for (const c in a) { const t = towns(a[c], s); if (t && adr(t[0]).replace(/\d+丁目$/, '') === s.replace(/\d.*$/, '')) out.push([PREF[p - 1] + c + t[0], t[1] / 1e4, t[2] / 1e4, c + t[0]]); } }
  return out.slice(0, 12);
}
async function find(q) {
  const z = await zip(q); if (z) return z;
  const s = nz(q), st = s.replace(/駅$/, ''), ct = x => { const c = cityOf(x[1], x[2]); return `${x[0]}駅(${PREF[+c[0].slice(0, 2) - 1]}${c[1]}付近)`; };
  const SL = STN.filter(x => nz(x[0]) === st).map(x => [ct(x), x[1], x[2], x[0] + '駅']); if (/駅$/.test(s) && SL.length) return SL;
  let o = [...SL, ...CITY.filter(c => { const f = nz(PREF[+c[0].slice(0, 2) - 1] + c[1]); return s.length > 1 && (f === s || nz(c[1]).startsWith(s) || nz(c[1]).replace(/^.+?郡/, '') === s); }).map(c => [PREF[+c[0].slice(0, 2) - 1] + c[1] + 'の中心', c[2], c[3], c[1]])];
  if (!o.length || !/[市区町村]$/.test(s)) { const a = await address(q).catch(() => []);
    // 本番では、国土地理院の検索で番地まで寄せる(町の位置から2km以内のときだけ使う)
    if (PROD && a.length === 1 && /\d/.test(s)) { const g = await J('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + encodeURIComponent(q)).catch(() => []), h = g.map(x => x.geometry.coordinates).find(c => Math.hypot((c[1] - a[0][1]) * 111, (c[0] - a[0][2]) * 90) < 2); if (h) { a[0][1] = h[1]; a[0][2] = h[0]; } }
    o = [...o, ...a]; }
  if (!o.length) o = STN.filter(x => st.length > 1 && nz(x[0]).startsWith(st)).slice(0, 8).map(x => [ct(x), x[1], x[2], x[0] + '駅']);
  return o;
}
// ---------- 操作 ----------
function bind(form, box, out, msg) {
  const go = x => { hits([]); box.value = ''; S.home = x[3]; S.mode = 'area'; move(x[1], x[2], x[3]); if (map) setTimeout(() => { map.resize(); fit(); }, 60); window.scrollTo(0, 0); };
  const hits = L => { out.innerHTML = ''; for (const x of L) { const b = document.createElement('button'); b.type = 'button'; b.textContent = x[0]; b.onclick = () => go(x); out.append(b); } };
  form.onsubmit = async e => { e.preventDefault(); const q = box.value.trim(); hits([]); if (!q) { msg.textContent = '郵便番号か市区町村を入れてください。'; return; } msg.textContent = '探しています…'; let r = []; try { r = await find(q); } catch (x) {} msg.textContent = ''; const all0 = r.length; r = r.filter(x => kanto(x[1], x[2])); if (!r.length) { msg.textContent = all0 ? OUT : 'その場所は見つかりませんでした。いまは関東(1都6県)だけに対応しています。郵便番号7けたか、「平塚市」のような市区町村名で入れてみてください。'; return; } r.length === 1 ? go(r[0]) : hits(r); };
}
bind($('sf'), $('q'), $('hits'), $('msg')); bind($('ff'), $('fq'), $('fh'), $('fm'));
// 現在地(商圏日販マップと同じ仕様)。座標はこの端末の中だけで使い、送らない
function here(msg) {
  const bs = [...document.querySelectorAll('.here')], end = t => { bs.forEach(b => b.disabled = false); msg().textContent = t; }; bs.forEach(b => b.disabled = true); msg().textContent = '現在地を調べています…';
  navigator.geolocation.getCurrentPosition(async p => {
    const { latitude: la, longitude: lo, accuracy: ac } = p.coords; if (!kanto(la, lo) || cityOf(la, lo)[2] && Math.hypot((cityOf(la, lo)[2] - la) * 111, (cityOf(la, lo)[3] - lo) * 90) > 60) return end('現在地が関東の外のようです。' + OUT);
    S.home = '現在地'; S.mode = 'area'; await move(la, lo, '現在地'); if (map) { map.resize(); fit(); } window.scrollTo(0, 0);
    end(ac > 300 ? `現在地は約${ac < 1000 ? n0(Math.ceil(ac / 100) * 100) + 'm' : (ac / 1000).toFixed(1) + 'km'}ずれている場合があります。違うときは、地図を押して直してください。` : '');
  }, e => end(e.code === 1 ? '現在地の利用が許可されていません。ブラウザの設定で位置情報を許可するか、郵便番号か市区町村で探してください。' : '現在地がわかりませんでした。もう一度押すか、郵便番号か市区町村で探してください。'), { enableHighAccuracy: true, timeout: 15000, maximumAge: 30000 });
}
document.querySelectorAll('.here').forEach(b => { b.hidden = !navigator.geolocation; b.onclick = () => here(() => S.home ? $('msg') : $('fm')); });
$('mf').onsubmit = e => { e.preventDefault(); const f = new FormData(e.target), m = { c: String(f.get('c')).trim(), k: String(f.get('k')).trim(), a: +f.get('a'), u: String(f.get('u')), p: Math.round(+f.get('p')), d: TODAY }; if (!m.c || !m.k || !(m.a > 0) || !(m.p > 0)) { $('mm').textContent = '店・商品・量・価格を入れてください。'; return; } if (S.my.length >= 50) S.my.shift(); S.my.push(m); $('mm').textContent = `${m.c}の${m.k}を、比較に入れました。`; e.target.k.value = e.target.p.value = ''; mine(); if (S.mode === 'area') stores(); else draw(); };
$('ml').onclick = e => { const b = e.target.closest('[data-i]'); if (b) { S.my.splice(+b.dataset.i, 1); mine(); stores(); } };
$('fcl').onclick = e => { const b = e.target.closest('button'); if (!b) return; const n = b.dataset.c; if (S.home && !ed) return goFc([n]); if (S.fc.includes(n)) S.fc = S.fc.filter(x => x !== n); else if (S.fc.length < 5) S.fc = [...S.fc, n]; else { $('fcm').textContent = '選べるのは5つまでです。どれかを外してください。'; return; } draw(); [...$('fcl').children].find(x => x.dataset.c === n)?.focus({ preventScroll: true }); };
$('fcq').oninput = drawFc; $('fcgo').onclick = () => goFc(S.fc); $('fce').onclick = () => { ed = !ed; $('fcq').value = ''; draw(); };
$('skip').onclick = () => { S.home = S.name; draw(); if (map) setTimeout(() => { map.resize(); fit(); }, 60); }; $('chg').onclick = () => { S.home = ''; pick = null; draw(); $('fq').focus(); };
$('favl').onclick = e => { const x = e.target.closest('[data-x]'), g = e.target.closest('[data-g]'); if (x) { S.fav.splice(+x.dataset.x, 1); draw(); } else if (g) { const f = S.fav[+g.dataset.g]; choose({ ...f, c: chainOf(f.n, +cityOf(f.la, f.lo)[0].slice(0, 2)) }, true); } };
$('rad').innerHTML = [1000, 2000, 3000, 5000, 10000].map(r => `<button type="button" data-r="${r}">${r < 1000 ? r + 'm' : r / 1000 + 'km'}</button>`).join('');
$('rad').onclick = e => { const b = e.target.closest('button'); if (b) { S.r = +b.dataset.r; all = false; fit(); stores(); } };
$('tab').onclick = e => { const b = e.target.closest('button'); if (b) { S.mode = b.dataset.m; draw(); if (S.mode === 'area' && map) { map.resize(); fit(); } } };
$('stl').onclick = e => { const t = e.target.closest('.star'); if (t) return star(near[+t.dataset.s]); const b = e.target.closest('.sn'); if (b) choose(near[+b.dataset.i], true); };
$('more').onclick = () => { all = !all; drawArea(); };
$('cl').onclick = e => { const b = e.target.closest('button'); if (!b) return; const n = b.dataset.c; if (S.ch.includes(n)) S.ch = S.ch.filter(x => x !== n); else if (S.ch.length >= 5) { $('cn').textContent = '選べるのは5つまでです。どれかを外してください。'; return; } else S.ch = [...S.ch, n]; draw(); };
$('cq').oninput = drawChain; $('day').onclick = e => { const b = e.target.closest('button'); if (b) { S.day = b.dataset.d; draw(); } };
$('cat').onclick = e => { const b = e.target.closest('button'); if (b) { S.cat = b.dataset.k; save(); table(offers(), picked()); } };
$('pq').oninput = e => { word = e.target.value.trim(); table(offers(), picked()); }; $('cmp').onchange = e => { S.cmp = e.target.checked; save(); table(offers(), picked()); };
(async () => {
  try {
    let c; [D, SEA, CHN, LNK, c, STN, SIX] = await Promise.all([J('data/offers.json'), J('data/season.json'), J('data/chains.json'), J('data/links.json'), J(SK + 'city.json'), J(SK + 'station.json'), PROD ? J(SK + 's/index.json') : J(SK + 'stores_food.json').then(o => { for (const k in o) chunk[k] = Promise.resolve(o[k]); return { f: [] }; })]); PREF = c.pref; CITY = c.city; if (PROD) { LNK = LNK.filter(l => l[4] !== 'ask'); const h = D.chains.filter(c => c.hold).map(c => c.id); D.chains = D.chains.filter(c => !c.hold); D.offers = D.offers.filter(o => !h.includes(o[0])); } D.chains.forEach(x => { x.rx = new RegExp(x.re); x.ox = x.only ? new RegExp(x.only) : null; }); LNK.forEach(l => { l.rx = new RegExp(l[1]); });
    try { const h = (await J('data/hist/index.json')).filter(d => new Date(D.updated) - new Date(d) >= 5 * 864e5).pop(); if (h) HIST = { d: h, rows: await J(`data/hist/${h}.json`) }; } catch (e) {}
    $('ofn').textContent = LNK.length; $('prn').textContent = D.chains.length; $('ofl').innerHTML = LNK.map(l => `<a href="${l[2]}" target="_blank" rel="noopener"><b>${E(l[0])}</b><span>${E(l[3] || '公式チラシへ')}</span><em class="${D.chains.some(c => c.name === l[0]) ? 'y' : ''}">${D.chains.some(c => c.name === l[0]) ? '価格も比べられる' : 'リンクだけ'}</em></a>`).join('');
  } catch (e) { $('msg').textContent = 'データを読み込めませんでした。ページを開き直してください。'; throw e; }
  mine(); $('mc').innerHTML = CHN.map(c => `<option value="${E(c[0])}">`).join(''); $('mk').innerHTML = [...new Set(D.offers.map(o => o[4]))].map(k => `<option value="${E(k)}">`).join('');
  const far = !kanto(S.lat, S.lon); if (far) { Object.assign(S, { lat: 35.3276, lon: 139.3495, r: 10000, name: '平塚駅' }); pick = null; }
  if (pick) pick.c = chainOf(pick.n, +cityOf(pick.la, pick.lo)[0].slice(0, 2)); await stores(); if (far) $('msg').textContent = OUT; if (pick) $('shop').scrollIntoView(); initMap().catch(e => { console.error(e); $('map').textContent = '地図を表示できませんでした。'; });
})();
