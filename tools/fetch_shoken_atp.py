#!/usr/bin/env python3
"""商圏日販マップの店舗データ⑤:All the Places(CC0。各チェーンの公式の店舗一覧を有志が毎週集めたデータ)から、日本の主なチェーンを取り出して tools/shoken_atp.json に置く。
使い方:python3 tools/fetch_shoken_atp.py   チェーンごとに、前回より1割をこえて減ったときは前回のデータを残す"""
import collections, json, os, sys, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shoken_chains import C, pick
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shoken_atp.json'); UA = {'User-Agent': 'bizorder.jp shoken-map (https://bizorder.jp/about.html)'}
op = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300)
def rows(z):   # 取り出し元ごとに (元, 種類, 店名, 支店名, ブランド, 緯度, 経度)
    want = {c[1] for c in C}
    for n in z.namelist():
        b = os.path.basename(n).split('.')[0]
        if b not in want or not n.endswith('json'): continue
        raw = z.read(n)
        if not raw.strip(): continue
        for x in json.loads(raw)['features']:
            p, g = x['properties'], x.get('geometry')
            if not g or p.get('end_date') or p.get('addr:country', 'JP') != 'JP': continue
            lo, la = g['coordinates'][:2]
            yield b, p.get('shop') or p.get('amenity') or '', p.get('name'), p.get('branch'), p.get('brand'), round(la, 5), round(lo, 5)
def make(R, day):
    old = json.load(open(OUT))['s'] if os.path.exists(OUT) else {}; new = collections.defaultdict(dict)
    for b, ty, n, br, bd, la, lo in R:
        q = pick(b, ty, n, br, bd)
        if q and 20 < la < 46 and 122 < lo < 154: new[q[0]][q[2], la, lo] = [q[2], la, lo, q[1]]
    S = {}
    for g in dict.fromkeys(c[0] for c in C):
        L = sorted(new[g].values()); o = old.get(g, [])
        if len(L) < max(5, len(o) * .9): print('前回のまま', g, len(o), '→', len(L)); L = o
        S[g] = L
    print({g: len(L) for g, L in S.items()}); json.dump({'t': day, 's': S}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
def main():
    L = json.load(op('https://data.alltheplaces.xyz/runs/latest.json')); print(L['run_id'], flush=True)
    with op(L['output_url']) as r, open('/tmp/o.zip', 'wb') as f:
        while b := r.read(1 << 22): f.write(b)
    make(rows(zipfile.ZipFile('/tmp/o.zip')), L['start_time'][:10])
if __name__ == '__main__': main()
