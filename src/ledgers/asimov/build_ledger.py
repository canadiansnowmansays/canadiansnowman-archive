"""The Asimov Gap: A Thematic Ledger.

  python3 src/ledgers/asimov/build_ledger.py pending
      lists Asimov Gap posts in src/data/posts.json that the ledger does not hold yet
  python3 src/ledgers/asimov/build_ledger.py add <slug> <TRACK> [ALSO ...]
      files a pending post under a track letter (A-L, or X for a Dispatch), with optional cross-tags
  python3 src/ledgers/asimov/build_ledger.py build [artifact_out.html]
      writes src/ledgers/asimov-gap-ledger.html for the archive and, if given, the page for the live artifact

Queued (not yet posted) parts come from queued.json, which queue_sync.py refreshes from the queue page.

Tracks: A Big Questions, B Containment Files, C Washington/Lobby/Money, D Builders, E China & World,
F Work/Skill/Cognitive Cost, G Truth/Elections/Information, H Harms Close to Home, I Risk Debate,
J Pushback, K Minds/Morals/Machine, L Writing With the Machine, X Dispatches.
"""
import json, os, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
POSTS = os.path.join(HERE, "..", "..", "data", "posts.json")
SUB = "https://canadiansnowmansays.substack.com/p/"

def load(): return json.load(open(DATA, encoding="utf-8"))
def save(d): json.dump(sorted(d, key=lambda o: o["d"]), open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

def pending():
    have = {o["u"].rsplit("/", 1)[1] for o in load()}
    ps = json.load(open(POSTS, encoding="utf-8"))
    return sorted([p for p in ps if "asimov" in (str(p.get("section", "")) + p["title"]).lower()
                   and p["slug"] not in have and p["slug"] != "the-asimov-gap-series-navigation"], key=lambda p: p["date"])

def entry(p, k, also):
    t = re.sub(r"^(The )?Asimov Gap:\s*", "", p["title"]).strip()
    sub = p.get("subtitle") or ""
    m = re.match(r"Part (\d+)[:\s]\s*", sub)
    part, hook = (m.group(1), sub[m.end():]) if m else ("", re.sub(r"^Dispatch:\s*", "", sub))
    if not m: part = "Dispatch" if ("dispatch" in (t + sub).lower()) else "Special"
    o = dict(d=p["date"][:10], t=t, u=SUB + p["slug"], h=hook, p=part, k=k)
    if also: o["x"] = [a for a in also if a != k]
    return o

cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
if cmd == "pending":
    for p in pending(): print(p["date"][:10], p["slug"], "|", p["title"], "|", p.get("subtitle", ""))
elif cmd == "add":
    slug, k, also = sys.argv[2], sys.argv[3].upper(), [a.upper() for a in sys.argv[4:]]
    p = next(p for p in pending() if p["slug"] == slug)
    d = load(); d.append(entry(p, k, also)); save(d); print("added", p["title"], "->", k, also)
else:
    posted = load()
    have = {int(o["p"]) for o in posted if str(o["p"]).isdigit()}
    qf = os.path.join(HERE, "queued.json")
    queued = json.load(open(qf, encoding="utf-8")) if os.path.exists(qf) else []
    skipped = [o for o in queued if not o.get("k")]
    queued = sorted([dict(d=o["d"], t=o["t"], u="", h="", p=str(o["n"]), k=o["k"], q=1, **({"x": o["x"]} if o.get("x") else {}))
                     for o in queued if o.get("k") and o["n"] not in have], key=lambda o: int(o["p"]))
    for o in skipped:
        print("not shown, needs a track (queue_sync.py setq):", o["n"], o["t"])
    d = json.dumps(sorted(posted, key=lambda o: o["d"]) + queued, ensure_ascii=False)
    rd = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read()
    page = rd("head.html") + rd("body.html") + rd("script.js").replace("__DATA__", d)
    # the "Last updated" line at the top carries the date of this build, Toronto time
    now = datetime.now(ZoneInfo("America/Toronto"))
    page = page.replace("__UPDATED__", f"{now.day} {now:%B %Y}", 1)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(page)
    # the archive adds its own sticky bar at the top; move the ledger's search bar below it
    arch = page.replace("</head>", "<style>.bar{top:34px}</style>\n</head>", 1)
    open(os.path.join(HERE, "..", "asimov-gap-ledger.html"), "w", encoding="utf-8").write(arch)
    print("built", len(posted), "posted and", len(queued), "queued entries")
