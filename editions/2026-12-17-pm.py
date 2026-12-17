# 17 Dec afternoon IST edition: the 3:15 am edition plus news through midday 17 Dec (web search; feeds blocked here).
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "2026-12-17.py")).read().split("now = datetime.now(timezone.utc)")[0]
ns = {"__file__": os.path.join(here, "2026-12-17.py")}; exec(src, ns)
R, run = ns["R"], ns["run"]
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
AIE = ("AI E News digest, 17 Dec", "https://aienews.org/digest/2026-12-17/")
NEW = [
 ("research","OpenAI says it will not build AI that improves itself without humans in charge","Head of Alignment Kai Chen wrote that OpenAI rules out full recursive self-improvement, where AI develops AI with no human directing it; its RSI team is renamed Research Intelligence.","The leading AI lab is promising to keep people in control of how AI gets smarter.","17",[("AI TLDR","https://ai-tldr.dev/releases/openai-preserving-human-understanding/"),("Crypto Briefing","https://cryptobriefing.com/openai-renames-rsi-team-research-intelligence/")]),
 ("markets","Anthropic shares are up about 60% in three weeks","The Information reports the stock reached $131.40 on Wednesday, from $81.91 before Thanksgiving.","Investors are betting heavily on Anthropic, which raises the stakes for its next results.","17",[("The Information","https://www.theinformation.com/articles/anthropics-rally-openais-ipo-timing")]),
 ("india","Indian Army gets its own AI model, PRATHAM","Built by Neuralix and trained on military data, it works without the internet and declines to answer when unsure.","India is building its own AI for defence rather than relying on foreign tools.","17",[("The Print","https://theprint.in/defence/pratham-indian-army-gets-its-own-ai-model-trained-on-military-data-designed-to-work-without-internet/3128432/")]),
 ("policy","Microsoft and Amazon join the White House's voluntary AI safety pact","They join six other tech companies; Microsoft's Brad Smith warned the industry is struggling with cyberattacks.","Big companies are signing on to US safety promises, though they are voluntary.","17",[("BBC","https://www.bbc.co.uk/news/articles/cq98xxl48wy6o")]),
 ("chips","SpaceX reportedly plans its own AI chip with Broadcom; Musk denies it","A report says production could start as early as mid-2028; Elon Musk called the report not true.","Big AI users keep trying to cut their dependence on Nvidia.","16",[("Unite AI","https://www.unite.ai/spacex-reportedly-turns-to-broadcom-for-in-house-ai-chip/")]),
 ("india","Government weighs law changes over AI threats to women's safety online","The IT ministry (MeitY) is considering legal changes as AI-made fakes and harassment rise.","India may tighten rules on AI-made fake images and videos.","17",[AIE]),
 ("india","Court asks Andhra Pradesh government to explain land taken for a Reliance AI data centre","The High Court wants the state's reply on the land acquisition.","Legal delays could slow India's biggest AI data centre plans.","17",[AIE]),
 ("india","Government sets up a centre for AI and cybersecurity startups","MeitY and STPI are setting up the IGNITE Centre to support young companies.","More government help for Indian AI startups.","17",[AIE]),
]
allr = {r[1]: r for r in R + NEW}
beal = "OpenAI paper claims a proof of Beal's Conjecture"
b = list(allr[beal]); b[2] = b[2] + " Mathematicians have not yet confirmed the proof."; allr[beal] = tuple(b)
first = [NEW[0][1], beal, "Anthropic's AI agents now outnumber its staff about eight to one",
 "Four US states sue OpenAI, Anthropic, Google and Meta over AI risks", NEW[1][1],
 "OpenAI reportedly weighs a stock market listing as soon as spring", "Anthropic in talks to borrow about $17 billion to buy Nvidia chips",
 NEW[2][1], NEW[3][1], "Google's Gemini Titanium found over 100 unknown security flaws in 48 hours"]
order = [r[1] for r in R + NEW]
R = [allr[h] for h in first] + [allr[h] for h in order if h not in first]
now = datetime.now(timezone.utc)
stories = []
for i, (sec, h, s, w, day, srcs) in enumerate(R):
    stories.append({"id": f"s{i}", "section": sec, "headline": h, "summary": s, "why_it_matters": w,
        "label": "Multiple outlets" if len(srcs) > 1 else "Single outlet", "score": round(100 - i, 1),
        "published": f"2026-12-{day}T12:00:00+00:00",
        "sources": [{"name": n, "url": u, "kind": "digest"} for n, u in srcs], "_context": ""})
names = sorted({n for r in R for n, _ in r[5]})
health = [{"name": n, "ok": True, "items": sum(1 for r in R if any(x[0] == n for x in r[5]))} for n in names]
ist = now.astimezone(ZoneInfo("Asia/Kolkata"))
run.write_outputs(stories, health, now, 72, False, "Updated " + ist.strftime("%-d %B, %-I:%M %p").replace("AM","am").replace("PM","pm") + " India time")
