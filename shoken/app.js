'use strict';
// 商圏日販マップ by BizOrder 本体。データは data/ の中。作り方は build.py・spend.py
const $ = id => document.getElementById(id);
const E = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const J = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
const n0 = x => Math.round(x).toLocaleString('ja-JP');
const pc = (x, d = 1) => (isFinite(x) ? (x * 100).toFixed(d) : '0.0') + '%';
// 金額を「1億2,345万円」の形に
const yen = v => { v = Math.round(v); if (v < 1e4) return n0(v) + '円'; const m = Math.round(v / 1e4); if (m < 1e4) return (v < 1e5 ? (v / 1e4).toFixed(1) : n0(m)) + '万円'; const o = Math.floor(m / 1e4), r = m % 1e4; return n0(o) + '億' + (r ? n0(r) + '万' : '') + '円'; };

// ---------- 広告(ジョンが入れる)。空なら何も出ない ----------
// 例:{place:'mid', name:'広告名', html:'<a rel="sponsored" data-ad="広告名" href="...">...</a>'}
const ADS = [];
for (const el of document.querySelectorAll('.ads')) { const a = ADS.filter(x => x.place === el.dataset.place); if (a.length) { el.innerHTML = '<small>広告</small>' + a.map(x => x.html).join(''); el.hidden = false; } }

// 計測はBizOrderの上だけ
if (/(^|\.)bizorder\.jp$/.test(location.hostname)) {
  const id = 'G-ECQHBXRWXS'; window.dataLayer = window.dataLayer || []; window.gtag = function () { dataLayer.push(arguments); };
  const s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id; document.head.appendChild(s); gtag('js', new Date()); gtag('config', id);
  document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[rel~="sponsored"]'); if (a) gtag('event', 'ad_click', { ad_name: a.dataset.ad || '', ad_place: 'shoken', transport_type: 'beacon' }); }, true);
}
$('sis').insertAdjacentHTML('beforeend', [['BizOrder', '業界に合わせたビジネスニュース', 'https://bizorder.jp/'], ['BizFresh', '外食・小売・食品のニュース', 'https://bizorder.jp/fresh/'], ['ニュース用語図解', 'ニュースに出る言葉を、1日5問で', 'https://bizorder.jp/kotoba/'], ['BizOrder用語図解', 'フレームワークから会計・IT・心理まで500語', 'https://bizorder.jp/yougo/'], ['社会人MBA比較', 'MBA・ビジネススクールの学費・入試・講師', 'https://bizorder.jp/mba/'], ['教養図解', '歴史・思想・ことばを1日1話', 'https://bizorder.jp/kyoyo/'], ['運営者のnote', 'AIと一緒にアプリを作る記録', 'https://note.com/yamasan_2013']].map(s => `<a href="${s[2]}" target="_blank" rel="noopener"><b>${s[0]}</b><span>${s[1]}</span><span>›</span></a>`).join(''));

// ---------- 状態 ----------
const KEY = 'shoken-v1';
const S = { lat: 35.4658, lon: 139.6223, r: 1000, z: 14, reg: '', at: '', off: ['外食'], sh: '5', ds: '100', mode: 'sh', unit: 'hh', mon: '', own: {}, name: '', soff: [], sadd: [], sdel: [] };
try { const o = JSON.parse(localStorage.getItem(KEY) || '{}'); for (const k in S) if (typeof o[k] === typeof S[k] && (!Array.isArray(S[k]) || Array.isArray(o[k]))) S[k] = o[k]; } catch (e) {}
const HERE = '現在地'; if (S.name === HERE) S.name = '';   // 開き直したときは、もう現在地とは限らない
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
let CITY, COMP, PREF, SP, SPI, STN = [], chunk = {}, cur = null, online = true;
const NF = 13, RS = [500, 1000, 1500, 2000, 3000, 5000];
const say = t => { $('msg').textContent = t || ''; };

// ---------- マスのデータ ----------
function dec(d) {
  const b = atob(d.c), K = new Int32Array(d.n), V = new Uint16Array(d.n * NF); let p = 0, k = -1;
  const rd = () => { let v = 0, s = 0, c; do { c = b.charCodeAt(p++); v |= (c & 127) << s; s += 7; } while (c & 128); return v; };
  for (let i = 0; i < d.n; i++) { k += rd(); K[i] = k; for (let f = 0; f < NF; f++) V[i * NF + f] = rd(); }
  return { K, V, t: d.t };
}
let FILES = null, DN = null, AG = null, GR = null, CONF = { osm: true };
const TEST = !/(^|\.)bizorder\.jp$/.test(location.hostname);   // 確認用ページかどうか
const day = {};   // 昼間人口。約500mのマスごとに [来る人, 出ていく割合(千分率), 2020年の人口÷2025年の人口(千分率), 平均年齢×10]
function dday(d) {
  const b = atob(d.c), K = new Int32Array(d.n), I = new Uint32Array(d.n), O = new Uint16Array(25600), Q = new Uint16Array(25600), A = new Uint16Array(25600); let p = 0, k = -1;
  const rd = () => { let v = 0, s = 0, c; do { c = b.charCodeAt(p++); v |= (c & 127) << s; s += 7; } while (c & 128); return v; };
  for (let i = 0; i < d.n; i++) { k += rd(); K[i] = k; I[i] = rd(); O[k] = rd(); Q[k] = rd(); A[k] = rd(); } return { K, I, O, Q, A };
}
function loadDay(m) { return day[m] || (day[m] = (FILES.has(m) ? J('data/d/' + m + '.json').then(dday) : Promise.resolve(null)).then(c => { day[m].v = c; return c; }).catch(e => { delete day[m]; throw e; })); }
function load(m) { return chunk[m] || (chunk[m] = (FILES.has(m) ? J('data/m/' + m + '.json').then(dec) : Promise.resolve(null)).then(c => { chunk[m].v = c; return c; }).catch(e => { delete chunk[m]; throw e; })); }
const mm = (a, b) => String(a).padStart(2, '0') + String(b).padStart(2, '0');
function around(lat, lon, r) {
  const a = r / 111000, b = r / (111320 * Math.cos(lat * Math.PI / 180)), o = [];
  for (let i = Math.floor((lat - a) * 1.5); i <= Math.floor((lat + a) * 1.5); i++) for (let j = Math.floor(lon - b - 100); j <= Math.floor(lon + b - 100); j++) o.push(mm(i, j));
  return o;
}
const lower = (K, x) => { let a = 0, b = K.length; while (a < b) { const m = (a + b) >> 1; if (K[m] < x) a = m + 1; else b = m; } return a; };
// 円の中の合計。円にかかるマスは8×8の点で面積の割合を出す
function sum(lat, lon, r) {
  let dp = 0, p20 = 0, as = 0, an = 0; const out = new Float64Array(NF), ky = 110950, kx = 111320 * Math.cos(lat * Math.PI / 180), h = ky / 480, w = kx / 320, hd = Math.hypot(h, w) / 2;
  const part = (x, y, d) => { if (d > r + hd) return 0; if (d <= r - hd) return 1; let f = 0; for (let a = 0; a < 8; a++) for (let b = 0; b < 8; b++) if (Math.hypot(x + ((b + .5) / 8 - .5) * w, y + ((a + .5) / 8 - .5) * h) <= r) f++; return f / 64; };
  for (const m of around(lat, lon, r)) {
    const c = chunk[m] && chunk[m].v, D = day[m] && day[m].v; if (!c && !D) continue;
    const la0 = +m.slice(0, 2) / 1.5, lo0 = 100 + +m.slice(2), i0 = Math.max(0, Math.floor((lat - r / ky - la0) * 480)), i1 = Math.min(319, Math.floor((lat + r / ky - la0) * 480));
    if (D) for (let q = lower(D.K, (i0 >> 1) * 160); q < D.K.length && D.K[q] < ((i1 >> 1) + 1) * 160; q++) if (D.I[q]) for (let s = 0; s < 4; s++) {   // 働きに来る人・通学に来る人
      const i = (D.K[q] / 160 | 0) * 2 + (s >> 1), j = D.K[q] % 160 * 2 + (s & 1), y = (la0 + (i + .5) / 480 - lat) * ky, x = (lo0 + (j + .5) / 320 - lon) * kx;
      dp += D.I[q] / 4 * part(x, y, Math.hypot(x, y));
    }
    if (c) for (let i = i0; i <= i1; i++) {
      const j0 = Math.max(0, Math.floor((lon - r / kx - lo0) * 320)), j1 = Math.min(319, Math.floor((lon + r / kx - lo0) * 320));
      for (let q = lower(c.K, i * 320 + j0); q < c.K.length && c.K[q] <= i * 320 + j1; q++) {
        const j = c.K[q] - i * 320, y = (la0 + (i + .5) / 480 - lat) * ky, x = (lo0 + (j + .5) / 320 - lon) * kx, d = Math.hypot(x, y); let f;
        f = part(x, y, d); if (!f) continue; let t = 0;
        for (let k = 0; k < NF; k++) { const z = c.V[q * NF + k] * f; out[k] += z; if (k < 9) t += z; }
        const g = (i >> 1) * 160 + (j >> 1); if (D) { dp += t * (1 - D.O[g] / 1000); p20 += t * D.Q[g] / 1000; if (D.A[g]) { as += t * D.A[g] / 10; an += t; } } else { dp += t; p20 += t; }
      }
    }
  }
  const s = (a, b) => { let t = 0; for (let i = a; i <= b; i++) t += out[i]; return t; };
  return { v: out, day: dp, p20, age: an ? as / an : NaN, pop: s(0, 8), known: s(0, 7), a: [out[0], s(1, 5), s(6, 7), out[7]], hh: s(9, 12), one: out[9] };
}
function near(lat, lon) {
  let best = null, bd = 1e9; const kx = Math.cos(lat * Math.PI / 180);
  for (const m of around(lat, lon, 6000)) { const c = chunk[m] && chunk[m].v; if (c) for (const t of c.t) { const d = (t[2] - lat) ** 2 + ((t[3] - lon) * kx) ** 2; if (d < bd) { bd = d; best = t; } } }
  return best;
}

// ---------- 支出 ----------
const ORDER2 = {};
function regionOf(code) {   // 市区町村コード → 家計調査の市。政令市は自分の市、ほかは県庁所在市
  const p = code.slice(0, 2), k = code.slice(0, 4), map = { '1413': '14130', '1415': '14150', '2213': '22130', '2714': '27140', '4010': '40100' };
  if (map[k]) return map[k];
  return SP.two.find(t => t[0].startsWith(p) && !Object.values(map).includes(t[0]))[0];
}
const ZONE = p => p <= 7 ? '北海道・東北地方' : p <= 14 || p === 19 || p === 20 ? '関東地方' : p <= 24 ? '北陸・東海地方' : p <= 30 ? '近畿地方' : p <= 39 ? '中国・四国地方' : '九州・沖縄地方';
const ZONE2 = { '北海道地方': '北海道・東北地方', '東北地方': '北海道・東北地方', '関東地方': '関東地方', '北陸地方': '北陸・東海地方', '東海地方': '北陸・東海地方', '近畿地方': '近畿地方', '中国地方': '中国・四国地方', '四国地方': '中国・四国地方', '九州地方': '九州・沖縄地方', '沖縄地方': '九州・沖縄地方' };
// 市区町村の一覧。政令市の区は1つの市にまとめる
const GN = c => c[1].replace(/^(.+?市).+区$/, '$1');
const GK = c => c[0].slice(0, 2) + GN(c);
function towns(p) { const m = new Map(); for (const c of CITY) if (c[0].startsWith(p) && !m.has(GK(c))) m.set(GK(c), c); return m; }
// その市区町村で使う数字。own=家計調査の市の数字 / ratio=県庁所在市の数字×地域の差(全国家計構造調査) / proxy=県庁所在市で代用
function source(c) {
  const b = SP.two.find(t => t[0] === regionOf(c[0])), n = GN(c), p = c[0].slice(0, 2);
  if (b[1] === n || (b[0] === '13100' && +c[0] < 13200)) return { two: b, name: n, kind: 'own', opt: b[1] === n ? n : `${n}(${b[1]}の数字)`, by: b[1] };
  const u = SP.ratio[c[0]], z = p + SP.zone[p + n], v = SP.ratio[z], q = u && u[0] >= 50 ? u : v && v[0] >= 50 ? v : null;
  if (!q) return { two: b, name: n, kind: 'proxy', opt: `${n}(${b[1]}の数字で代用)`, by: b[1] };
  const T = b[2][SPI['消費支出']], F = b[2][SPI['食料']], f = q[2] / 1000, o = (T * q[1] / 1000 - F * f) / (T - F), other = new Set([...SP.major.filter(x => x !== '食料'), ...SP.daily]);
  const w = SP.names.map((x, i) => x === '消費支出' ? T * q[1] / 1000 : b[2][i] * (other.has(x) ? o : f)), zn = q === u ? '' : SP.zname[z];
  return { two: [c[0], n, w], name: n, base: b, kind: 'ratio', n: q[0], d: q[2] / 10 - 100, zn, opt: zn ? `${n}(「${zn}」で推計)` : `${n}(推計)`, by: b[1] };
}
function spend() {
  const c = cur.t && CITY[cur.t[0]];
  let q = null; if (S.reg.startsWith('=')) { const t = SP.two.find(x => x[1] === S.reg.slice(1)); if (t) q = { two: t, name: t[1], kind: 'area' }; } else if (S.reg) { const m = towns(S.reg.slice(0, 2)); if (m.has(S.reg)) q = source(m.get(S.reg)); }
  if (!q) q = c ? source(c) : { two: SP.two[0], name: '全国', kind: 'area' };
  const two = q.two, z = two[0] ? ZONE(+two[0].slice(0, 2)) : ZONE2[two[1]] || '全国', one = SP.one.find(t => t[1] === z);
  return { two, one, q, get: n => [two[2][SPI[n]], one[2][SPI[n]]] };
}
const TERM = () => SP.term || '2025年の平均';   // 支出の期間。毎月 tools/update_shoken_spend.py が書きかえる
const mk = (sp, n, a) => { const [x, y] = sp.get(n); return x * (a.hh - a.one) + y * a.one; };   // 商圏全体・月

// ---------- 表示 ----------
const NAT = {};
const bar = (l, s, v, tot, max, unit, nat, cy) => `<div class="bar"><span>${l}${s ? `<small>${s}</small>` : ''}</span><span class="t"><i style="width:${max ? v / max * 100 : 0}%"></i>${nat ? `<u style="left:${nat / max * tot * 100}%"></u>` : ''}</span><span class="v"><b>${n0(v)}</b>${unit}<small>${pc(tot ? v / tot : 0)}</small></span>${cy === undefined ? '' : `<span class="cy" style="width:${max ? Math.min(100, cy * tot / max * 100) : 0}%"></span><span class="cv">${pc(cy)}</span>`}</div>`;
function draw() {
  if (!cur) return; const a = cur.a, t = cur.t, sp = spend(), per = a.hh || 1;
  const where = t ? PREF[+CITY[t[0]][0].slice(0, 2) - 1] + CITY[t[0]][1] + t[1] + ' 付近' : '人の住む町から離れた場所';
  $('place').innerHTML = `${E(S.name ? S.name : where)} から半径${n0(S.r)}m<small>${S.name && t ? E(where) + '。' : ''}ピンは動かせます。地図を押しても移動します。</small>`;
  const sg = x => (x > 0 ? '+' : x < 0 ? '-' : '±') + Math.abs(x).toFixed(1) + '%', tn = t ? t[0] : -1, wn = t ? E(CITY[tn][1]) : '', gr = a.p20 >= 1 ? (a.pop / a.p20 - 1) * 100 : NaN, few = a.pop < 1;
  $('kpi').innerHTML = [['夜間人口(住んでいる人)', n0(a.pop), '人'], ['昼間人口(昼にいる人)', n0(a.day), '人'],
    ['人口の増減(5年間)', isFinite(gr) && !few ? sg(gr) : '—', isFinite(gr) && !few ? `約${n0(Math.abs(a.pop - a.p20))}人${a.pop >= a.p20 ? '増' : '減'}` : '', t && GR[tn] !== null ? `${wn}は${sg(GR[tn])}` : ''],
    ['平均年齢', few || !isFinite(a.age) ? '—' : a.age.toFixed(1), few || !isFinite(a.age) ? '' : '歳', t && AG[tn] ? `${wn}は${AG[tn].toFixed(1)}歳` : ''],
    ['世帯数', n0(a.hh), '世帯'], ['単身世帯', n0(a.one), `世帯(${pc(a.one / per)})`], ['1世帯の人数', a.hh ? (hhPeople(a) / a.hh).toFixed(2) : '0', '人'], ['昼間人口÷夜間人口', few ? '—' : n0(a.day / a.pop * 100), few ? '' : '%', t && DN[tn] ? `${E(DN[tn][1] || CITY[tn][1])}は${DN[tn][0].toFixed(0)}%(2020年)` : '']].map(k => `<div><span>${k[0]}</span><b class="num">${k[1]}</b><em>${k[2]}</em>${k[3] ? `<small>${k[3]}</small>` : ''}</div>`).join('');
  // 市区町村の割合。c8=年齢8区分 / c4=世帯の人数
  const cc = t ? COMP[t[0]] : null, sm = (x, i, j) => x.slice(i, j).reduce((p, q) => p + q, 0), ck = cc && sm(cc, 0, 8), ch = cc && sm(cc, 8, 12), cn = t ? CITY[t[0]][1] : '';
  const c8 = cc ? cc.slice(0, 8).map(x => x / ck) : [], c4 = cc ? cc.slice(8).map(x => x / ch) : [], c3 = cc ? [c8[0], sm(c8, 1, 6), c8[6] + c8[7], c8[7]] : [];
  const key = nat => `<i class="k1"></i>この商圏${cc ? `<i class="k2"></i>${E(cn)}の平均` : ''}${nat ? '<i class="k3"></i>全国の平均' : ''}`;
  for (const e of document.querySelectorAll('.key')) e.innerHTML = key(e.dataset.n);
  const mdn = Math.max(a.pop, a.day, 1), b0 = (l, s, v) => bar(l, s, v, 0, mdn, '人').replace(/<small>[\d.]+%<\/small><\/span>$|<small>0\.0%<\/small>/, m => m.endsWith('</span>') ? '</span>' : '');
  $('dn').innerHTML = b0('夜間人口', '住んでいる人', a.pop) + b0('昼間人口', '昼にいる人', a.day);
  $('dt').textContent = a.pop < 1 ? '' : a.day > a.pop * 1.05 ? '働く人や学生が、外から集まる商圏です。平日の昼の買い物も見こめます。' : a.day < a.pop * .95 ? '昼は外へ働きに出る人が多い、住宅地の商圏です。夕方と休日の買い物が中心になりやすい所です。' : '昼と夜の人数が、ほぼ同じ商圏です。';
  const k3 = Math.max(...a.a.slice(0, 3), ...NAT.a.slice(0, 3).map(x => x * a.known), ...c3.slice(0, 3).map(x => x * a.known), 1);
  $('age3').innerHTML = [['年少人口', '0〜14歳'], ['生産年齢人口', '15〜64歳'], ['老年人口', '65歳以上'], ['うち75歳以上', '']].map((l, i) => bar(l[0], l[1], a.a[i], a.known, k3, '人', NAT.a[i], c3[i])).join('');
  const b8 = [...a.v.slice(0, 8)], m8 = Math.max(...b8, ...c8.map(x => x * a.known), 1);
  $('age8').innerHTML = ['0〜14歳', '15〜24歳', '25〜34歳', '35〜44歳', '45〜54歳', '55〜64歳', '65〜74歳', '75歳以上'].map((l, i) => bar(l, '', b8[i], a.known, m8, '人', 0, c8[i])).join('');
  const h4 = [...a.v.slice(9, 13)], m4 = Math.max(...h4, ...c4.map(x => x * a.hh), 1);
  $('hh').innerHTML = ['1人(単身)', '2人', '3人', '4人以上'].map((l, i) => bar(l, '', h4[i], a.hh, m4, '世帯', 0, c4[i])).join('');

  // ②
  const food = mk(sp, '食料', a), all = mk(sp, '消費支出', a);
  $('flead').innerHTML = `1世帯あたり 月<b>${n0(food / per)}円</b><br>1日あたり${n0(food / per * 12 / 365)}円。消費支出の${pc(all ? food / all : 0)}です。<small>商圏全体では月${yen(food)}(${n0(a.hh)}世帯の合計)</small>`;
  const opt = $('reg'), c = t && CITY[t[0]], o = (v, l) => `<option value="${E(v)}">${E(l)}</option>`;
  const home = c ? c[0].slice(0, 2) : '', pv = S.reg.startsWith('=') || (!S.reg && !c) ? '=' : S.reg ? S.reg.slice(0, 2) : home;
  $('regp').innerHTML = PREF.map((x, i) => { const v = String(i + 1).padStart(2, '0'); return o(v, x + (v === home ? '(この場所)' : '')); }).join('') + o('=', '全国・地方の平均'); $('regp').value = pv;
  opt.innerHTML = pv === '=' ? SP.two.filter(x => !x[0]).map(x => o('=' + x[1], x[1])).join('') : [...towns(pv)].map(([k, x]) => c && k === GK(c) ? [0, o('', source(x).opt + '(この場所)')] : [1, o(k, source(x).opt)]).sort((x, y) => x[0] - y[0]).map(x => x[1]).join('');
  $('rn').textContent = { own: `${sp.q.by}の数字です(${TERM()})。`, area: `${sp.q.name}の平均です(${TERM()})。`, proxy: `${sp.q.name}の数字は、調査した世帯が少なすぎるため、${sp.q.by}の数字を使っています(${TERM()})。`, ratio: `推計です。${sp.q.by}の数字(${TERM()})に、2024年の調査でわかった${sp.q.zn ? `「${sp.q.zn}」(${sp.q.name}を含む地域)` : sp.q.name}との差(食料は${sp.q.by}より${Math.abs(sp.q.d) < .05 ? '差なし' : Math.abs(sp.q.d).toFixed(1) + '%' + (sp.q.d > 0 ? '多い' : '少ない')})を掛けました。調べたのは約${sp.q.n}世帯です。` }[sp.q.kind];
  opt.value = S.reg || (pv === '=' ? '=全国' : '');
  // 1世帯あたり と 商圏全体 の切り替え(この表だけ)
  const whole = S.unit === 'all', amt = v => whole ? `<b>${yen(v).replace(/円$/, '')}</b>円` : `<b>${n0(v / per)}</b>円`;
  for (const b of $('unit').children) b.setAttribute('aria-pressed', String((b.dataset.u === 'all') === whole)); $('ih').textContent = whole ? '商圏全体・月' : '1世帯あたり・月';
  const tr = (n, c, mx, k) => { const v = mk(sp, n, a); return `<tr class="${c}"><td>${NM(n, k)}${c ? '' : `<span class="m" style="width:${mx ? v / mx * 100 : 0}%"></span>`}</td><td>${amt(v)}</td><td>${pc(food ? v / food : 0)}</td><td>${pc(all ? v / all : 0)}</td></tr>`; };
  const mx = Math.max(...SP.groups.map(g => mk(sp, g[0], a)));
  $('items').tBodies[0].innerHTML = SP.groups.map(g => tr(g[0], '', mx, g[1].length) + (XG.has(g[0]) ? g[1].map(x => tr(x, 's')).join('') : '')).join('');
  $('items').tFoot.innerHTML = `<tr><td>食料の合計</td><td>${amt(food)}</td><td>100%</td><td>${pc(all ? food / all : 0)}</td></tr>`;
  const mj = SP.major.map(n => [n, mk(sp, n, a) / per]), mjm = Math.max(...mj.map(x => x[1]), 1), tot = all / per;
  $('major').innerHTML = mj.map(x => bar(x[0], '', x[1], tot, mjm, '円')).join('') + `<p class="sub">合計 ${n0(tot)}円。2人以上の世帯は${E(sp.q.kind === 'proxy' ? sp.q.by : sp.two[1])}、1人の世帯は${E(sp.one[1])}の数字です。</p>`;
  goal(); drawM();
}
// 一般世帯の人数の目安(4人以上は全国平均の4.40人で計算)
const hhPeople = a => a.v[9] + a.v[10] * 2 + a.v[11] * 3 + a.v[12] * 4.40;
const numv = id => { const v = parseFloat($(id).value.normalize('NFKC').replace(/,/g, '')); return isFinite(v) && v >= 0 ? v : null; };
const selItems = () => [...SP.groups.map(g => g[0]), ...SP.daily].filter(n => !S.off.includes(n));
const DAYV = v => v * 12 / 365;
function goal() {
  const a = cur.a, sp = spend(), it = selItems(), day = x => it.reduce((s, n) => s + DAYV(mk(sp, n, x)), 0), m = day(a), sh = numv('sh'), ds = numv('ds');
  $('mk').innerHTML = `チェックした項目の支出 1世帯あたり 月<b>${n0(m / (a.hh || 1) * 365 / 12)}円</b><small>1日あたり${n0(m / (a.hh || 1))}円</small>`;
  $('o1').textContent = sh === null ? '—' : yen(m * sh / 100);
  $('p1').textContent = sh === null ? 'シェアを数字で入れてください。' : `1世帯${n0(m / (a.hh || 1))}円 × ${n0(a.hh)}世帯 × ${sh}%。月にすると${yen(m * sh / 100 * 365 / 12)}です。`;
  const need = m ? ds * 1e4 / m : NaN;
  $('o2').textContent = ds === null || !m ? '—' : pc(need, need < .1 ? 2 : 1);
  $('p2').textContent = ds === null ? '日販を数字で入れてください。' : !m ? '商圏の支出がないため計算できません。' : need > 1 ? '商圏の支出を超えています。半径を広げるか、日販を見直してください。' : `1世帯あたり1日${n0(ds * 1e4 / (a.hh || 1))}円の買い物にあたります。`;
  const bs = S.mode !== 'ds'; for (const b of $('mode').children) b.setAttribute('aria-pressed', String(b.dataset.m === (bs ? 'sh' : 'ds'))); $('gs').hidden = !bs; $('gd').hidden = bs;
  $('rs').textContent = bs ? `シェア${sh ?? '—'}%を取るときの、自分の店の1日の売上です。` : `自分の店で1日${ds ?? '—'}万円を売るときに、必要なシェアです。`;
  $('r1').textContent = bs ? '自分の店の日販' : '必要なシェア';
  $('rt').tBodies[0].innerHTML = cur.rs.map(([r, x]) => { const d = day(x), q = d ? ds * 1e4 / d : NaN; return `<tr class="${r === S.r ? 'now' : ''}"><td>${r < 1000 ? r + 'm' : r / 1000 + 'km'}</td><td>${n0(x.pop)}人</td><td>${n0(x.hh)}</td><td><b>${bs ? (sh === null ? '—' : yen(d * sh / 100)) : ds === null || !d ? '—' : q > 1 ? '100%超' : pc(q)}</b></td></tr>`; }).join('');
  const rate = bs ? (sh === null ? null : sh / 100) : ds === null || !m ? null : need;
  $('cs').textContent = `${bs ? `シェア${sh ?? '—'}%` : `日販${ds ?? '—'}万円`}を、どの項目でも同じ割合で取れた場合です。`;
  $('ct').tBodies[0].innerHTML = it.map(n => { const d = DAYV(mk(sp, n, a)); return `<tr><td>${n}</td><td>${n0(d / (a.hh || 1))}円</td><td>${rate === null ? '—' : yen(d * rate)}</td></tr>`; }).join('');
}

// ---------- 直近12か月の表・自店のシェア・エクセル ----------
// 2人以上の世帯=家計調査のその月の数字。1人の世帯は月の数字がないので、年平均を2人以上の世帯と同じ月ごとの動きで割りふる
let MON = null, tab = 'a'; const XG = new Set();   // XG=内訳を開いている項目
const mkey = m => m[0] + '-' + String(m[1]).padStart(2, '0'), mname = m => `${m[0]}年${m[1]}月`;
function mval(sp, n, k, a) { const i = SPI[n], base = sp.q.base || sp.two, b = base[2][i], r = k < 0 ? 1 : b ? MON.two[SP.two.indexOf(base)][k][i] / b : 0; return r * mk(sp, n, a); }   // 商圏全体・その月。k=-1は12か月の平均
const TOP = () => [...SP.groups.map(g => g[0]), ...SP.daily];
const rowsM = () => [...SP.groups.flatMap(g => [[g[0], 0, g[1].length], ...(XG.has(g[0]) ? g[1].map(x => [x, 1]) : [])]), ['食料', 2], ...SP.daily.map(x => [x, 0])];
const NM = (n, k) => k ? `<button type="button" class="xb" data-g="${n}" aria-expanded="${XG.has(n)}">${n}</button>` : LAB(n);
const LAB = n => n === '食料' ? '食料の合計' : n;
const ownv = (k, n) => { const o = S.own[k]; if (!o || o[n] === undefined || o[n] === '') return null; const v = parseFloat(String(o[n]).normalize('NFKC').replace(/,/g, '')); return isFinite(v) && v >= 0 ? v : null; };
const shp = x => x > 1 ? '100%超' : pc(x, x < .1 ? 2 : 1);
const XN = () => SP.groups.filter(g => g[1].length).length;
function drawM() {
  $('mall').textContent = XG.size < XN() ? '＋ 内訳をすべて開く' : '− 内訳をすべて閉じる';
  if (tab === 'a' || !MON || !cur) return; const a = cur.a, sp = spend(), per = a.hh || 1, all = S.unit === 'all', M = MON.months, f = v => all ? yen(v).replace(/円$/, '') : n0(v / per);
  $('mnote').textContent = `${sp.q.name}・${all ? '商圏全体' : '1世帯あたり'}・1か月の金額(円)。左が新しい月です。1人の世帯は月ごとの公表がないため、年の平均を同じ月ごとの動きで割りふった推計です。${sp.q.kind === 'ratio' ? `${sp.q.by}の月ごとの数字から推計しています。` : ''}`;
  $('mt').innerHTML = `<thead><tr><th>項目</th>${M.map(m => `<th>${m[0]}年<br>${m[1]}月</th>`).join('')}<th>12か月の<br>平均</th></tr></thead><tbody>${rowsM().map(([n, c, k]) => `<tr class="${['', 's', 'sum'][c]}"><td>${NM(n, k)}</td>${M.map((m, k) => `<td>${f(mval(sp, n, k, a))}</td>`).join('')}<td>${f(mval(sp, n, -1, a))}</td></tr>`).join('')}</tbody>`;
  if (S.mon !== 'avg' && !M.some(m => mkey(m) === S.mon)) S.mon = mkey(M[0]);
  $('msel').innerHTML = M.map(m => `<option value="${mkey(m)}">${mname(m)}</option>`).join('') + '<option value="avg">12か月の平均</option>'; $('msel').value = S.mon;
  $('ot').innerHTML = `<thead><tr><th>項目</th><th>自店の売上<br>(万円・月)</th><th>商圏の支出<br>(月)</th><th>自店の<br>シェア</th></tr></thead><tbody>${rowsM().filter(r => r[1] !== 2).map(([n, c, k]) => `<tr class="${c ? 's' : ''}" data-n="${n}"><td>${NM(n, k)}</td><td><input type="text" inputmode="decimal" autocomplete="off" aria-label="${n}の自店の売上(万円)" value="${E((S.own[S.mon] || {})[n] || '')}"></td><td></td><td></td></tr>`).join('')}</tbody><tfoot><tr><td>入れた項目の合計</td><td></td><td></td><td></td></tr></tfoot>`;
  share();
}
function share() {
  const a = cur.a, sp = spend(), k = S.mon === 'avg' ? -1 : MON.months.findIndex(m => mkey(m) === S.mon); let so = 0, sm = 0;
  for (const tr of $('ot').tBodies[0].rows) { const n = tr.dataset.n, m = mval(sp, n, k, a), v = ownv(S.mon, n); tr.cells[2].textContent = yen(m); tr.cells[3].innerHTML = v === null ? '—' : m ? `<b>${shp(v * 1e4 / m)}</b>` : '—'; if (v !== null && !tr.className) { so += v * 1e4; sm += m; } }
  const f = $('ot').tFoot.rows[0]; f.cells[1].textContent = sm ? yen(so) : '—'; f.cells[2].textContent = sm ? yen(sm) : '—'; f.cells[3].innerHTML = sm ? `<b>${shp(so / sm)}</b>` : '—';
}
async function loadM() { if (MON) return true; $('mst').textContent = '読み込んでいます…'; try { const r = await fetch('data/spend_m.json', { cache: 'no-cache' }); if (!r.ok) throw 0; MON = await r.json(); $('mst').textContent = ''; return true; } catch (e) { $('mst').textContent = 'データを読み込めませんでした。もう一度押してください。'; return false; } }
async function setTab(t) {
  tab = t; for (const b of $('tabs').children) { const on = b.dataset.t === t; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; }
  for (const x of ['a', 'm', 's']) $('t' + x).hidden = x !== t || (x !== 'a' && !MON); $('unit').hidden = t === 's'; if (t === 'a') $('mst').textContent = '';
  if (t !== 'a' && await loadM() && tab === t) { $('t' + t).hidden = false; drawM(); }
}
$('tabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setTab(b.dataset.t); });
$('tabs').addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: 2 }[e.key]; if (!d) return; e.preventDefault(); const t = ['a', 'm', 's'][(['a', 'm', 's'].indexOf(tab) + d) % 3]; setTab(t); $('tabs').querySelector(`[data-t=${t}]`).focus({ preventScroll: true }); });
for (const id of ['items', 'mt', 'ot']) $(id).addEventListener('click', e => { const b = e.target.closest('.xb'); if (!b) return; const g = b.dataset.g; XG.has(g) ? XG.delete(g) : XG.add(g); draw(); const f = $(id).querySelector(`.xb[data-g="${g}"]`); if (f) f.focus({ preventScroll: true }); });
$('mall').addEventListener('click', () => { if (!cur) return; const all = XG.size < XN(); XG.clear(); if (all) for (const g of SP.groups) if (g[1].length) XG.add(g[0]); draw(); });
$('msel').addEventListener('change', e => { S.mon = e.target.value; save(); drawM(); });
$('ot').addEventListener('input', e => { const n = e.target.closest('tr').dataset.n, o = S.own[S.mon] || (S.own[S.mon] = {}); if (e.target.value.trim()) o[n] = e.target.value.trim(); else delete o[n]; save(); share(); });
$('oclr').addEventListener('click', () => { delete S.own[S.mon]; save(); drawM(); });

// エクセル(.xlsx)を、この端末の中で作る。外には何も送らない
const CRC = (() => { const t = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[i] = c; } return b => { let c = -1; for (const x of b) c = t[(c ^ x) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; }; })();
function zip(files) {
  const te = new TextEncoder(), out = [], cd = []; let off = 0; const D = new Date(), dt = (D.getHours() << 11) | (D.getMinutes() << 5), dd = ((D.getFullYear() - 1980) << 9) | ((D.getMonth() + 1) << 5) | D.getDate();
  const hd = (sig, n, b, crc, extra) => { const u = new Uint8Array(sig === 0x04034b50 ? 30 : 46), v = new DataView(u.buffer); v.setUint32(0, sig, true); let p = 4; if (sig !== 0x04034b50) { v.setUint16(p, 20, true); p += 2; } v.setUint16(p, 20, true); v.setUint16(p + 2, 0x800, true); v.setUint16(p + 6, dt, true); v.setUint16(p + 8, dd, true); v.setUint32(p + 10, crc, true); v.setUint32(p + 14, b.length, true); v.setUint32(p + 18, b.length, true); v.setUint16(p + 22, n.length, true); if (extra !== undefined) v.setUint32(42, extra, true); return u; };
  for (const [name, txt] of files) { const n = te.encode(name), b = te.encode(txt), c = CRC(b); out.push(hd(0x04034b50, n, b, c), n, b); cd.push(hd(0x02014b50, n, b, c, off), n); off += 30 + n.length + b.length; }
  const cl = cd.reduce((s, x) => s + x.length, 0), e = new Uint8Array(22), v = new DataView(e.buffer); v.setUint32(0, 0x06054b50, true); v.setUint16(8, files.length, true); v.setUint16(10, files.length, true); v.setUint32(12, cl, true); v.setUint32(16, off, true);
  return new Blob([...out, ...cd, e], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
}
const CN = i => { let s = ''; for (i++; i; i = Math.floor((i - 1) / 26)) s = String.fromCharCode(65 + (i - 1) % 26) + s; return s; };
// セル:文字列 / {v:数, s:見た目, f:式}。見た目 0ふつう 1見出し 2金額 3入力欄 4割合 5太字 6太字の金額 7太字の割合 8題
function sheetXml(rows, cols, fr) {
  const cell = (c, r, i) => { const p = CN(i) + (r + 1); if (c === null || c === undefined || c === '') return ''; if (typeof c === 'string') c = { t: c }; const s = c.s ? ` s="${c.s}"` : ''; if (c.t !== undefined) return `<c r="${p}"${s} t="inlineStr"><is><t xml:space="preserve">${E(c.t)}</t></is></c>`; if (c.f) return typeof c.v === 'number' ? `<c r="${p}"${s}><f>${E(c.f)}</f><v>${c.v}</v></c>` : `<c r="${p}"${s} t="str"><f>${E(c.f)}</f><v></v></c>`; return c.v === null || c.v === undefined ? `<c r="${p}"${s}/>` : `<c r="${p}"${s}><v>${c.v}</v></c>`; };
  return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0">${fr ? `<pane xSplit="1" ySplit="${fr}" topLeftCell="B${fr + 1}" activePane="bottomRight" state="frozen"/>` : ''}</sheetView></sheetViews><cols>${cols.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r.map((c, j) => cell(c, i, j)).join('')}</row>`).join('')}</sheetData></worksheet>`;
}
function xlsx() {
  const a = cur.a, sp = spend(), per = a.hh || 1, M = MON.months, L = SP.groups.flatMap(g => [[g[0], 0], ...g[1].map(x => [x, 1])]).concat([['食料', 2]], SP.daily.map(x => [x, 0])), R0 = 4, last = CN(M.length), T = { v: 0 };
  const hdr = x => [{ t: '項目', s: 1 }, ...M.map(m => ({ t: mname(m), s: 1 })), { t: x, s: 1 }], nm = ([n, c]) => ({ t: (c === 1 ? '　' : '') + LAB(n), s: c === 1 ? 0 : 5 }), W = [24, ...M.map(() => 14), 15], place = $('place').firstChild.textContent;
  const amt = d => L.map(([n, c]) => [nm([n, c]), ...M.map((m, k) => ({ v: Math.round(mval(sp, n, k, a) / d), s: c === 1 ? 2 : 6 })), null]).map((r, i) => { r[M.length + 1] = { f: `AVERAGE(B${R0 + 1 + i}:${last}${R0 + 1 + i})`, v: r.slice(1, M.length + 1).reduce((s, x) => s + x.v, 0) / M.length, s: L[i][1] === 1 ? 2 : 6 }; return r; });
  const top = (t, s) => [[{ t, s: 8 }], [s], [], hdr(t.includes('売上') || t.includes('シェア') ? '12か月の合計' : '12か月の平均')], tot = i => L.findIndex(x => x[0] === '食料') === i, gi = L.map((x, i) => [x, i]).filter(([x]) => x[1] === 0 && !SP.daily.includes(x[0])).map(([, i]) => i);
  const own = L.map(([n, c], i) => { const r = R0 + 1 + i, vs = M.map(m => tot(i) ? null : ownv(mkey(m), n)); return [nm([n, c]), ...vs.map((v, k) => tot(i) ? { f: `IF(COUNT(${gi.map(g => CN(k + 1) + (R0 + 1 + g)).join(',')})=0,"",SUM(${gi.map(g => CN(k + 1) + (R0 + 1 + g)).join(',')}))`, v: (t => t.length ? t.reduce((s, x) => s + x, 0) : null)(gi.map(g => ownv(mkey(M[k]), L[g][0])).filter(x => x !== null)), s: 6 } : { v, s: 3 }), { f: `IF(COUNT(B${r}:${last}${r})=0,"",SUM(B${r}:${last}${r}))`, v: tot(i) ? null : (t => t.length ? t.reduce((s, x) => s + x, 0) : null)(vs.filter(x => x !== null)), s: 6 }]; });
  const tr = L.findIndex(x => x[0] === '食料'), tv = own[tr].slice(1, M.length + 1).map(x => x.v).filter(x => typeof x === 'number'); own[tr][M.length + 1].v = tv.length ? tv.reduce((s, x) => s + x, 0) : null;
  const mall = amt(1), O = "'自店の売上'!", K = "'支出(商圏全体)'!";
  // 合計のシェアは、売上を入れた項目・月の支出だけで割る
  const shr = L.map(([n, c], i) => { const r = R0 + 1 + i, st = c === 1 ? 4 : 7; return [nm([n, c]), ...M.map((m, k) => { const p = CN(k + 1); if (tot(i)) { const num = gi.map(g => `N(${O}${p}${R0 + 1 + g})`).join('+'), den = gi.map(g => `IF(${O}${p}${R0 + 1 + g}="",0,${K}${p}${R0 + 1 + g})`).join('+'), q = gi.filter(g => ownv(mkey(m), L[g][0]) !== null), d = q.reduce((s, g) => s + mall[g][k + 1].v, 0); return { f: `IF(${O}${p}${r}="","",(${num})*10000/(${den}))`, v: d ? q.reduce((s, g) => s + ownv(mkey(m), L[g][0]), 0) * 1e4 / d : null, s: st }; } const v = ownv(mkey(m), n), d = mall[i][k + 1].v; return { f: `IF(${O}${p}${r}="","",IF(${K}${p}${r}=0,"",${O}${p}${r}*10000/${K}${p}${r}))`, v: v !== null && d ? v * 1e4 / d : null, s: st }; }), tot(i) ? null : (() => { const q = M.map((m, k) => k).filter(k => ownv(mkey(M[k]), n) !== null), d = q.reduce((s, k) => s + mall[i][k + 1].v, 0); return { f: `IF(COUNT(${O}B${r}:${last}${r})=0,"",SUM(${O}B${r}:${last}${r})*10000/SUMIF(${O}B${r}:${last}${r},"<>",${K}B${r}:${last}${r}))`, v: d ? q.reduce((s, k) => s + ownv(mkey(M[k]), n), 0) * 1e4 / d : null, s: st }; })()]; });
  const info = [[{ t: '商圏日販マップ by BizOrder', s: 8 }], ['https://bizorder.jp/shoken/'], [], ['場所', place], ['半径', `${n0(S.r)}m`], ['世帯数', { v: Math.round(a.hh), s: 2 }], ['支出のもとにする地域', sp.q.name + (sp.q.kind === 'ratio' ? `(${sp.q.by}の数字から推計)` : sp.q.kind === 'proxy' ? `(${sp.q.by}の数字で代用)` : '')], [], [{ t: '使い方', s: 5 }], ['「自店の売上」シートの黄色い欄に、1か月の売上を万円で入れてください。「シェア」シートが自動で変わります。'], ['大きい項目(穀類など)と、その中の項目(米・パンなど)は、別々に入れてください。「食料の合計」は大きい項目だけを足します。'], [], [{ t: '数字の注意', s: 5 }], ['金額は消費税込みです。自店の売上も税込みで入れると、そろいます。'], ['商圏の外から来るお客さまの売上も入るため、シェアは実際より高めに出ることがあります。'], ['2人以上の世帯は家計調査のその月の数字、1人の世帯は2025年の平均を同じ月ごとの動きで割りふった推計です。'], ['市ごとの調査は世帯数が少なく、月によって大きく動きます。目安として使ってください。'], [], ['出典:総務省統計局「家計調査」「令和7年国勢調査」「令和6年全国家計構造調査」を加工して作成。国が作成・保証した数字ではありません。']];
  const sh = [['説明', sheetXml(info, [24, 60])], ['支出(1世帯あたり)', sheetXml([...top('支出(1世帯あたり・1か月・円)', place), ...amt(per)], W, R0)], ['支出(商圏全体)', sheetXml([...top('支出(商圏全体・1か月・円)', place), ...mall], W, R0)], ['自店の売上', sheetXml([...top('自店の売上(1か月・万円)', '黄色い欄に入れてください。'), ...own], W, R0)], ['シェア', sheetXml([...top('自店のシェア(自店の売上÷商圏全体の支出)', place), ...shr], W, R0)]];
  const X = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', PK = 'http://schemas.openxmlformats.org/package/2006/', OD = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', SM = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main';
  const xf = (n, f, fl, b, al) => `<xf numFmtId="${n}" fontId="${f}" fillId="${fl}" borderId="${b}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"${al ? ` applyAlignment="1"><alignment horizontal="${al}"/></xf>` : '/>'}`;
  return zip([['[Content_Types].xml', `${X}<Types xmlns="${PK}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${sh.map((s, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>`],
    ['_rels/.rels', `${X}<Relationships xmlns="${PK}relationships"><Relationship Id="rId1" Type="${OD}/officeDocument" Target="xl/workbook.xml"/></Relationships>`],
    ['xl/workbook.xml', `${X}<workbook xmlns="${SM}" xmlns:r="${OD}"><sheets>${sh.map((s, i) => `<sheet name="${s[0]}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>`],
    ['xl/_rels/workbook.xml.rels', `${X}<Relationships xmlns="${PK}relationships">${sh.map((s, i) => `<Relationship Id="rId${i + 1}" Type="${OD}/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${sh.length + 1}" Type="${OD}/styles" Target="styles.xml"/></Relationships>`],
    ['xl/styles.xml', `${X}<styleSheet xmlns="${SM}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.0"/></numFmts><fonts count="4"><font><sz val="11"/><name val="游ゴシック"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="游ゴシック"/></font><font><b/><sz val="11"/><name val="游ゴシック"/></font><font><b/><sz val="14"/><color rgb="FF24365E"/><name val="游ゴシック"/></font></fonts><fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF24365E"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF6CC"/></patternFill></fill></fills><borders count="2"><border/><border><left style="thin"><color rgb="FFD9DEEA"/></left><right style="thin"><color rgb="FFD9DEEA"/></right><top style="thin"><color rgb="FFD9DEEA"/></top><bottom style="thin"><color rgb="FFD9DEEA"/></bottom></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="9">${xf(0, 0, 0, 0)}${xf(0, 1, 2, 1, 'center')}${xf(3, 0, 0, 1)}${xf(164, 0, 3, 1)}${xf(10, 0, 0, 1)}${xf(0, 2, 0, 0)}${xf(3, 2, 0, 1)}${xf(10, 2, 0, 1)}${xf(0, 3, 0, 0)}</cellXfs><cellStyles count="1"><cellStyle name="標準" xfId="0" builtinId="0"/></cellStyles></styleSheet>`],
    ...sh.map((s, i) => [`xl/worksheets/sheet${i + 1}.xml`, s[1]])]);
}
$('xl').addEventListener('click', async () => {
  if (!cur || !await loadM()) return; const u = URL.createObjectURL(xlsx()), l = document.createElement('a'); l.href = u; l.download = `商圏日販マップ_${(S.name || $('place').firstChild.textContent.split(' ')[0]).replace(/[\\/:*?"<>|\s]/g, '').slice(0, 24)}_${S.r}m_${mkey(MON.months[0])}.xlsx`; document.body.append(l); l.click(); l.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);
});

// ---------- 地図(OpenFreeMap。リアルサイズ・アドベンチャーと同じ) ----------
const COL = ['#fbe3c8', '#f6bd8b', '#e98a5b', '#cc5239', '#8f2a2a'], LIM = [50, 200, 500, 1000];
$('lg').innerHTML = '1マス(約250m)の人口 ' + ['〜49', '〜199', '〜499', '〜999', '1,000〜'].map((t, i) => `<span style="white-space:nowrap;margin-right:8px"><i style="background:${COL[i]}"></i>${t}</span>`).join('');
let map = null, pin = null, labs = [], plain = false, photo = false;
const fc = f => ({ type: 'FeatureCollection', features: f });
const box = r => { const a = r / 110950, b = r / (111320 * Math.cos(S.lat * Math.PI / 180)); return [[S.lon - b, S.lat - a], [S.lon + b, S.lat + a]]; };
const ring = () => { const [[x0, y0], [x1, y1]] = box(S.r), p = []; for (let i = 0; i <= 96; i++) { const t = i / 48 * Math.PI; p.push([S.lon + Math.cos(t) * (x1 - x0) / 2, S.lat + Math.sin(t) * (y1 - y0) / 2]); } return fc([{ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [p] } }]); };
const showCircle = () => { const s = map && map.getSource('circle'); if (s) s.setData(ring()); };
const fit = () => { if (map) map.fitBounds(box(S.r * 1.12), { padding: 12, duration: 600 }); };
// 地名を日本語だけにする(もとの設定はローマ字と日本語の2段)
function japanese(st) { for (const l of st.layers) if (l.type === 'symbol' && l.layout && /name/.test(JSON.stringify(l.layout['text-field'] || ''))) l.layout['text-field'] = ['coalesce', ['get', 'name:ja'], ['get', 'name']]; return st; }
async function showHeat() {
  const src = map && map.getSource('heat'); if (!src) return; const on = $('heat').checked && map.getZoom() >= 11.5; if (!on) { src.setData(fc([])); return; }
  const b = map.getBounds(), w = b.getWest(), e = b.getEast(), s = b.getSouth(), n = b.getNorth(), ms = [], f = [];
  for (let i = Math.floor(s * 1.5); i <= Math.floor(n * 1.5); i++) for (let j = Math.floor(w - 100); j <= Math.floor(e - 100); j++) if (j >= 0) ms.push(mm(i, j));
  const cs = await Promise.all(ms.map(m => load(m).catch(() => null)));
  cs.forEach((k, x) => {
    if (!k) return; const la = +ms[x].slice(0, 2) / 1.5, lo = 100 + +ms[x].slice(2), i0 = Math.max(0, Math.floor((s - la) * 480)), i1 = Math.min(319, Math.floor((n - la) * 480)), j0 = Math.max(0, Math.floor((w - lo) * 320)), j1 = Math.min(319, Math.floor((e - lo) * 320));
    for (let i = i0; i <= i1; i++) for (let q = lower(k.K, i * 320 + j0); q < k.K.length && k.K[q] <= i * 320 + j1; q++) {
      let p = 0; for (let t = 0; t < 9; t++) p += k.V[q * NF + t]; if (!p) continue; const j = k.K[q] - i * 320, y = la + i / 480, X = lo + j / 320, y2 = la + (i + 1) / 480, X2 = lo + (j + 1) / 320;
      f.push({ type: 'Feature', properties: { p }, geometry: { type: 'Polygon', coordinates: [[[X, y], [X2, y], [X2, y2], [X, y2], [X, y]]] } });
    }
  }); src.setData(fc(f));
}
async function initMap() {
  let st;
  try { st = japanese(await fetch('https://tiles.openfreemap.org/styles/liberty', { signal: AbortSignal.timeout(10000) }).then(r => { if (!r.ok) throw 0; return r.json(); })); }
  catch (e) { plain = true; st = { version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#eef1f6' } }] }; $('bg').textContent = 'この画面では、道路や建物の地図を読み込めません。'; }
  map = new maplibregl.Map({ container: 'map', style: st, center: [S.lon, S.lat], zoom: S.z, minZoom: 4, maxZoom: 19, dragRotate: false, pitchWithRotate: false, touchPitch: false, attributionControl: { compact: true }, locale: { 'NavigationControl.ZoomIn': '大きくする', 'NavigationControl.ZoomOut': '小さくする' } });
  map.touchZoomRotate.disableRotation(); map.keyboard.disableRotation(); map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-left');
  const el = document.createElement('div'); el.innerHTML = '<svg width="30" height="40" viewBox="0 0 30 40" style="display:block"><path d="M15 39C12 30 1.5 24 1.5 14.5a13.5 13.5 0 0 1 27 0C28.5 24 18 30 15 39Z" fill="#8f2a2a" stroke="#fff" stroke-width="2"/><circle cx="15" cy="14.5" r="5" fill="#fff"/></svg>';
  pin = new maplibregl.Marker({ element: el, anchor: 'bottom', draggable: true }).setLngLat([S.lon, S.lat]).addTo(map);
  pin.on('dragend', () => { const p = pin.getLngLat(); move(p.lat, p.lng, ''); }); map.on('click', e => { if (!storeClick(e)) move(e.lngLat.lat, e.lngLat.lng, ''); });
  map.on('load', () => {
    const top = (map.getStyle().layers.find(l => l.type === 'symbol') || {}).id;
    if (!plain) { map.addSource('photo', { type: 'raster', tiles: ['https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg'], tileSize: 256, maxzoom: 18, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">地理院タイル</a>' }); map.addLayer({ id: 'photo', type: 'raster', source: 'photo', layout: { visibility: 'none' } }, top); $('ph').hidden = false; }
    else base();
    map.addSource('heat', { type: 'geojson', data: fc([]) }); map.addLayer({ id: 'heat', type: 'fill', source: 'heat', paint: { 'fill-color': ['step', ['get', 'p'], COL[0], LIM[0], COL[1], LIM[1], COL[2], LIM[2], COL[3], LIM[3], COL[4]], 'fill-opacity': .42, 'fill-antialias': false } }, top);
    map.addSource('circle', { type: 'geojson', data: ring() }); map.addLayer({ id: 'cf', type: 'fill', source: 'circle', paint: { 'fill-color': '#24365e', 'fill-opacity': .07 } }, top); map.addLayer({ id: 'cl', type: 'line', source: 'circle', paint: { 'line-color': '#24365e', 'line-width': 3 } });
    storeLayer(); fit(); showHeat();
  });
  map.on('moveend', () => { S.z = map.getZoom(); save(); showHeat(); if (plain) label(); });
}
$('ph').addEventListener('click', () => { photo = !photo; map.setLayoutProperty('photo', 'visibility', photo ? 'visible' : 'none'); $('ph').textContent = photo ? '地図にもどす' : '航空写真にする'; });
// 地図を読めない場所(確認用ページ)の代わり:市区町村の境界線と駅名・町名
function base() {
  J('data/border.json').then(A => { const g = A.map(m => { const p = [[m[1] / 1000, m[0] / 1000]]; let y = m[0], x = m[1]; for (let i = 2; i < m.length; i += 2) p.push([(x += m[i + 1]) / 1000, (y += m[i]) / 1000]); return p; }); map.addSource('bd', { type: 'geojson', data: { type: 'Feature', properties: {}, geometry: { type: 'MultiLineString', coordinates: g } } }); map.addLayer({ id: 'bd', type: 'line', source: 'bd', paint: { 'line-color': '#8a94ab', 'line-width': 1 } }, 'cf'); }).catch(() => {}); label();
}
function label() {
  for (const m of labs) m.remove(); labs = []; const z = map.getZoom(), b = map.getBounds(), put = []; if (z < 10.5) return;
  const add = (la, lo, t, c) => { if (put.length >= 70 || !b.contains([lo, la])) return; const p = map.project([lo, la]), w = t.length * 13; if (put.some(q => Math.abs(q[0] - p.x) < (q[2] + w) / 2 && Math.abs(q[1] - p.y) < 16)) return; put.push([p.x, p.y, w]); const e = document.createElement('div'); e.className = 'lab ' + c; e.textContent = t; labs.push(new maplibregl.Marker({ element: e }).setLngLat([lo, la]).addTo(map)); };
  for (const s of STN) add(s[1], s[2], s[0] + '駅', 'st');
  if (z >= 13) for (const m in chunk) { const c = chunk[m].v; if (c) for (const t of c.t) add(t[2], t[3], t[1], ''); }
}

// ---------- 場所を動かす ----------
let seq = 0;
async function calc() {
  if (!FILES) return;
  const my = ++seq, { lat, lon, r } = S, R = [...new Set([...RS, r])].sort((a, b) => a - b);
  try { await Promise.all(around(lat, lon, Math.max(6000, r)).flatMap(m => [load(m), loadDay(m)])); } catch (e) { say('データを読み込めませんでした。通信を確かめて、もう一度押してください。'); return; }
  if (my !== seq) return;
  const rs = R.map(q => [q, sum(lat, lon, q)]); cur = { a: rs.find(x => x[0] === r)[1], rs, t: near(lat, lon) };
  const at = cur.t ? GK(CITY[cur.t[0]]) : ''; if (at !== S.at) { if (S.at) S.reg = ''; S.at = at; save(); }
  say(cur.a.pop < 1 ? 'この円の中に、人の住むマスがありません。' : ''); draw(); drawStores(); if (plain && map) label();
}
function move(lat, lon, name, f) { S.lat = +lat.toFixed(6); S.lon = +lon.toFixed(6); S.name = name || ''; if (pin) pin.setLngLat([lon, lat]); showCircle(); save(); if (f) fit(); return calc(); }
function setR(r) { S.r = r; showCircle(); rbtn(); save(); fit(); calc(); }
const rbtn = () => { for (const b of $('rad').querySelectorAll('button')) b.setAttribute('aria-pressed', String(+b.dataset.r === S.r)); if (document.activeElement !== $('ri')) $('ri').value = S.r; };
$('rad').innerHTML = RS.map(r => `<button type="button" data-r="${r}">${r < 1000 ? r + 'm' : r / 1000 + 'km'}</button>`).join('') + '<label>半径<input id="ri" type="text" inputmode="numeric" autocomplete="off">m</label>';
$('rad').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setR(+b.dataset.r); });
$('ri').addEventListener('change', () => { const v = numv('ri'); if (v === null || v < 100 || v > 10000) { say('半径は100〜10,000mで入れてください。'); $('ri').value = S.r; return; } say(''); setR(Math.round(v)); });

// ---------- 住所・駅の検索 ----------
const KN = '〇一二三四五六七八九', BL = '-‐−–—ーｰ';
const nz = s => s.normalize('NFKC').replace(/\s/g, '').replace(/^〒?\d{3}-?\d{4}/, '').replace(/([〇一二三四五六七八九十]+)(丁目|条)/g, (_, t, u) => { if (t.includes('十')) { const [a, b] = t.split('十'); return (a ? KN.indexOf(a) : 1) * 10 + (b ? KN.indexOf(b) : 0) + u; } return [...t].map(c => KN.indexOf(c)).join('') + u; }).replace(/大字|字(?=.)/g, '').replace(/[ヶヵがケ]/g, 'ケ').replace(/[之のノ]/g, 'ノ');
// 同じ名前の駅を見分けるための地名
function inCity(la, lo) { let b = null, m = 1e9; for (const c of CITY) { const d = (c[2] - la) ** 2 + ((c[3] - lo) * .81) ** 2; if (d < m) { m = d; b = c; } } return b ? `(${PREF[+b[0].slice(0, 2) - 1]}${b[1]}付近)` : ''; }
async function local(q) {
  const s0 = nz(q), out = []; let s = s0, p = PREF.findIndex(x => s.startsWith(x)); if (p >= 0) s = s.slice(PREF[p].length);
  s = s.replace(/^[^市区町村]{1,4}郡/, '');
  const inP = CITY.map((c, i) => [c, i]).filter(([c]) => p < 0 || +c[0].slice(0, 2) === p + 1);
  let hit = inP.filter(([c]) => s.startsWith(nz(c[1])) || (/市.+区$/.test(c[1]) && s.startsWith(nz(c[1].replace(/^.+市/, ''))) && s0.length > 3));
  const exact = hit.filter(([c]) => s.startsWith(nz(c[1]))); if (exact.length) hit = exact;
  if (!hit.length && /市/.test(s)) { const c0 = s.slice(0, s.indexOf('市') + 1); hit = inP.filter(([c]) => nz(c[1]).startsWith(c0)); }
  const st = s0.replace(/駅$/, ''); if (st) for (const x of STN) if (nz(x[0]) === st) out.push([x[0] + '駅' + inCity(x[1], x[2]), x[1], x[2]]);
  if (st.length > 1 && !out.length && !hit.length) for (const x of STN) if (nz(x[0]).startsWith(st) && out.length < 6) out.push([x[0] + '駅' + inCity(x[1], x[2]), x[1], x[2]]);
  for (const [c, i] of hit.slice(0, 20)) {
    const full = nz(c[1]), city0 = full.replace(/(市).+区$/, '$1'), short = full.replace(/^.+市(?=.+区$)/, ''); let rest = s.startsWith(full) ? s.slice(full.length) : s.startsWith(city0) ? s.slice(city0.length) : s.slice(short.length);
    const nm = PREF[+c[0].slice(0, 2) - 1] + c[1];
    if (!rest) { out.push([nm + 'の中心', c[2], c[3]]); continue; }
    rest = rest.replace(new RegExp('^(\\D+?)(\\d+)[' + BL + '].*$'), '$1$2丁目').replace(/^(\D+\d+)$/, '$1丁目').replace(/(丁目).*$/, '$1');
    const cs = await Promise.all(c[4].map(load)), T = []; for (const k of cs) if (k) for (const t of k.t) if (t[0] === i) T.push(t);
    const al = rest.replace(/\d+(丁目|番地?|号)?.*$/, ''); let m = T.filter(t => nz(t[1]) === rest);
    if (!m.length) m = T.filter(t => nz(t[1]) === al); if (!m.length && al) m = T.filter(t => nz(t[1]).startsWith(al)); if (!m.length) m = T.filter(t => nz(t[1]).length > 1 && rest.startsWith(nz(t[1])));
    for (const t of m.slice(0, 12)) out.push([nm + t[1], t[2], t[3]]);
  }
  return out.slice(0, 20);
}
// 住所=国土地理院、建物・お店=OpenStreetMap(Nominatim)。「探す」を押したときだけ1回ずつ聞く
const gsi = async q => (await J('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + encodeURIComponent(q))).map(x => [x.properties.title, x.geometry.coordinates[1], x.geometry.coordinates[0]]);
const FOUND = new Map(); let last = 0;
// 建物名の検索を止めるときは data/config.json の osm を false にする
async function osm(q) {
  const wait = last + 1100 - Date.now(); if (wait > 0) await new Promise(r => setTimeout(r, wait)); last = Date.now();
  const d = await J('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=10&countrycodes=jp&accept-language=ja&q=' + encodeURIComponent(q)), o = [];
  for (const x of d) {
    if (!x.name || /^(highway|emergency|boundary)$/.test(x.category)) continue; const la = +x.lat, lo = +x.lon;
    if (o.some(y => y[3] === x.name && Math.hypot((y[1] - la) * 111, (y[2] - lo) * 91) < .6)) continue;
    const ad = x.display_name.split(', ').slice(1).filter(t => !/^\d|^日本$/.test(t)).reverse(), at = ad.filter(t => /[都府県市区町村]$|^北海道$/.test(t) || t === '東京').slice(0, 3).join('').replace(/^東京(?!都)/, '東京都');
    o.push([x.name + (at ? `(${at})` : ''), la, lo, x.name]);
  } return o;
}
async function find(q) {
  q = q.trim(); if (/駅$/.test(q)) { const st = await local(q); if (st.length) return st; }
  const n = nz(q), addr = /\d(丁目|番|号|[-‐−ー]|$)/.test(n), core = n.replace(/^.{2,3}[都道府県]/, '');
  const [a, b] = await Promise.all([online ? gsi(q).catch(() => { online = false; return []; }) : [], addr || TEST || !CONF.osm ? [] : osm(q).catch(() => [])]);
  if (addr && a.length) return a.slice(0, 12);
  const good = a.filter(x => nz(x[0]).endsWith(core)).sort((x, y) => (nz(y[0]) === n) - (nz(x[0]) === n));
  const r = [...good.slice(0, 8), ...b]; if (r.length) return r.slice(0, 14);
  const l = await local(q); return l.length ? l : a.filter(x => nz(x[0]).includes(core)).slice(0, 12);
}
$('sf').addEventListener('submit', async e => {
  e.preventDefault(); const q = $('q').value.trim(); $('hits').innerHTML = ''; if (!q) return; say('探しています…');
  let r = FOUND.get(q) || []; if (!r.length) { try { r = await find(q); } catch (x) {} if (r.length) FOUND.set(q, r); }
  if (!r.length) { say(TEST ? '見つかりませんでした。この確認用ページでは、建物名は探せません。住所か駅名で入れてください。' : '見つかりませんでした。別の書き方か、住所・駅名で入れてください。'); return; }
  say(''); if (r.length === 1) return pick(r[0]);
  for (const x of r) { const b = document.createElement('button'); b.type = 'button'; b.textContent = x[0]; b.onclick = () => pick(x); $('hits').append(b); }
});
function pick(x) { $('hits').innerHTML = ''; $('q').blur(); move(x[1], x[2], x[0], true); }
// 現在地。押したときだけ端末に聞く。場所は計算と地図の表示に使い、BizOrderには送らない
// 「許可しない」のあとにもう一度押したとき:ブラウザが許可の画面を出さずに断ったら、1回だけ開き直して聞き直す(iPhone)。それでも断られたら、許可のしかたを出す
const AGAIN = 'shoken-here', UA = navigator.userAgent, IOS = /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
const reask = () => { try { sessionStorage.setItem(AGAIN, '1'); } catch (e) { return false; } location.reload(); return true; };
function howto() {
  const st = IOS ? (/CriOS|FxiOS|EdgiOS/.test(UA) ? ['iPhoneの「設定」→「アプリ」→ お使いのブラウザを開く', '「位置情報」を「許可しない」以外にする'] : ['iPhoneの「設定」→「アプリ」→「Safari」→「位置情報」を「確認」にする', '「設定」→「プライバシーとセキュリティ」→「位置情報サービス」をオンにし、その中の「SafariのWebサイト」を「許可しない」以外にする'])
    : /Android/.test(UA) ? ['画面の上、アドレスの左のマークを押す', '「権限」→「位置情報」を許可にする'] : ['画面の上、アドレスの左のマークを押す', '「位置情報」を許可にする'];
  $('hh2').innerHTML = `<b>位置情報が「許可しない」になっています</b><p>ブラウザが許可の画面を出さない設定です。次の手順で変えられます。</p><ol>${st.map(x => `<li>${x}</li>`).join('')}</ol><button type="button" class="btn">変えたので、もう一度試す</button>`;
  $('hh2').hidden = false; $('hh2').querySelector('button').onclick = () => { if (!reask()) here(false); };
}
function here(again) {
  const b = $('here'), t0 = Date.now(), end = t => { b.disabled = false; say(t); }; b.disabled = true; $('hh2').hidden = true; $('hits').innerHTML = ''; $('q').blur(); say('現在地を調べています…');
  navigator.geolocation.getCurrentPosition(async p => {
    const { latitude: la, longitude: lo, accuracy: ac } = p.coords;
    if (!(la > 20 && la < 46 && lo > 122 && lo < 154)) return end('現在地が日本の外のようです。住所か駅名で探してください。');
    $('q').value = ''; await move(la, lo, HERE, true); b.disabled = false;
    if (ac > 300) say(`現在地は約${ac < 1000 ? n0(Math.ceil(ac / 100) * 100) + 'm' : (ac / 1000).toFixed(1) + 'km'}ずれている場合があります。違うときは、地図を押してピンを直してください。`);
  }, e => {
    if (e.code !== 1) return end('現在地がわかりませんでした。もう一度押すか、住所で探してください。');
    if (Date.now() - t0 > 600) return end('位置情報が許可されませんでした。使うときは、もう一度「現在地にピンを刺す」を押してください。');   // いま画面で断った
    if (IOS && !again && reask()) return;
    end(''); howto();
  }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 30000 });
}
if (!navigator.geolocation) $('here').hidden = true;
$('here').addEventListener('click', () => here(false));
document.addEventListener('click', e => { if (!e.target.closest('#sf')) $('hits').innerHTML = ''; });
document.addEventListener('keydown', e => { if (e.key === 'Escape') $('hits').innerHTML = ''; });

// ---------- 入力 ----------
$('heat').addEventListener('change', showHeat);
// 都道府県を選んだら、まず県庁所在市を選ぶ
$('regp').addEventListener('change', e => { const v = e.target.value, c = cur && cur.t && CITY[cur.t[0]]; if (v === '=') S.reg = '=全国'; else if (c && c[0].startsWith(v)) S.reg = ''; else { const m = towns(v), b = SP.two.find(x => x[0] === regionOf(v + '000')); S.reg = m.has(v + b[1]) ? v + b[1] : m.keys().next().value; } save(); draw(); });
$('reg').addEventListener('change', e => { S.reg = e.target.value; save(); draw(); });
$('unit').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { S.unit = b.dataset.u; save(); if (cur) draw(); } });
$('mode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { S.mode = b.dataset.m; save(); if (cur) goal(); } });
for (const id of ['sh', 'ds']) { $(id).value = S[id]; $(id).addEventListener('input', () => { S[id] = $(id).value; save(); if (cur) goal(); }); }

// ---------- 開始 ----------
(async () => {
  try {
    say('データを読み込んでいます…');
    const [c, s, st] = await Promise.all([J('data/city.json'), fetch('data/spend.json', { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error('spend'); return r.json(); }), J('data/station.json').catch(() => []), fetch('data/config.json', { cache: 'no-cache' }).then(r => r.json()).then(x => { CONF = x; }).catch(() => {})]);
    DN = c.dn; AG = c.ag; GR = c.gr; for (const e of document.querySelectorAll('.term')) e.textContent = s.term || '2025年の平均'; CITY = c.city; COMP = c.comp; PREF = c.pref; SP = s; STN = st; FILES = new Set(c.files); SPI = Object.fromEntries(s.names.map((n, i) => [n, i])); NAT.a = c.nat;
    const first = !localStorageHas(); S.off = first ? ['外食', ...SP.daily] : S.off;
    if (first) S.name = '横浜駅';
    { // 場所つきのリンク:?p=緯度,経度&n=名前&r=半径(解説ページ・駅別ランキングから開く)
      const q = new URLSearchParams(location.search), m = /^(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)$/.exec(q.get('p') || ''), r = +q.get('r');
      if (m && +m[1] > 20 && +m[1] < 46 && +m[2] > 122 && +m[2] < 154) { S.lat = +m[1]; S.lon = +m[2]; S.name = (q.get('n') || '').slice(0, 30); S.reg = ''; if (r >= 100 && r <= 5000) S.r = r; }
    }
    const sub = n => { const g = SP.groups.find(x => x[0] === n); return g && g[1].length ? `<small>${g[1].join('・')}</small>` : ''; };
    $('chk').innerHTML = [...SP.groups.map(g => g[0]), ...SP.daily].map(n => `<label><input type="checkbox" value="${n}"${S.off.includes(n) ? '' : ' checked'}><span>${n}${sub(n)}</span></label>`).join('');
    $('chk').addEventListener('change', e => { S.off = [...$('chk').querySelectorAll('input:not(:checked)')].map(x => x.value); save(); goal(); });
    rbtn(); const mapReady = initMap().catch(e => { $('bg').textContent = '地図を表示できませんでした。'; console.error(e); }); await calc(); await mapReady;
    let ag = null; try { ag = sessionStorage.getItem(AGAIN); sessionStorage.removeItem(AGAIN); } catch (e) {} if (ag && navigator.geolocation) here(true);
  } catch (e) { say('データを読み込めませんでした。ページを開き直してください。'); throw e; }
})();
function localStorageHas() { try { return !!localStorage.getItem(KEY); } catch (e) { return false; } }
