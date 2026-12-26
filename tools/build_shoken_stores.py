#!/usr/bin/env python3
"""商圏日販マップの店舗データ②:取り出した店を4種類に分け、重なりを除いて shoken/data/s/ に置く。
使い方:python3 tools/build_shoken_stores.py /tmp/stores_raw.json [--check]
種類:0=食品スーパー 1=ディスカウントストア 2=コンビニ 3=ドラッグストア。分け方を変えるときは DS・CV・DR を直す
店数が前回より5%をこえて減ったら、止めて更新しない(元データのこわれを防ぐ)"""
import collections, datetime, hashlib, json, math, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shoken_chains import C as CH, OFF
OUT = os.path.join(os.path.dirname(__file__), '..', 'shoken', 'data', 's')
END = r'(?=$|[\s・(].*|.*店$)'
DS = re.compile(r'^(MEGA\s*)?ドン[・.]?キホーテ|^ドンキ|^(スーパーセンター|メガセンター|スーパー)?\s*トライアル|^(ミスターマックス|MR\.?\s*MAX)|^ダイレックス|^ロヂャース|^ジェーソン|^ジャパン' + END + r'|^(ディスカウントスーパー)?(オーケー|OKストア)|^OK' + END + r'|^ビッグ[・\-]?(エー|A)|業務(用)?スーパー|^ザ[・\s]?ビッグ|^ラ[・\s]*ムー|^ディオ' + END + r'|^サンディ' + END + r'|^アコレ|^コストコ|^COSTCO|^(スーパーセンター)?PLANT|^ルミエール' + END + r'|^ロピア|^多慶屋|^エスポット|パレッテ|ビッグヨーサン|プライスカット|カウボーイ|ディスカウント|激安')
NOTDR = re.compile(r'メガネ|眼鏡|跡地|予定地|^コスモス薬局|ドラッグトレイン|^ライフ')
DR = re.compile(r'マツモトキヨシ|マツキヨ|(?<!調剤)ドラッグ|ドラック|どらっぐ|ウ[エェ]ルシア|WELCIA|ツルハ|^スギ薬局|ココカラ|^コスモス($|\s|.*店$)|コスモス薬品|クリエイト(SD|エス)|^クリエイト' + END + r'|カワチ|クスリ|くすり|薬のヒグチ|アインズ|^CREATE|ドテランド|スギヤマ|クスリ岩崎|ゲンキー|GENKY|キリン堂|トモズ|TOMOD|セイムス|サツドラ|ザグザグ|薬王堂|ウェルパーク|コクミン|セイジョー|ウォンツ|WANTS|フィットケア|杏林堂|ぱぱす|ライフォート|アカカベ|V\s*[・.]?\s*DRUG|DRUG', re.I)
CV = re.compile(r'^(セブン-?イレブン|7[\s-]*ELEVEN|SEVEN|ファミリーマート|FAMILY\s?MART|ローソン|LAWSON|ナチュラルローソン|ミニストップ|MINI\s?STOP|セイコーマート|SEICOMART|デイリーヤマザキ|DAILY YAMAZAKI|ニューデイズ|スリーエフ|NEWDAYS|ポプラ' + END + ')', re.I)
OLD = re.compile(r'サークルK|CIRCLE\s?K|サンクス|SUNKUS|セーブオン|ココストア|^AM/?PM', re.I)   # もう無いチェーン
SM = re.compile(r'まいばすけっと|ミニピアゴ|MINIピアゴ|マックスバリュ')
GMS = re.compile(r'^(イオン|AEON|イオンスタイル|アピタ|ピアゴ|イトーヨーカドー|ゆめタウン|イズミヤ|平和堂|西友|ライフ)(?=$|\s|.*店$)')
nf = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s or '')).strip()
JA = re.compile(r'[ぁ-んァ-ヶ一-龠]')

def name(t):
    n = nf(t.get('name')); j = nf(t.get('name:ja')); b = nf(t.get('brand:ja') or t.get('brand'))
    x = n if JA.search(n) else j or (b if b and JA.search(b) else '') or n or b
    x = re.sub(r'^セブン-?イレブン ?\(Seven-Eleven\)', 'セブン-イレブン', x)
    br = nf(t.get('branch'))
    if br and br not in x and not x.endswith('店'): x += ' ' + (br if br.endswith('店') or not JA.search(br) else br + '店')
    return x[:40]

def kind(t):
    s, am = t.get('shop', ''), t.get('amenity', '')
    if any(k.startswith(('disused', 'abandoned')) and k.split(':')[-1] in ('shop', 'name', 'brand', 'disused') for k in t) and not s: return None
    if s in ('optician', 'medical_supply', 'clothes', 'video'): return None
    if s == 'convenience' and any(OLD.search(nf(t.get(k))) for k in ('name', 'brand', 'name:ja')): return None
    if t.get('disused') == 'yes' or t.get('end_date'): return None
    c = [x for x in (name(t).upper(), nf(t.get('brand:ja') or t.get('brand')).upper()) if x]
    m = lambda r: any(r.search(x) for x in c)
    if m(DR) and not m(NOTDR): return None if any('調剤' in x for x in c) and s != 'chemist' else 3
    if m(DS): return 1
    if m(SM): return 0
    if s == 'supermarket': return 2 if m(CV) else 0
    if s == 'convenience': return 2
    if s == 'chemist': return None   # チェーンの名前に当たらない店は、薬局・化粧品店・営業所などが混ざるため入れない
    if s in ('department_store', 'general', 'mall') and c and GMS.search(c[0]) and 'モール' not in c[0] and 'タウン' not in c[0].replace('ゆめタウン', ''): return 0
    if s == 'mall' and c and c[0].startswith('イオンモール'): return 9   # 近くにイオンの登録が無いときだけ使う
    return None

def chain(n):   # 重なりを見つけるための、チェーンの名前
    n = nf(n).upper().replace('・', '').replace('-', '').replace(' ', '')
    for k, r in (('ウエルシア', 'ウ[エェ]ルシア|WELCIA'), ('ツルハ', 'ツルハ'), ('マツキヨ', 'マツモトキヨシ|マツキヨ'), ('スギ', '^スギ'), ('ココカラ', 'ココカラ'), ('セイムス', 'セイムス'), ('クリエイト', 'クリエイト'), ('アオキ', 'クスリのアオキ'), ('コスモス', 'コスモス'), ('セブン', '^セブンイレブン|^7ELEVEN'), ('ファミマ', '^ファミリーマート|^FAMILYMART'), ('ローソン', 'ローソン|^LAWSON'), ('ドンキ', 'ドンキ'), ('イオン', '^イオン|^AEON'), ('マックスバリュ', 'マックスバリュ|MAXVALU'), ('キリン堂', 'キリン堂'), ('カワチ', 'カワチ')):
        if re.search(k if not r else r, n): return k
    return n[:4]

far = lambda a, b, la, lo: math.hypot((a - la) * 110950, (b - lo) * 111320 * math.cos(math.radians(la)))
def swap(keep, g, k, rx, drop, L, osmpos):   # 1つのチェーンを公式の店 L=[店名,緯度,経度,細かさ] に合わせる
    rx = re.compile(rx, re.I); W = [s for s in keep if s[0] == k and rx.search(s[1])]; rest = [s for s in keep if not (s[0] == k and rx.search(s[1]))]
    gr = collections.defaultdict(list); P = []
    for j, w in enumerate(W): gr[int(w[2] * 50), int(w[3] * 50)].append(j)
    for i, x in enumerate(L):
        for j in [j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in gr[int(x[1] * 50) + a, int(x[2] * 50) + b]]:
            m = far(W[j][2], W[j][3], x[1], x[2]); same = W[j][1] == x[0]
            if m < (1500 if x[3] < 2 or same else 300): P.append((not same, m, i, j))
    a, b = {}, set()
    for _, m, i, j in sorted(P):
        if i not in a and j not in b: a[i] = j; b.add(j)
    out = []; add = vague = 0
    for i, x in enumerate(L):
        if i in a and osmpos: out.append([k, x[0], W[a[i]][2], W[a[i]][3], chain(x[0])])
        elif x[3] == 2: out.append([k, x[0], x[1], x[2], chain(x[0])]); add += i not in a
        else: vague += 1
    left = [w for j, w in enumerate(W) if j not in b]; on = collections.defaultdict(list)
    for s in out: on[int(s[2] * 200), int(s[3] * 200)].append(s)
    near = lambda w, d: any(far(w[2], w[3], s[2], s[3]) < d for p in (-1, 0, 1) for q in (-1, 0, 1) for s in on[int(w[2] * 200) + p, int(w[3] * 200) + q])
    stay = [] if drop else [w for w in left if not near(w, 400)]
    rest = [s for s in rest if s[1] or s[0] != k or not near(s, 60)]   # 店名のない登録が同じ場所にあれば外す
    REP.append([g, len(L), len(W), len(a), add, len(left) - len(stay), vague])
    return rest + out + stay
REP = []
def official(keep):
    d = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(d, f)))
    A = J('shoken_atp.json')['s']; seen = set()
    for g, _, _, k, _, rx, drop in CH:
        if g not in seen and A.get(g): seen.add(g); keep = swap(keep, g, k, rx, drop, [[n, la, lo, 2] for n, la, lo, _ in A[g]], False)
    B = J('shoken_official.json')
    for g, (k, rx, drop) in OFF.items():
        if g in B: keep = swap(keep, g, k, rx, drop, [[n, la, lo, f] for n, _, la, lo, f in B[g]['s'] if f], True)
    X = J('shoken_extra.json')['s']; gr = collections.defaultdict(list); n0 = 0
    for q in keep: gr[int(q[2] * 100), int(q[3] * 100)].append(q)
    for k, n, la, lo in X:
        c = chain(n)
        if any(q[0] == k and q[4] == c and far(la, lo, q[2], q[3]) < 300 for a in (-1, 0, 1) for b in (-1, 0, 1) for q in gr[int(la * 100) + a, int(lo * 100) + b]): continue
        q = [k, n, la, lo, c]; keep.append(q); gr[int(la * 100), int(lo * 100)].append(q); n0 += 1
    print('公式の一覧を使わないチェーンで足した', n0)
    print('チェーン:公式・OpenStreetMap・一致・足した・消した・場所が決まらず見送り')
    for r in REP: print(*r)
    print('合計', *[sum(r[i] for r in REP) for i in range(1, 7)])
    return keep

# 食品営業許可・届出の公開データ(fetch_shoken_food.py)との突き合わせ。(まとまり, 種類, 今の店の見分け方, 1=公開データに無く店名もあやしい店は消す)
FOOD = [('コスモス', 3, r'コスモス', 1), ('業務スーパー', 1, r'業務用?スーパー', 0), ('サンドラッグ', 3, r'サンドラッグ', 0), ('クスリのアオキ', 3, r'(クスリ|くすり|薬)のアオキ', 0), ('ゲンキー', 3, r'ゲンキー|GENKY', 0), ('薬王堂', 3, r'薬王堂', 0), ('ダイレックス', 1, r'ダイレックス', 0), ('サツドラ', 3, r'サツドラ|サッポロドラッグ', 0), ('キリン堂', 3, r'キリン堂', 0), ('ザグザグ', 3, r'ザグザグ', 0)]
HEAD = {'コスモス': 'ドラッグコスモス', 'サツドラ': 'サツドラ'}
def food(keep):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shoken_food.json')
    if not os.path.exists(f): return keep
    F = json.load(open(f))['s']; day = datetime.date.today().isoformat()
    for g, k, rx, drop in FOOD:
        rx = re.compile(rx, re.I); L = [x for x in F if x[0] == g and x[3] and not (x[7] and x[7] < day) and not re.search(r'フードサービス|調剤|事務|倉庫|センター|店内(?!$)', x[1])]
        if g == 'コスモス': L = [x for x in L if re.search(r'ドラッ?[グク]|ドラック|薬品', x[1])]
        bn = lambda n: re.sub(r'[\s・()（）\-]|店内?$|薬局', '', rx.split(nf(n))[-1]).replace('薬品', '').replace('ヶ', 'ケ').replace('ケ', 'が').replace('ノ', 'の').replace('之', 'の')
        W = []
        for x in sorted(L, key=lambda x: (x[5] != '', x[1])):   # 同じ店の二重の届出を1つに
            if x[5] in ('1', '2', '3'): continue   # 町の中心までしか分からない場所は使わない
            if any((bn(x[1]) == bn(w[1]) and far(x[3], x[4], w[3], w[4]) < 5000) or far(x[3], x[4], w[3], w[4]) < 80 for w in W): continue
            W.append(x)
        M = [q for q in keep if q[0] == k and rx.search(q[1])]; ids = {id(q) for q in M}; keep = [q for q in keep if id(q) not in ids]; use = set(); rest = []; add = []
        def pick(x, ok):
            c = sorted((far(x[3], x[4], q[2], q[3]), j) for j, q in enumerate(M) if j not in use and abs(x[3] - q[2]) < .06 and abs(x[4] - q[3]) < .07)
            return next((j for m, j in c if ok(m, M[j])), None)
        for x in W:   # 1回目=店名が同じ(5km以内)
            j = pick(x, lambda m, q: m < 5000 and bn(q[1]) and bn(q[1]) == bn(x[1]))
            if j is None: rest.append(x)
            else: use.add(j)
        for x in rest:   # 2回目=近い店(500m以内)
            j = pick(x, lambda m, q: m < 500)
            nm = re.sub(r'\s+', ' ', (HEAD.get(g, g) + ' ' + re.sub(r'^\s*薬品', '', rx.split(nf(x[1]))[-1]).strip())).strip()
            nm = nm if nm.endswith('店') else re.sub('店内$', '店', nm)
            if j is None: add.append([k, nm[:40], x[3], x[4], chain(nm)])
            else:
                use.add(j)
                if not bn(M[j][1]): M[j][1] = nm[:40]   # 店名のない登録に店名を入れる
        out = [j for j, q in enumerate(M) if drop and j not in use and (not q[1].endswith('店') or re.search(r'ハーモニー|ガーデン|B&D|ファミリー|はず店', q[1]))]
        # 公開データに無い店のうち、公開データの店のすぐ近くにあるものは同じ店の二重の登録とみて外す
        out += [j for j, q in enumerate(M) if j not in use and j not in out and any(far(q[2], q[3], x[3], x[4]) < (300 if drop or not bn(q[1]) else 100) for x in W)]
        if out: print('外した店', g, [[M[j][1], round(M[j][2], 4), round(M[j][3], 4)] for j in out])   # あとで理由を追えるように残す
        M = [q for j, q in enumerate(M) if j not in out]; keep += M + add
        print('公開データ', g, '届出', len(W), '一致', len(use), '足した', len(add), '外した', len(out), '計', len(M) + len(add))
    return keep

TIDY = re.compile('|'.join(f'(?:{x[2]})' for x in FOOD), re.I)
def tidy(keep):   # 食品営業の届出を使うチェーンの仕上げ:店ではない登録を外す・店名の後ろの業者名や売場名を取る・同じ店名が近くに2つあれば1つにする
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shoken_food.json'); F = collections.defaultdict(list); rest = []; M = []; ng = []; dup = []
    key = lambda n: re.sub(r'^.*(?=コスモス)', '', re.sub(r'[\s・]', '', nf(n)))
    for q in keep: (M if TIDY.search(q[1]) else rest).append(q)
    ok = []
    for q in M:
        n = q[1]
        if re.search(r'ヤマト運輸|PC$|号車|自動車営業| 事業$|洋菓子|コスモス館', n): ng.append(n); continue
        m = TIDY.search(n); t = re.sub(r'^(.*?(?<!商)店)(?:[\s(（].*|店|(?:青果|鮮魚|精肉|惣菜)部.*|大三ミート.*|AC・STORE)$', r'\1', n[m.end():]); q[1] = n[:m.end()] + t; ok.append(q)
    if os.path.exists(f):
        for x in json.load(open(f))['s']:
            if x[3]: F[key(x[1])].append(x)
    near = lambda q: min([far(q[2], q[3], x[3], x[4]) for x in F.get(key(q[1]), [])] or [9e9])   # 届出の場所に近いほうを残す
    G = collections.defaultdict(list)
    for q in sorted(ok, key=near):
        g = G[q[0], key(q[1])]
        if q[1].endswith('店') and any(far(q[2], q[3], w[2], w[3]) < 2500 for w in g): dup.append(q[1]); continue
        g.append(q); rest.append(q)
    print('仕上げ 店ではない登録', len(ng), ng, '/同じ店の二重', len(dup), dup)
    return rest

def fix(keep):   # 当サイトで確かめた開店・閉店(tools/shoken_stores_fix.json)を足し引きする
    F = json.load(open(os.path.join(os.path.dirname(__file__), 'shoken_stores_fix.json')))
    for x in F['del']:
        n = len(keep); keep = [s for s in keep if not (x['n'] in s[1] and far(s[2], s[3], x['la'], x['lo']) < 150)]
        print('直し・消す', x['n'], n - len(keep), '店')
    for x in F['add']:
        c = chain(x['n']); q = [s for s in keep if s[0] == x['k'] and far(s[2], s[3], x['la'], x['lo']) < 120 and (s[1] == x['n'] or (s[4] == c and not (s[1].endswith('店') and s[1] != x['n'])))]
        if q: print('直し・もう登録がある', x['n'], '=', q[0][1])
        else: keep.append([x['k'], x['n'], x['la'], x['lo'], c]); print('直し・足す', x['n'])
    return keep

def main(raw, check):
    d = json.load(open(raw)); L = []
    for ty, i, la, lo, t in d['e']:
        k = kind(t)
        if k is None: continue
        n = name(t); L.append([k, n, la, lo, chain(n) if n else ''])
    # 詳しい名前を先に残し、同じチェーンが120m以内にあれば1つにまとめる
    L.sort(key=lambda x: (x[0] == 9, -(x[1].endswith('店')), -len(x[1])))
    grid = collections.defaultdict(list); keep = []; dup = 0
    for s in L:
        k, n, la, lo, c = s; gx, gy = int(la * 250), int(lo * 200); near = [q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in grid[gx + a, gy + b]]
        dist = lambda q: math.hypot((q[2] - la) * 110950, (q[3] - lo) * 111320 * math.cos(math.radians(la)))
        def same(q):
            m = dist(q)
            if k == 9: return q[4] == 'イオン' and m < 400
            if q[0] != k: return q[4] == c and m < 60
            if not n: return m < 60
            # 2つとも「〇〇店」で名前が違えば別の店(向かい合わせのコンビニなど)
            if q[4] != c: return False
            return m < (25 if n.endswith('店') and q[1].endswith('店') and n != q[1] else 120)
        if any(same(q) for q in near): dup += 1; continue
        if k == 9: s[0] = 0
        grid[gx, gy].append(s); keep.append(s)
    keep = fix(tidy(food(official(keep))))
    return save(keep, d['t'][:10], dup, check)

def save(keep, day, dup, check):
    m = collections.defaultdict(list)
    for k, n, la, lo, _ in keep: m[f'{int(la * 1.5):02d}{int(lo - 100):02d}'].append([k, n, round(la * 1e5), round(lo * 1e5)])
    cnt = [sum(x[0] == k for x in keep) for k in range(4)]
    print('残した店', len(keep), '種類ごと', cnt, '重なり', dup, 'ファイル', len(m))
    if check: return keep
    ix = os.path.join(OUT, 'index.json')
    if os.path.exists(ix):
        old = json.load(open(ix))['n']
        for k in range(4):
            if cnt[k] < old[k] * .95: raise SystemExit(f'種類{k}の店数が {old[k]}→{cnt[k]} と5%をこえて減ったため、更新しません')
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.json'): os.remove(os.path.join(OUT, f))   # LICENSE.txt は残す
    for k, v in m.items(): v.sort(key=lambda x: (x[2], x[3], x[1])); json.dump(v, open(os.path.join(OUT, k + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    v = hashlib.md5(json.dumps(sorted(m.items()), ensure_ascii=False).encode()).hexdigest()[:8]   # 中身が変わったときだけ変わる印(古い表示が残らないように)
    json.dump({'t': day, 'v': v, 'n': cnt, 'f': sorted(m)}, open(ix, 'w'), separators=(',', ':'))
    return keep
if __name__ == '__main__': main(sys.argv[1], '--check' in sys.argv)
