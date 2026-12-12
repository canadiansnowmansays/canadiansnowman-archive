"""Refresh the forthcoming (queued) parts shown in The Asimov Gap: A Thematic Ledger.

The master list is Stephen's "Asimov Gap Queue" artifact (slug b4b9e50d-3286-4cf3-b9a5-303bc4472945),
a ~16 MB page whose script holds `const ROWS=[{"n": ..., "title": ..., "short": ..., "sub": ...,
"html": ..., "tags": ..., "words": ..., "date": "Sat 12 Dec", "kind": "ready", ...}, ...]`.

  1. Read the artifact's index.html in parts with the claude-artifacts read_file tool
     (path "index.html", offset 1 then each next_offset, limit 240) until the end. Results too big
     for the conversation are saved to files: keep every saved file path.
  2. python3 src/ledgers/asimov/queue_sync.py parse <saved file> [<saved file> ...]
     Rebuilds queued.json from the queue: parts that left the queue drop out, renamed or re-dated
     parts update, and a part keeps its track while its title is unchanged. Parts it cannot match
     are listed as NEEDS TRACK.
  3. python3 src/ledgers/asimov/queue_sync.py setq <part number> <TRACK> [ALSO ...]
     for each part listed as NEEDS TRACK (track letters as in build_ledger.py).
  4. python3 src/ledgers/asimov/build_ledger.py build ...   (queued parts already posted are dropped there)
"""
import datetime, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QF = os.path.join(HERE, "queued.json")
MON = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
norm = lambda s: re.sub(r"\W+", " ", s.replace("’", "'").lower()).strip()


def iso(s, today=None):
    today = today or datetime.date.today()
    try:
        _, d, m = s.split()
        m = MON[m[:3]]
    except Exception:
        return ""
    # the queue gives no year: take the year that puts the date nearest today
    cands = [datetime.date(y, m, int(d)) for y in (today.year - 1, today.year, today.year + 1)]
    return min(cands, key=lambda c: abs((c - today).days)).isoformat()


def chunks(paths):
    out = []
    for p in paths:
        raw = open(p, encoding="utf-8").read()
        try:
            d = json.loads(raw)
        except Exception:
            continue
        if not isinstance(d, list) or not d:
            continue
        try:
            meta = json.loads(d[0]["text"])
        except Exception:
            continue
        t = d[-1]["text"]
        t = t[t.find(">") + 1:] if t.startswith("<untrusted-document-") else t
        t = re.sub(r"</untrusted-document-[0-9a-f]+>\s*$", "", t)
        out.append((meta.get("offset", 0), t))
    out.sort()
    return "".join(t for _, t in out)


def parse(text):
    starts = [(m.start(), int(m.group(1))) for m in re.finditer(r'\{"n": (\d+), "title": ', text)]
    rows = {}
    for i, (s, n) in enumerate(starts):
        seg = text[s:(starts[i + 1][0] if i + 1 < len(starts) else len(text))]
        short = re.search(r'"short": "((?:[^"\\]|\\.)*)"', seg)
        tail = seg[seg.rfind('"tags": "'):] if '"tags": "' in seg else seg
        dm = re.search(r'"date": "([^"]*)", "kind": "([^"]*)"', tail)
        if not short:
            continue
        rows[n] = dict(n=n, t=json.loads('"' + short.group(1) + '"'), d=iso(dm.group(1)) if dm else "",
                       kind=dm.group(2) if dm else "")
    return rows


cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "parse":
    paths = [p for a in sys.argv[2:] for p in glob.glob(a)]
    rows = parse(chunks(paths))
    if not rows:
        sys.exit("no queue rows found in those files: nothing changed")
    old = json.load(open(QF, encoding="utf-8")) if os.path.exists(QF) else []
    by_title = {norm(o["t"]): o for o in old}
    new, need = [], []
    today = datetime.date.today().isoformat()
    past = [n for n, r in rows.items() if r["d"] and r["d"] < today]
    rows = {n: r for n, r in rows.items() if n not in past}  # already posted: the posted list has them
    for n, r in sorted(rows.items()):
        prev = by_title.get(norm(r["t"]))
        o = dict(n=n, t=r["t"], d=r["d"] or (prev or {}).get("d", ""), k=(prev or {}).get("k"))
        if prev and prev.get("x"):
            o["x"] = prev["x"]
        new.append(o)
        if not o["k"]:
            need.append(o)
    gone = [o for o in old if norm(o["t"]) not in {norm(r["t"]) for r in rows.values()}]
    json.dump(new, open(QF, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(new)} queued parts ({min(rows)}-{max(rows)}); {len(gone)} left the queue:",
          "; ".join(f'{o["n"]} {o["t"]}' for o in gone) or "none")
    for o in need:
        print("NEEDS TRACK:", o["n"], o["t"], o["d"])
elif cmd == "setq":
    n, k, also = int(sys.argv[2]), sys.argv[3].upper(), [a.upper() for a in sys.argv[4:]]
    q = json.load(open(QF, encoding="utf-8"))
    for o in q:
        if o["n"] == n:
            o["k"] = k
            o.pop("x", None)
            if [a for a in also if a != k]:
                o["x"] = [a for a in also if a != k]
            print("set", n, o["t"], "->", k, also)
    json.dump(q, open(QF, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
else:
    print(__doc__)
