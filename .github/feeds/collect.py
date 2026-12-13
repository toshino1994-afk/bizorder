"""BizOrder ニュース候補の収集(見出し・URL・日付だけ)。
各媒体の公開RSSを読み、直近3日の記事を candidates.json にまとめる。
本文は取得・保存しない。robots.txt で拒否されたページは読まない。
"""
import json, re, sys, time, datetime, urllib.request, urllib.parse, urllib.robotparser
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor

UA = "BizOrderFeedBot/1.0 (+https://bizorder.jp/about.html)"
JST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(JST)
DAYS = 3
COMMON = ["feed", "feed/", "rss", "rss/", "index.rdf", "rss/index.rdf", "rss.xml", "feed.xml", "atom.xml", "?feed=rss2", "index.xml"]
_robots = {}


def allowed(url):
    p = urllib.parse.urlsplit(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=10) as r:
                rp.parse(r.read().decode("utf-8", "ignore").splitlines())
        except Exception:
            rp.parse([])
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def get(url):
    if not allowed(url):
        raise RuntimeError("robots")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read(3_000_000), r.headers.get("Content-Type", "")


def pdate(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            m = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", s)
            if not m:
                return None
            d = datetime.datetime(int(m[1]), int(m[2]), int(m[3]), tzinfo=JST)
    if d.tzinfo is None:
        d = d.replace(tzinfo=JST)
    return d.astimezone(JST)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse(data):
    root = ET.fromstring(data)
    out = []
    for el in root.iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        t = u = d = None
        for c in el:
            n = local(c.tag)
            if n == "title":
                t = (c.text or "").strip()
            elif n == "link":
                u = (c.get("href") or c.text or "").strip() or u
            elif n in ("pubDate", "date", "published", "updated", "issued") and not d:
                d = pdate(c.text)
        if t and u:
            out.append((t, u, d))
    return out


def discover(site):
    data, _ = get(site)
    html = data.decode("utf-8", "ignore")
    links = []
    for m in re.finditer(r"<link[^>]+>", html, re.I):
        tag = m.group(0)
        if re.search(r"application/(rss|atom|rdf)\+xml", tag, re.I):
            h = re.search(r'href=["\']([^"\']+)', tag)
            if h:
                links.append(urllib.parse.urljoin(site, h.group(1)))
    return links + [urllib.parse.urljoin(site, c) for c in COMMON]


def collect(src):
    if src.get("skip"):
        return "", [], "skip:" + src["skip"]
    tried = [src["feed"]] if src.get("feed") else []
    err = ""
    try:
        cands = tried + discover(src["site"])
    except Exception as e:
        cands, err = tried + [urllib.parse.urljoin(src["site"], c) for c in COMMON], f"top:{type(e).__name__}"
    seen = set()
    for f in cands:
        if f in seen:
            continue
        seen.add(f)
        try:
            data, _ = get(f)
            items = parse(data)
        except Exception as e:
            err = f"{type(e).__name__}:{str(e)[:60]}"
            continue
        if items:
            return f, items, ""
    return "", [], err or "no feed"


def main():
    srcs = json.load(open(sys.argv[1], encoding="utf-8"))
    news = json.load(open(sys.argv[2], encoding="utf-8"))
    have = {x[6] for x in news["items"]}
    cut = NOW - datetime.timedelta(days=DAYS)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(collect, srcs))
    feeds, items, seen = [], [], set()
    for s, (f, its, err) in zip(srcs, res):
        n = 0
        for t, u, d in its:
            if u in have or u in seen:
                continue
            if d and d < cut:
                continue
            seen.add(u)
            n += 1
            items.append({"m": s["name"], "ind": s["ind"], "t": t[:120], "u": u, "d": d.strftime("%Y-%m-%d %H:%M") if d else None})
            if n >= 40:
                break
        feeds.append({"name": s["name"], "feed": f, "new": n, "err": err})
    items.sort(key=lambda x: x["d"] or "", reverse=True)
    out = {"generated": NOW.strftime("%Y-%m-%d %H:%M"), "days": DAYS,
           "ok": sum(1 for x in feeds if x["feed"]), "total": len(feeds), "feeds": feeds, "items": items}
    json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"feeds ok {out['ok']}/{out['total']} items {len(items)}")


if __name__ == "__main__":
    main()
