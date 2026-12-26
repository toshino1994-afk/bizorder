#!/usr/bin/env python3
"""商圏日販マップの店舗データ①:OpenStreetMap(ODbL)から日本の店を取り出して、そのままJSONに置く。
使い方:python3 tools/fetch_shoken_stores.py /tmp/stores_raw.json   外部ライブラリなし。全国を1回だけ問い合わせる"""
import json, sys, time, urllib.parse, urllib.request
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
# スーパーは全部。ほかの種類は、名前が主なチェーンに当たるものだけ
CHAIN = 'ドン.?キホーテ|ドンキ|トライアル|ミスターマックス|MrMax|ダイレックス|ロヂャース|ジェーソン|ジャパン|オーケー|OKストア|ビッグ.?エー|業務スーパー|ザ.?ビッグ|ラ.?ムー|ディオ|サンディ|アコレ|コストコ|Costco|PLANT|ルミエール|多慶屋|エスポット|イオン|イトーヨーカドー|アピタ|ピアゴ|ゆめタウン|イズミヤ|平和堂|西友|ライフ|ロピア'
Q = f'''[out:json][timeout:600][maxsize:1073741824];
area["ISO3166-1"="JP"][admin_level=2]->.j;
(nwr["shop"="supermarket"](area.j);
 nwr["shop"~"^(discount|department_store|variety_store|wholesale|general|mall|convenience|food|grocery|yes)$"]["name"~"{CHAIN}"](area.j););
out tags center;'''
KEEP = ('name', 'name:ja', 'brand', 'brand:ja', 'branch', 'operator', 'shop', 'opening_date', 'end_date', 'level', 'wholesale', 'check_date')
def main(out):
    err = None
    for i in range(4):
        h = HOSTS[i % 2]
        try:
            q = urllib.request.Request(h, urllib.parse.urlencode({'data': Q}).encode(), {'User-Agent': 'bizorder.jp shoken-map (https://bizorder.jp/about.html)'})
            d = json.load(urllib.request.urlopen(q, timeout=700))
            if d.get('remark') or len(d['elements']) < 15000: raise RuntimeError(f"{d.get('remark')} {len(d['elements'])}件")
            break
        except Exception as e: err = e; print(h, e, flush=True); time.sleep(45)
    else: raise SystemExit(f'取れませんでした: {err}')
    r = []
    for e in d['elements']:
        c = e if 'lat' in e else e.get('center')
        if c: r.append([e['type'][0], e['id'], round(c['lat'], 5), round(c['lon'], 5), {k: v for k, v in e['tags'].items() if k in KEEP or k.startswith(('disused', 'abandoned'))}])
    json.dump({'t': d['osm3s']['timestamp_osm_base'], 'e': r}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(h, d['osm3s']['timestamp_osm_base'], len(r), '件')
main(sys.argv[1])
