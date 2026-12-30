# 3-way string battles (YouTube "Zach Rosenthal" 3 a day, TikTok @why_not_977 posted by Zach)
Format: three balls in a ring, each tied to the ring by strings. Bouncing adds strings, rivals cut them, 0 strings = out, last one wins. 55 to 70 seconds.
Why: @guess.313 on TikTok (faceless, ~8.9K followers) had 14 checked videos, lowest 5.8K views, four over 300K. All four hits were THREE-way and 60s+. Two-way ~40s ones stayed under 24K.
Make one: `python3 brands/auto.py '<json>'` (see the docstring). It picks a random close battle, renders (~2 min), and prints RESULT_JSON with the file and a check sheet.
Rules:
- Names and colours only. Never logos, mascots, characters or real people. No cursing.
- Three clearly different colours on a dark background (no red next to maroon/orange, no black/navy). `ball` = 1 or 2 short lines of text per ball.
- Zach found 60-string battles hard to follow, so keep the 12-string settings in auto.py.
- Never repeat a matchup within 30 days. Titles must not say who wins.
Baseline: every December 2026 Short on the channel ended around 1,000 to 1,400 views whatever the format. The channel's hits (30K to 118K) were 8-second NFL and robot joke clips from July 2025.
Log: brands/log.json (one entry per video: date, slug, matchup, title, postId, publishAt, youtube views at 24h/72h).
