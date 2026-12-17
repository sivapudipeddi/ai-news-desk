#!/usr/bin/env python3
"""AI News Desk pipeline.

Collects AI news from free RSS and Atom feeds, merges duplicate stories,
sorts them into sections, ranks them, optionally asks Claude to write the
headline, summary and "why it matters for investors" line, and writes:

  site/news.json         data the live page reads
  site/index.html        the live page (reads news.json), for GitHub Pages
  build/standalone.html  the same page with the data built in (for previews)

Usage:
  python3 pipeline/run.py                     # fetch live feeds
  python3 pipeline/run.py --from-dir fixtures # read saved feed files instead
Claude summaries run only when ANTHROPIC_API_KEY (or another Anthropic
credential) is available and the anthropic package is installed.
"""
import argparse, email.utils, html, json, math, os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; AINewsDesk/0.2)"

SECTIONS = [
    # key, name, colour, one-line description, keyword patterns (checked in this order)
    ("india", "India", "#e65100", "AI news from and about India.",
     r"\bindia|\bindian\b|bengaluru|bangalore|infosys|\btcs\b|wipro|\brupees?\b|\bcrore\b|sarvam"),
    ("markets", "Public markets", "#166534", "Earnings, share moves and listings tied to AI.",
     r"earnings|quarterly|shares? (rose|fell|jump|slid|drop)|stock|nasdaq|s&p|\bipo\b|market cap|wall street|guidance"),
    ("money", "Funding and deals", "#111111", "Who raised money, who bought whom, and at what price.",
     r"\braises?\b|\braised\b|funding|series [a-f]\b|\bseed\b|valuation|acquir|acquisition|merger|\binvests?\b|venture"),
    ("policy", "Policy and law", "#d0021b", "Governments, courts and regulators setting the rules.",
     r"regulat|\blaw\b|\bbill\b|senate|congress|parliament|\bact\b|lawsuit|\bsues?\b|court|copyright|\bban\b|export control|government|antitrust|\bftc\b|\beu\b"),
    ("chips", "Chips and hardware", "#6b3fd4", "The processors AI runs on and the companies that make them.",
     r"\bchips?\b|\bgpus?\b|nvidia|\btpu|semiconductor|tsmc|\bamd\b|wafer|\bhbm\b|blackwell|asic|intel"),
    ("datacenters", "Data centers and energy", "#b45309", "The buildings, power and cooling behind AI.",
     r"data ?cent(er|re)|power|energy|gigawatt|megawatt|nuclear|\bgrid\b|cooling"),
    ("robotics", "Robotics", "#c77700", "Robots, humanoids and self-driving vehicles.",
     r"robot|humanoid|self-driving|autonomous vehicle|waymo|drone"),
    ("research", "Research", "#1d3a8a", "Papers, benchmarks and what scientists found.",
     r"\bpaper\b|arxiv|research|study|benchmark|scientists|researchers"),
    ("agents", "Agents and products", "#0a8a4a", "AI that does tasks for people, and the apps built on it.",
     r"\bagents?\b|agentic|assistant|copilot|\bapp\b|feature|launch"),
    ("models", "Models and labs", "#1450d2", "New AI models and the labs that build them.",
     r"\bmodels?\b|\bllm|\bgpt|gemini|claude|llama|open-weight|release"),
]
SECTION_KEYS = [s[0] for s in SECTIONS]
AI_WORDS = re.compile(r"\bai\b|artificial intelligence|\bllm|\bgpt|openai|anthropic|nvidia|machine learning|chatbot|gemini|claude|deepmind|neural|robot|humanoid", re.I)
STOP = set("a an the and or of to in on for with by from at as is are was be its it this that new how why what after over into vs says said will can has have more than about".split())
PRIMARY_KINDS = {"lab", "company"}


# ---------- collect ----------
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def text(el):
    return "".join(el.itertext()).strip() if el is not None else ""


def clean(s):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", s).strip()


def parse_date(s):
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def parse_feed(raw):
    """Return [{title, link, desc, published}] for RSS 2.0, RSS 1.0 or Atom."""
    root = ET.fromstring(raw)
    for el in root.iter():  # drop namespaces so one set of tag names works
        if "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    out = []
    for it in list(root.iter("item")) + list(root.iter("entry")):
        link = text(it.find("link"))
        if not link:
            for l in it.findall("link"):
                if l.get("rel", "alternate") == "alternate" and l.get("href"):
                    link = l.get("href"); break
        out.append({
            "title": clean(text(it.find("title"))),
            "link": link.strip(),
            "desc": clean(text(it.find("description")) or text(it.find("summary")) or text(it.find("content"))),
            "published": parse_date(text(it.find("pubDate")) or text(it.find("published"))
                                    or text(it.find("updated")) or text(it.find("date"))),
        })
    return out


def collect(feeds, now, window_h, from_dir=None, per_feed=15):
    items, health = [], []
    cutoff = now - timedelta(hours=window_h)
    for f in feeds:
        try:
            if from_dir:
                p = os.path.join(from_dir, re.sub(r"[^a-z0-9]+", "-", f["name"].lower()).strip("-") + ".xml")
                if not os.path.exists(p):
                    health.append({"name": f["name"], "ok": False, "items": 0, "note": "no saved file"}); continue
                raw = open(p, "rb").read()
            else:
                raw = fetch(f["url"])
            got = parse_feed(raw)
        except Exception as e:  # one broken feed must not stop the run
            health.append({"name": f["name"], "ok": False, "items": 0, "note": type(e).__name__}); continue
        kept = []
        for it in got:
            if not it["title"] or not it["link"].startswith("http"):
                continue
            if it["published"] and it["published"] < cutoff:
                continue
            if f.get("filter") and not AI_WORDS.search(it["title"] + " " + it["desc"]):
                continue
            it.update(source=f["name"], kind=f["kind"], weight=f.get("weight", 1))
            kept.append(it)
        kept.sort(key=lambda x: x["published"] or now, reverse=True)
        items += kept[:per_feed]
        health.append({"name": f["name"], "ok": True, "items": len(kept[:per_feed])})
    return items, health


# ---------- merge, sort, rank ----------
def tokens(s):
    return {w for w in re.findall(r"[a-z0-9][a-z0-9.\-]+", s.lower()) if w not in STOP and len(w) > 2}


def cluster(items, threshold=0.4):
    groups = []
    for it in items:
        tk = tokens(it["title"])
        for g in groups:
            inter = len(tk & g["tokens"])
            if tk and inter / len(tk | g["tokens"]) >= threshold:
                g["items"].append(it); g["tokens"] |= tk; break
        else:
            groups.append({"items": [it], "tokens": tk})
    return groups


def pick_section(s):
    s = s.lower()
    for key, *_rest, pat in SECTIONS:
        if re.search(pat, s):
            return key
    return "models"


def first_sentence(s, limit=220):
    s = clean(s)
    m = re.match(r"(.{40,}?[.!?])(\s|$)", s)
    s = m.group(1) if m else s
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + "…"


def build_stories(groups, now):
    stories = []
    for i, g in enumerate(groups):
        its = sorted(g["items"], key=lambda x: (x["kind"] not in PRIMARY_KINDS, -x["weight"]))
        lead = its[0]
        seen, sources = set(), []
        for it in its:
            if it["source"] not in seen:
                seen.add(it["source"]); sources.append({"name": it["source"], "url": it["link"], "kind": it["kind"]})
        dates = [it["published"] for it in its if it["published"]]
        pub = max(dates) if dates else now
        age_h = max(0.0, (now - pub).total_seconds() / 3600)
        base = sum(next(x["weight"] for x in its if x["source"] == s["name"]) for s in sources)
        base += 1.5 if any(s["kind"] in PRIMARY_KINDS for s in sources) else 0
        score = round(base * math.exp(-age_h / 36), 3)
        if any(s["kind"] in PRIMARY_KINDS for s in sources):
            label = "Primary source"
        elif len(sources) > 1:
            label = "Multiple outlets"
        else:
            label = "Single outlet"
        stories.append({
            "id": f"s{i}", "section": pick_section(lead["title"] + " " + lead["desc"][:300]),
            "headline": lead["title"], "summary": first_sentence(lead["desc"]) or "",
            "why_it_matters": "", "label": label, "score": score,
            "published": pub.isoformat(), "sources": sources,
            "_context": "\n".join(f"{it['source']}: {it['title']} — {it['desc'][:600]}" for it in its[:4]),
        })
    stories.sort(key=lambda s: s["score"], reverse=True)
    return stories


# ---------- Claude summaries (optional) ----------
def enrich_with_claude(stories, limit=60):
    try:
        import anthropic
    except ImportError:
        print("anthropic package not installed; keeping feed summaries", file=sys.stderr); return False
    try:
        client = anthropic.Anthropic()
    except Exception as e:
        print(f"no Anthropic credentials ({type(e).__name__}); keeping feed summaries", file=sys.stderr); return False
    batch = stories[:limit]
    payload = "\n\n".join(f"[{s['id']}]\n{s['_context']}" for s in batch)
    schema = {
        "type": "object",
        "properties": {"stories": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "section": {"type": "string", "enum": SECTION_KEYS},
                "headline": {"type": "string"},
                "summary": {"type": "string"},
                "why_it_matters": {"type": "string"},
                "importance": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
            },
            "required": ["id", "section", "headline", "summary", "why_it_matters", "importance"],
            "additionalProperties": False,
        }}},
        "required": ["stories"], "additionalProperties": False,
    }
    prompt = (
        "You are the editor of AI News Desk, a short daily brief on artificial intelligence. Readers are a curious "
        "investor and his father, who is not a technologist; both should understand every line.\n"
        "For each story below (each starts with its [id]), using ONLY facts stated in its text:\n"
        "- section: the best fit from " + ", ".join(SECTION_KEYS) + "\n"
        "- headline: plain, neutral, under 12 words, no hype\n"
        "- summary: one sentence with the key fact and any figures exactly as reported\n"
        "- why_it_matters: one short sentence in plain everyday words on what it means for ordinary people, "
        "businesses or investors; no jargon; "
        "say 'Unclear yet' if the text gives no basis\n"
        "- importance: 1 (minor) to 5 (market-moving)\n"
        "Spell out acronyms the first time. Never add facts, numbers or names not in the text.\n\n" + payload
    )
    try:
        resp = client.beta.messages.create(
            model=os.environ.get("NEWS_MODEL", "claude-opus-5-5"),
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        print(f"Claude call failed ({type(e).__name__}: {e}); keeping feed summaries", file=sys.stderr); return False
    if resp.stop_reason in ("refusal", "max_tokens"):
        print(f"Claude stopped ({resp.stop_reason}); keeping feed summaries", file=sys.stderr); return False
    data = json.loads(next(b.text for b in resp.content if b.type == "text"))
    by_id = {s["id"]: s for s in batch}
    for r in data["stories"]:
        s = by_id.get(r["id"])
        if not s:
            continue
        s.update(section=r["section"], headline=r["headline"], summary=r["summary"],
                 why_it_matters=r["why_it_matters"])
        s["score"] = round(s["score"] * (0.6 + 0.2 * r["importance"]), 3)
    stories.sort(key=lambda s: s["score"], reverse=True)
    return True


# ---------- output ----------
def write_outputs(stories, health, now, window_h, ai_used, edition_note):
    for s in stories:
        s.pop("_context", None)
    data = {
        "generated_at": now.isoformat(), "window_hours": window_h,
        "summaries_by": "Claude" if ai_used else "feed text",
        "edition_note": edition_note,
        "sections": [{"key": k, "name": n, "color": c, "why": w} for k, n, c, w, _ in SECTIONS],
        "stories": stories, "feeds": health,
    }
    os.makedirs(os.path.join(ROOT, "site"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    blob = json.dumps(data, ensure_ascii=False, indent=1)
    open(os.path.join(ROOT, "site", "news.json"), "w").write(blob)
    tpl = open(os.path.join(ROOT, "pipeline", "template.html")).read()
    open(os.path.join(ROOT, "site", "index.html"), "w").write(tpl)
    inline = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    open(os.path.join(ROOT, "build", "standalone.html"), "w").write(tpl.replace("/*__DATA__*/null", inline))
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-dir", help="read saved feed files instead of fetching")
    ap.add_argument("--window-hours", type=int, default=72)
    ap.add_argument("--feeds", default=os.path.join(ROOT, "pipeline", "feeds.json"))
    ap.add_argument("--now", help="ISO time to treat as now (for replaying saved feeds)")
    ap.add_argument("--no-ai", action="store_true", help="skip Claude summaries")
    ap.add_argument("--note", default="", help="line shown under the masthead")
    a = ap.parse_args()
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    if not now.tzinfo:
        now = now.replace(tzinfo=timezone.utc)
    feeds = json.load(open(a.feeds))
    items, health = collect(feeds, now, a.window_hours, a.from_dir)
    stories = build_stories(cluster(items), now)
    ai = False if a.no_ai else enrich_with_claude(stories)
    data = write_outputs(stories, health, now, a.window_hours, ai, a.note)
    ok = sum(h["ok"] for h in health)
    print(f"{len(items)} items from {ok}/{len(health)} feeds -> {len(data['stories'])} stories; summaries by {data['summaries_by']}")


if __name__ == "__main__":
    main()
