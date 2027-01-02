# 3-way string battles (YouTube "Zach Rosenthal" 3 a day, TikTok @why_not_977 posted by Zach)
Format: three balls in a ring, each tied to the ring by strings. Bouncing adds strings, rivals cut them, 0 strings = out, last one wins. v2 (Dec 30): 13 to 22 seconds.
Why: @guess.313 on TikTok (faceless, ~8.9K followers) had 14 checked videos, lowest 5.8K views, four over 300K. All four hits were THREE-way and 60s+. Two-way ~40s ones stayed under 24K.
Make one: `python3 brands/auto.py '<json>'` (see the docstring). It picks a random close battle, renders (~2 min), and prints RESULT_JSON with the file and a check sheet.
Rules:
- Names and colours only. Never logos, mascots, characters or real people. No cursing.
- Three clearly different colours on a dark background (no red next to maroon/orange, no black/navy). `ball` = 1 or 2 short lines of text per ball.
- Zach found 60-string battles hard to follow, so keep the 12-string settings in auto.py. v2 adds sudden death (strings stop coming back), a shrinking ring, camera zooms and rising music.
- Never repeat a matchup within 30 days. Titles must not say who wins.
Baseline: every December 2026 Short on the channel ended around 1,000 to 1,400 views whatever the format. The channel's hits (30K to 118K) were 8-second NFL and robot joke clips from July 2025.
Log: brands/log.json (one entry per video: date, slug, matchup, title, postId, publishAt, youtube views at 24h/72h).

## Stayed to watch (YouTube Studio, from Zach, 28 days to Dec 27, 2026)
Channel average 45.8% stayed, 54.2% swiped away. Best: "Guess the number before it hits" 57.0%, "In this town, everybody drives except me" 56.8%, "What ur car says about you" 51.2%, "Lost by 0.02 seconds" 49.4%. More than half of viewers leave at the opening, so the first 2 seconds matter most. Our goal is 60%+ (a rule of thumb from a creator video, not an official YouTube number). High stay alone was not enough: the 57% video still ended at 1,420 views.
What we do about it:
- Opening (Jan 3, 2027 on): all three balls visible and ALREADY MOVING at near full speed under "PICK ONE", then "CUT ALL THEIR STRINGS TO KNOCK THEM OUT". The slow 3-2-1 countdown is gone. Never open on a flash from later in the fight (Zach: "way too abrupt, not sure what's going on"). Log "opening": "pick one, moving". End card is 1.3s, not longer.
- Length test: of the two daily battles make ONE default (~18-22s) and ONE `--short` (~13-16s). Swap slots each day. Record length and version in log.json. The old 60s v1 was soda_1 only.
- If the vidIQ browser extension is connected, vidiq_channel_analytics_extended report shorts_stayed_to_watch (5 credits) gives this per video. If it is not connected, skip it, never ask or wait.

## The 1am test (Zach's rule, Dec 30, 2026: do this on EVERY video before it is posted)
Watch it as a 15-year-old scrolling at 1am who swipes at anything even slightly boring.
1. Make a 1-frame-per-second sheet: `ffmpeg -i V.mp4 -vf "fps=1,scale=280:-1,tile=8x3" -frames:v 1 sheet.png`, and look at it. (2 fps for clips under 10s.)
2. Write down every second you'd swipe and why: slow hook, dead air, same picture more than ~2 seconds, confusing text, no stakes, something cut off screen.
3. Fix the biggest ones (new seed, trim, tighter cut, clearer text), then look again. Repeat up to 3 rounds. If it still has a dead spot over 2 seconds, do not post it.
4. Put one line in log.json ("swipe_check") saying what was fixed.
You cannot hear the audio, so say so rather than claiming it sounds good.
First outside review of the old 60s version: swiped at 3s; too long, final two slower than the start, "1 LEFT" meant nothing because strings grew back, weak music.

## Read this data BEFORE choosing the day's videos (added Jan 2, 2027; Zach asked whether we really check)
Views alone hide everything: almost all Shorts here stop at 900 to 1,400. Each run, as part of the analytics step, also call vidiq_channel_analytics (5 credits, no extension needed): dimensions ["video"], metrics views, engagedViews, averageViewPercentage, averageViewDuration, likes, shares, subscribersGained, sort -views, last 14 days. YouTube's numbers lag about 2 to 3 days, so new videos are missing or partial: never judge a partial one.
Work out per video: engaged rate = engagedViews / views, likes per 1,000 views, shares. Save them in log.json ("yt_stats") once the video is 3+ days old.
Then choose: within each format, copy what the best-scoring video did (topic, opening, length) and avoid what the worst did. Write one line in log.json ("why") saying which number led to the choice, and tell Zach that reason in the daily message. If no number supports the choice, say it is a guess.
Keep one of each format a day until the Jan 6 verdict so the test stays fair.
Seen on Jan 2 (public counts): wheel stories get 11 to 15 likes per 1,000 views, battles 2 to 3, fan clips 3 to 6. December engaged rates: "In this town" cartoon 58%, Ravens knockout 54%, shark 53%, guess the number 53%. Nothing since Dec 30 has passed 2,000 views.

## TikTok retention, read off Zach's screenshots (Jan 2, 2027, @why_not_977, both posted Dec 28)
| video | still watching at 2s | at 6s | For You | views | likes | new followers |
| 2 sharks, 1 ball (21s) | ~71% | ~50% | 99.7% | 537 | 4 | 0 |
| war draft skit (32s) | ~37% | ~17% | 94.4% | ~101 | 2 | 0 |
Two videos only, so a lead and not proof: the shark one is action from the first frame, understood with no sound or reading; the skit opens on a static stage and talking. Aim for 70% at 2s.
But the shark video got almost no likes and no followers, so holding people is not enough: they also need a reason to care (a side to pick, a character, a joke).
Silent test, every video: watch the first 2 seconds muted. Is something moving, and is it obvious what is happening? If not, fix it before posting.
