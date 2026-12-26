#!/usr/bin/env python3
"""商圏日販マップの店舗データ①:OpenStreetMap(ODbL)から日本の店を取り出して、そのままJSONに置く。
使い方:python3 tools/fetch_shoken_stores.py /tmp/stores_raw.json   外部ライブラリなし。全国を1回だけ問い合わせる"""
import json, sys, time, urllib.parse, urllib.request
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
# スーパー・コンビニ・ドラッグストアは全部。ほかの種類は、名前が主なチェーンに当たるものだけ
CHAIN = 'ドン.?キホーテ|ドンキ|トライアル|ミスターマックス|MrMax|ダイレックス|ロヂャース|ジェーソン|ジャパン|オーケー|OKストア|ビッグ.?エー|業務スーパー|ザ.?ビッグ|ラ.?ムー|ディオ|サンディ|アコレ|コストコ|Costco|PLANT|ルミエール|多慶屋|エスポット|イオン|イトーヨーカドー|アピタ|ピアゴ|ゆめタウン|イズミヤ|平和堂|西友|ライフ|ロピア|パレッテ|ディスカウント|激安|ビッグヨーサン|プライスカット|カウボーイ'
DRUG = 'ドラッグ|ドラック|くすり|薬品|マツモトキヨシ|マツキヨ|ウエルシア|ウェルシア|ツルハ|スギ薬局|サンドラッグ|ココカラ|コスモス|クリエイト|カワチ|クスリ|アオキ|ゲンキー|キリン堂|トモズ|セイムス|ハックドラッグ|サツドラ|レデイ|ダイコク|ザグザグ|Drug|drug'
HEAD = '[out:json][timeout:600][maxsize:1073741824];area["ISO3166-1"="JP"][admin_level=2]->.j;'
QS = [('スーパー', 10000, 'nwr["shop"="supermarket"](area.j);'),
      ('コンビニ', 30000, 'nwr["shop"="convenience"](area.j);'),
      ('ドラッグストア', 5000, f'nwr["shop"="chemist"](area.j);nwr["amenity"="pharmacy"]["name"~"{DRUG}"](area.j);nwr["shop"]["shop"!="chemist"]["name"~"ドラッグ|マツモトキヨシ|ウエルシア|ツルハ|スギ薬局|ココカラファイン"](area.j);'),
      ('そのほか', 100, f'nwr["shop"~"^(discount|department_store|variety_store|wholesale|general|mall|food|grocery|yes)$"]["name"~"{CHAIN}"](area.j);')]
KEEP = ('name', 'name:ja', 'brand', 'brand:ja', 'branch', 'operator', 'shop', 'amenity', 'dispensing', 'opening_date', 'end_date', 'level', 'wholesale', 'check_date')
def ask(name, least, body):
    err = None
    for i in range(4):
        h = HOSTS[i % 2]
        try:
            q = urllib.request.Request(h, urllib.parse.urlencode({'data': HEAD + '(' + body + ');out tags center;'}).encode(), {'User-Agent': 'bizorder.jp shoken-map (https://bizorder.jp/about.html)'})
            d = json.load(urllib.request.urlopen(q, timeout=700))
            if d.get('remark') or len(d['elements']) < least: raise RuntimeError(f"{d.get('remark')} {len(d['elements'])}件")
            print(name, len(d['elements']), '件', h, d['osm3s']['timestamp_osm_base'], flush=True)
            return d
        except Exception as e: err = e; print(name, h, e, flush=True); time.sleep(45)
    raise SystemExit(f'{name}を取れませんでした: {err}')
def main(out):
    r = {}; t = ''
    for q in QS:
        d = ask(*q); t = d['osm3s']['timestamp_osm_base']
        for e in d['elements']:
            c = e if 'lat' in e else e.get('center')
            if c: r[e['type'][0] + str(e['id'])] = [e['type'][0], e['id'], round(c['lat'], 5), round(c['lon'], 5), {k: v for k, v in e['tags'].items() if k in KEEP or k.startswith(('disused', 'abandoned'))}]
        time.sleep(20)
    json.dump({'t': t, 'e': list(r.values())}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('合計', len(r), '件')
main(sys.argv[1])
