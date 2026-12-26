#!/usr/bin/env python3
"""商圏日販マップの店舗データ④:All the Places に入っていない重要チェーンを、公式の店舗一覧(店名と住所だけ)から取る。
場所は国土交通省「位置参照情報」(番地の代表点)で出し、見つからない住所だけ国土地理院の住所検索で調べる。結果=tools/shoken_official.json
チェーンごとに、取れない・前回より1割をこえて減ったときは、前回の結果をそのまま残す
業務スーパー・サンドラッグ・コスモスは、サイトの規約で複製・転載が禁じられているため、公式サイトの一覧を使わない(2026-12-26確認)。サンドラッグとオーケーは環境省が公開する一覧を使う"""
import collections, csv, html, io, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request, zipfile
OUT = os.path.join(os.path.dirname(__file__), 'shoken_official.json')
UA = {'User-Agent': 'bizorder.jp shoken-map (https://bizorder.jp/about.html)', 'Accept-Language': 'ja'}
def get(u, wait=1.0):
    for i in range(3):
        try: r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read(); time.sleep(wait); return r
        except Exception as e: err = e; time.sleep(4)
    raise RuntimeError(f'{u} {err}')
T = lambda u: get(u).decode('utf8', 'ignore')
nf = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', html.unescape(re.sub(r'<[^>]+>', ' ', s or '')))).strip()
PREF = '(?:北海道|青森県|岩手県|宮城県|秋田県|山形県|福島県|茨城県|栃木県|群馬県|埼玉県|千葉県|東京都|神奈川県|新潟県|富山県|石川県|福井県|山梨県|長野県|岐阜県|静岡県|愛知県|三重県|滋賀県|京都府|大阪府|兵庫県|奈良県|和歌山県|鳥取県|島根県|岡山県|広島県|山口県|徳島県|香川県|愛媛県|高知県|福岡県|佐賀県|長崎県|熊本県|大分県|宮崎県|鹿児島県|沖縄県)'

def lopia(): return [(nf(n), nf(a)) for n, a in re.findall(r'<dt>([^<]+)</dt><dd>([^<]+)<', T('https://lopia.jp/shops/')) if re.match(PREF, nf(a))]
def biga(): return [(nf(n), nf(a)) for n, a in re.findall(r"<a href='shop/[^']*'>([^<]+)</a></td><td class='medium'>[^<]*<br />([^<]+)<", T('https://www.biga.co.jp/shop/'))]
def moe(label, head):   # 環境省「選ぼう!3Rキャンペーン」の実施店舗一覧(PDF・毎年10月)。いちばん新しい年のページから、チェーンの名前でファイルを探す
    def f():
        y = int(time.strftime('%Y', time.gmtime(time.time() + 32400)))
        for y in (y, y - 1):
            b = f'https://www.re-style.env.go.jp/3r-campaign/{y}/'
            try: h = T(b)
            except Exception: continue
            m = next((m for m in re.finditer(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', h, re.S) if re.search(label, nf(m.group(2)) + ''.join(re.findall(r'alt="([^"]*)"', m.group(2))))), None)
            if not m: continue
            open('/tmp/moe.pdf', 'wb').write(get(urllib.parse.urljoin(b, m.group(1))))
            t = subprocess.run(['pdftotext', '-layout', '/tmp/moe.pdf', '-'], capture_output=True, text=True).stdout; R = []; bad = []
            for l in t.splitlines():
                l = nf(l); q = re.match(r'^\d+\s+(.+?)\s+(?:〒\s*)?\d{3}-?\d{4}\s+(' + PREF + r'.*?)(?:\s+0\d+-\d+-\d+.*|\s+\d+月\d+日.*|)$', l)
                if q: n = nf(q.group(1)); R.append((n if re.search(head, n) else head + ' ' + n, nf(q.group(2))))
                elif re.match(r'^\d+\s', l): bad.append(l)
            print(label, y, '年', len(R), '読めない行', len(bad), bad[:6], flush=True)
            return R
        return []
    return f
SRC = {'オーケー': (1, moe('オーケー', 'オーケー'), 150), 'サンドラッグ': (3, moe('^サンドラッグ', 'サンドラッグ'), 800), 'ビッグ・エー': (1, biga, 250), 'ロピア': (1, lopia, 120)}

# ---- 住所→場所
KD = {c: i for i, c in enumerate('〇一二三四五六七八九')}
def kn(s):
    if '十' in s: a, b = s.split('十', 1); return str((KD.get(a, 1) if a else 1) * 10 + (KD.get(b, 0) if b else 0))
    return ''.join(str(KD[c]) for c in s)
def key(a):
    a = re.sub(r'[\s　]', '', nf(a)); a = re.sub(r'[‐‑–—―ー−](?=\d)', '-', a)
    a = re.sub(r'([〇一二三四五六七八九十]+)(?=丁目|条|線|番)', lambda m: kn(m.group(1)), a)
    a = re.sub(r'(?<=\d)(丁目|番地?の?|号|の)(?=\d)', '-', a); a = re.sub(r'(?<=\d)丁目', '', a)
    return re.sub(r'大字|字(?=[^\d])', '', a).replace('ヶ', 'ケ').replace('が', 'ケ').replace('ガ', 'ケ').replace('ヵ', 'カ').replace('の', 'ノ').replace('之', 'ノ')
def cands(a):   # 細かい順
    k = key(a); L = []
    for m in re.finditer(r'\d+', k):
        L.append(k[:m.end()])
        if len(L) >= 7: break
    m = re.search(r'\d', k); L.insert(0, k[:m.start()] if m else k); return L[::-1]
def near(a, lots):   # その番地がデータに無いとき、同じ町のいちばん近い番地(差が5%か10以内)の場所を使う
    k = key(a)
    for b in sorted((b for b in lots if k.startswith(b)), key=len, reverse=True):
        m = re.match(r'-?(\d+)', k[len(b):])
        if m:
            n = int(m.group(1)); q = min(lots[b], key=lambda x: abs(x - n))
            if abs(q - n) <= max(10, n * .05): return lots[b][q]
def locate(A):
    need = {c for a in A for c in cands(a)}; hit = {}; P = sorted({re.match(PREF, nf(a)).group(0) for a in A if re.match(PREF, nf(a))})
    N = '北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
    lots = collections.defaultdict(dict); base = set()
    for a in A:
        for x in (r'\D*', r'\D*\d+(?:条\D*\d+)?(?=-)'):
            m = re.match(x, key(a))
            if m: base.add(m.group(0))
    for p in P:
        for v, fine in (('19.0b', 1), ('24.0a', 2)):
            c = f'{N.index(p) + 1:02d}000'
            z = zipfile.ZipFile(io.BytesIO(get(f'https://nlftp.mlit.go.jp/isj/dls/data/{v}/{c}-{v}.zip', .3))); f = [n for n in z.namelist() if n.lower().endswith('.csv')][0]
            R = csv.reader(io.TextIOWrapper(z.open(f), 'cp932', errors='ignore')); H = next(R); la, lo = [next(i for i, h in enumerate(H) if s in h) for s in ('緯度', '経度')]
            memo = {}
            for r in R:
                if fine == 1: k = key(r[1] + r[3] + r[5])
                else:
                    b = memo.get((r[1], r[2])) or memo.setdefault((r[1], r[2]), key(r[0] + r[1] + r[2])); k = b + ('-' if b[-1:].isdigit() else '') + r[4]
                if k in need and k not in hit: hit[k] = (float(r[la]), float(r[lo]), fine)
                if fine == 2:
                    for b2 in {b, b + key(r[3])}:
                        if b2 in base:
                            if b2 != b and b2 + r[4] in need: hit.setdefault(b2 + r[4], (float(r[la]), float(r[lo]), 2))
                            m = re.match(r'\d+', r[4])
                            if m: lots[b2].setdefault(int(m.group(0)), (float(r[la]), float(r[lo])))
    G = {}; miss = []
    for a in A:
        g = next((hit[c] for c in cands(a) if c in hit), None)
        if g and g[2] == 2: G[a] = [round(g[0], 5), round(g[1], 5), 2]
        elif (n := near(a, lots)): G[a] = [round(n[0], 5), round(n[1], 5), 2]
        else: miss.append(a); G[a] = [round(g[0], 5), round(g[1], 5), 1] if g else [0, 0, 0]
    print('番地まで', len(A) - len(miss), '国土地理院で調べる', len(miss), flush=True)
    for a in [] if os.environ.get('NOGSI') else miss:
        try: r = json.loads(get('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + urllib.parse.quote(re.match(r'^(.*?\d+(?:[-番地丁目号の]+\d+)*|.*)', nf(a)).group(1)), .4))
        except Exception: continue
        city = re.match(PREF + r'(.+?[市区町村])', nf(a)); r = [x for x in r if city and nf(x['properties']['title']).startswith(re.match(PREF, nf(a)).group(0)) and city.group(1) in nf(x['properties']['title'])]
        if r:
            lo, la = r[0]['geometry']['coordinates']; t = nf(r[0]['properties']['title']); f = 2 if re.search(r'番|\d$', t) and not t.endswith('丁目') else 1
            if f >= G[a][2]: G[a] = [round(la, 5), round(lo, 5), f]
    return G
def main():
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}; new = {}; seen = {x[1]: x[2:] for v in old.values() for x in v['s'] if x[4] == 2}
    for c, (k, f, least) in SRC.items():
        try: L = sorted(set(f()))
        except Exception as e: L = []; print(c, 'エラー', e)
        n = len(old.get(c, {}).get('s', [])); print(c, len(L), '店(前回', n, ')', L[:2], flush=True)
        if len(L) < max(least, n * .9): print(c, '=前回のまま'); L = None
        new[c] = (k, L)
    A = sorted({a for k, L in new.values() for _, a in L or [] if a not in seen}); G = locate(A) if A else {}; G.update(seen); day = time.strftime('%Y-%m-%d', time.gmtime(time.time() + 32400))
    for c, (k, L) in new.items():
        if L is not None: old[c] = {'k': k, 't': day, 's': [[n, a, *G[a]] for n, a in L]}
        if c in old: print(c, len(old[c]['s']), {q: sum(x[4] == q for x in old[c]['s']) for q in (2, 1, 0)}, [x[1] for x in old[c]['s'] if x[4] < 2][:4])
    json.dump(old, open(OUT, 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__': main()
