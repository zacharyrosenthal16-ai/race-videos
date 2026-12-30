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

## Stayed to watch (YouTube Studio, from Zach, 28 days to Dec 27, 2026)
Channel average 45.8% stayed, 54.2% swiped away. Best: "Guess the number before it hits" 57.0%, "In this town, everybody drives except me" 56.8%, "What ur car says about you" 51.2%, "Lost by 0.02 seconds" 49.4%. More than half of viewers leave at the opening, so the first 2 seconds matter most. Our goal is 60%+ (a rule of thumb from a creator video, not an official YouTube number). High stay alone was not enough: the 57% video still ended at 1,420 views.
What we do about it:
- Every battle now opens on the eventual winner nearly dying (slow motion, live string count), then "PICK ONE. NOW." No slow intro. End card is 1.3s, not longer.
- Length test: of the two daily battles make ONE long (default, ~60s) and ONE short (`--short`, ~35s). Swap which slot gets which each day. Record "length" in log.json and compare.
- If the vidIQ browser extension is connected, vidiq_channel_analytics_extended report shorts_stayed_to_watch (5 credits) gives this per video. If it is not connected, skip it, never ask or wait.
