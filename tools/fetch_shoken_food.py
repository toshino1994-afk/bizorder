#!/usr/bin/env python3
"""商圏日販マップの店舗データ⑤:Japan Food Facilities(全国の食品営業許可・届出のオープンデータを1つにまとめ、毎週更新して配る無料データ。商用・再配布可・出典の表示が必要)から、
All the Places に入っていないチェーンの店(店名・住所・緯度経度)だけを取り出す。結果=tools/shoken_food.json
厚生労働省「食品衛生申請等システム」のサイトは自動の読みこみを断っているため、直接は取らない(2026-12-26確認)
取れないとき・店数が前回の9割より少ないときは、前回の結果をそのまま残す"""
import collections, csv, io, json, os, re, sys, time, unicodedata, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shoken_food.json')
URL = 'https://food.japan-facilities.com/api/facilities-all.csv'
UA = {'User-Agent': 'bizorder.jp shoken-map (https://bizorder.jp/about.html)'}
nf = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s or '')).strip()
# (まとまり, 種類, 店名の見分け方)
CH = [('コスモス', 3, r'(ドラッグ|ドラック)(ストア)?コスモス|コスモス薬品|^(ディスカウント)?コスモス.*店$'), ('業務スーパー', 1, r'業務用?スーパー'), ('サンドラッグ', 3, r'サンドラッグ'), ('クスリのアオキ', 3, r'(クスリ|くすり|薬)のアオキ'),
      ('ゲンキー', 3, r'ゲンキー|GENKY'), ('薬王堂', 3, r'薬王堂'), ('ダイレックス', 1, r'ダイレックス'), ('サツドラ', 3, r'サツドラ|サッポロドラッグ'), ('キリン堂', 3, r'キリン堂'), ('ザグザグ', 3, r'ザグザグ'), ('ジェーソン', 1, r'^ジェーソン'), ('ミスターマックス', 1, r'ミスターマックス|MrMax'), ('オーケー', 1, r'^オーケー|オーケー株式会社'), ('ロピア', 1, r'ロピア'), ('ビッグ・エー', 1, r'ビッグ.?エー|アコレ')]
NO = re.compile(r'自動販売機|自販機|センター$|本社|本部')
def main():
    S = {}; n = 0; r = urllib.request.urlopen(urllib.request.Request(URL, headers=UA), timeout=300); mod = r.headers.get('Last-Modified')
    for x in csv.DictReader(io.TextIOWrapper(r, 'utf-8-sig', errors='ignore', newline='')):
        n += 1; name = nf(x['name'])
        if NO.search(name) or NO.search(x['business_type'] or ''): continue
        for g, k, rx in CH:
            if re.search(rx, name):
                a = nf(x['address']); la, lo = (round(float(x[q]), 5) if x[q] else 0 for q in ('lat', 'lng')); key = (g, name, a); v = [g, name, a, la, lo, x['geocoding_level'] or '', x['license_date'] or '', x['expire_date'] or '', x['sources'][:40]]
                if key not in S or (v[7] or '9') > (S[key][7] or '9'): S[key] = v
                break
    S = sorted(S.values()); print('行', n, 'データの日付', mod, '店', len(S), collections.Counter(x[0] for x in S), flush=True)
    old = json.load(open(OUT))['s'] if os.path.exists(OUT) else []
    if len(S) < max(1000, len(old) * .9): raise SystemExit('少なすぎるので前回のまま')
    json.dump({'出典': 'Japan Food Facilities(各自治体・厚生労働省が公開する食品営業許可オープンデータを加工して作成)https://food.japan-facilities.com/attribution.html', 't': mod, 's': S}, open(OUT, 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__': main()
