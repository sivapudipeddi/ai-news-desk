# Edition for the morning of 17 Dec 2026 IST: the 16 Dec edition plus later 16 Dec stories (web search; feeds blocked here).
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "2026-12-16.py")).read().split("from zoneinfo import ZoneInfo")[0]
ns = {"__file__": os.path.join(here, "2026-12-16.py")}; exec(src, ns)
R, run = ns["R"], ns["run"]
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
AIW = ("AI Weekly, 16 Dec", "https://aiweekly.co/ai-news-today")
def S(n, u): return [(n, u), AIW]
NEW = [
 ("policy","Four US states sue OpenAI, Anthropic, Google and Meta over AI risks","New Mexico, Rhode Island, Kentucky and New Hampshire filed in federal court in Rhode Island, asking a judge to pause training of new frontier AI models.","If a court agreed, work on the next generation of AI models could be held up.","16",S("CNBC","https://www.cnbc.com/2026/12/16/four-states-sue-anthropic-openai-meta-spacex-over-safety-concerns.html")),
 ("markets","OpenAI reportedly weighs a stock market listing as soon as spring","The Information reports executives discussed making the filing public in late February, with a possible value above $1 trillion.","It would be one of the biggest share sales ever and a major moment for AI investors.","16",S("The Information","https://theinformation.com/articles/openai-executives-discussed-springtime-ipo")),
 ("money","Anthropic in talks to borrow about $17 billion to buy Nvidia chips","Bloomberg reports early talks with Goldman Sachs, Apollo and Blackstone, with the chips themselves as security for the loan.","AI companies are now borrowing heavily, not just raising investor money, to pay for computing.","16",S("Bloomberg","https://www.bloomberg.com/news/articles/2026-12-16/goldman-apollo-weigh-17-billion-chip-debt-deal-for-anthropic")),
 ("markets","Oracle reportedly must refund $13.3 billion after US tightens chip export rules","A report says customers' advance payments will be returned, $6.5 billion within a year; that is a third of the prepayments Oracle's funding plan counts on.","This cuts against Oracle's claim on 16 December that its AI build-out is fully paid for.","16",S("The Defiant","https://thedefiant.io/frontier/ai/oracle-to-refund-13-3b-after-us-ai-chip-curbs")),
 ("chips","Samsung raises its Texas chip investment to as much as $133 billion","Up from $37 billion, with about $75 billion for three new advanced chip factories in Taylor, Texas.","More AI chips would be made in the US, cutting reliance on Taiwan.","16",S("CNBC","https://www.cnbc.com/2026/12/16/samsung-texas-chip-fab-expansion.html")),
 ("robotics","Robot-brain maker Physical Intelligence raises $1.5 billion at a $20.6 billion value","Forbes reports Avenir and Lux Capital led; its new model kept robots on a task for almost 7 minutes, against 39 seconds eight months ago.","Robots that can work for minutes at a time are a step toward useful home and factory robots.","16",[("Forbes","https://www.forbes.com/sites/annatong/2026/12/16/robot-startup-physical-intelligence-raises-15-billion-at-206-billion-valuation/"),("Fortune","https://fortune.com/2026/12/16/physical-intelligence-unveils-a-new-robot-brain-as-openais-skydive-fuels-talk-of-a-chatgpt-moment-for-robotics/")]),
 ("models","Google's Gemini Titanium found over 100 unknown security flaws in 48 hours","Google says five researchers using it found the critical flaws; it is limited to vetted security partners.","AI can now find software weak spots very fast, which helps defenders and worries everyone.","16",S("Google","https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/")),
 ("policy","Google to pay $1 billion to settle US claims over children using Gemini","Reuters reports the FTC settlement covers Gemini access for users under 13, and lets schools turn off AI Mode.","The largest US children's privacy penalty so far, a warning to all AI companies.","16",S("Reuters","https://www.reuters.com/business/google-pay-1-billion-let-schools-opt-out-ai-mode-ftc-settlement-2026-12-16/")),
 ("chips","Trump told Xi the US will export more chips to China, Chinese state media says","The pledge was reported after a dinner at the G20; the US side has not confirmed the details.","More chip sales to China would help Nvidia, but US policy keeps shifting.","16",S("Bloomberg","https://www.bloomberg.com/news/articles/2026-12-16/china-says-trump-vowed-to-cooperate-on-chips-during-xi-dinner")),
 ("money","Banks push back on OpenAI's request for more credit","Reuters reports resistance to expanding OpenAI's unused $5.2 billion credit line; its cash burn is projected at about $45 billion this year.","Even OpenAI is finding lenders cautious about how much AI spending they will fund.","16",S("Reuters","https://www.reuters.com/world/openai-faces-resistance-banks-bid-additional-credit-sources-say-2026-12-16/")),
 ("research","WSJ: quiet hiring freezes tied to AI leave 2 million Americans jobless for six months or more","That is about double three years ago; companies like ServiceNow are holding staff numbers flat instead of hiring.","AI's effect on jobs is starting to show up as fewer new hires rather than mass layoffs.","16",S("Wall Street Journal","https://www.wsj.com/tech/ai/ai-job-market-3f8b974b")),
 ("policy","EU proposes banning firings decided only by AI","The European Commission's plan requires a human to make any decision to fire someone.","Europe is drawing a line on AI making decisions about people's jobs.","15",S("European Commission","https://ec.europa.eu/commission/presscorner/detail/en/ip_26_1024")),
 ("chips","Washington Post: Commerce fast-tracked Nvidia's China chip licences","The report says Nvidia got a quicker licence path while other firms waited.","Questions about favouritism could bring more scrutiny of Nvidia's China sales.","16",S("Washington Post","https://www.washingtonpost.com/business/2026/12/16/inside-commerce-dept-it-fast-tracked-nvidia-while-delaying-others/")),
 ("money","Cyera raises $1 billion at a $20 billion value for AI data security","The round more than doubles its value from $9 billion.","Protecting company data from AI agents is becoming a huge business.","16",S("Tech Funding News","https://techfundingnews.com/cyera-1b-series-h-20b-valuation-ai-agent-security/")),
 ("money","Replit buys coding startup Cline for about $110 million","The Information reports an all-stock deal; Cline's software stays free and open.","AI coding tool makers are starting to merge.","16",S("The Information","https://www.theinformation.com/articles/replit-buys-small-coding-rival-paying-6-5-million-per-employee")),
 ("robotics","Anthropic works with Arm on a standard for AI in sensors and robots","Anthropic says the hardware standard, built over a year with Arm and HHMI Janelia, will be made freely available.","It could make it easier to put AI agents into physical devices.","16",S("Anthropic","https://www.anthropic.com/news/physical-ai")),
 ("policy","Allstate says AI-driven cyberattacks caused its outage","A filing says suspicious activity began 18 November and names other insurers as fellow victims.","AI-powered hacking is now hitting large financial firms.","15",S("TechCrunch","https://techcrunch.com/2026/12/15/allstate-finally-admits-massive-tech-outage-was-caused-by-ai-driven-cyberattacks/")),
 ("research","AI scan flags about 500 science papers for suspicious data","Blacklight Science used Claude to scan over a million papers; one flagged paper was co-written by Nobel winner David Baker.","AI is becoming a tool for catching fraud and errors in research.","15",S("Philadelphia Inquirer","https://www.inquirer.com/news/nation-world/research-papers-errors-fraud-ai-20261215.html")),
]
first = [r[1] for r in NEW[:8]] + ["Meta launches its Muse AI agent in India", NEW[8][1]]
allr = {r[1]: r for r in R + NEW}
R = [allr[h] for h in first] + [r for r in R + NEW if r[1] not in first]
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
