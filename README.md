# AI News Desk

An hourly AI news brief for investors, built from free news feeds.

## What it does
1. `pipeline/run.py` reads the feeds in `pipeline/feeds.json` (AI labs, NVIDIA, tech press, analysts, Hacker News, arXiv).
2. It drops items older than 72 hours, keeps only AI stories from general feeds, and merges the same story from several outlets.
3. It sorts stories into nine sections and ranks them by how many and how strong the sources are, fading with age.
4. If a Claude API key is set, Claude (model `claude-opus-5-5`, low effort) rewrites each headline, writes a one-sentence summary and a "why it matters" line, and adjusts the ranking. Without a key, the feed's own text is used.
5. It writes `site/news.json`, `site/index.html` (reads the JSON) and `build/standalone.html` (data built in).

## Run it
    pip install anthropic          # only needed for Claude summaries
    python3 pipeline/run.py        # live feeds
    python3 pipeline/run.py --no-ai
    python3 pipeline/run.py --from-dir fixtures --feeds fixtures/feeds.json --now 2026-12-11T18:00:00+00:00 --window-hours 240   # test run on saved feeds

## Put it online (GitHub Pages)
1. Create a GitHub repository and push this folder.
2. Settings > Pages > Source: GitHub Actions.
3. Settings > Secrets and variables > Actions: add `ANTHROPIC_API_KEY` (optional).
4. Actions > Update AI News Desk > Run workflow. To run hourly, uncomment the `schedule` lines in `.github/workflows/update.yml`.

## Cost
GitHub Actions and Pages are free for public repositories. Claude summaries are one request per run (about 60 stories).

## Add a feed
Add `{"name": ..., "url": ..., "kind": "lab|company|press|analyst|community|paper", "weight": 1-3}` to `pipeline/feeds.json`. Add `"filter": true` for feeds that also carry non-AI news.
