# Daily history video (TikTok @historytheyhid + YouTube Short)

## Format that works (from data)
GOAL: followers on @historytheyhid (10K for Creator Rewards) + YouTube monetization.
Weekly review 2026-12-27 (9 posted videos, 12/21-12/25, ~2,970 views, 8 followers total, 0 followers credited to any single video):
- The first 3 seconds decide everything. Share still watching at 3s vs views: Mary Toft 59% -> 617, Radithor 56% -> 833, Onoda 44% -> 475, Eiffel 42% -> 136, CIA cat 38% -> 105. Every video loses 13-35% in second 1. Aim for 60%+ at 3s.
- Topic: BODY SHOCK wins (something happening to a human body: radioactive jaw, "rabbit births" hoax, iron bar through a head, glowing, eating, surviving). Spy/scam/war stories without a body image did worst (CIA cat 105, Eiffel 136). A rival's animated Radithor video got 729K views the same week, and a Kentucky Meat Shower one got 767K: the topics are proven, so the hook and look are what we fix.
- Hook formula that broke out for others: two short sentences, cause then body consequence, under 3s: "A doctor gave him radioactive water. It ate his jaw." / "In 1876, chunks of FLESH fell on a Kentucky farm." First frame shows that consequence already happening.
- Length: Zach's fixed rule is OVER 1 MINUTE (61-67s; the rival breakouts were 61-67s too). The 12/26 test of 25-35s videos is over; keep its good parts: series label + episode number, payoff image in frame 1, no question outro. Question outros got 0-1 comments on 9 videos, so end on the twist + end card "FOLLOW FOR #<n+1>".
- Pace: fast, a visual change every 1-1.5s, dynamic captions, music + sound effects under the voice (outliers all had them).
- SERIES: every video belongs to a named series in frame 1 and the caption: "WORST DOCTORS IN HISTORY #n", "HISTORY'S BIGGEST SCAMS #n", "WARS THAT MAKE NO SENSE #n". Track numbers in topics.json "series". Lead with WORST DOCTORS (body shock).
- Posting time (weak signal, 9 videos): 7-9pm ET (00-02 UTC) and ~8am ET did best (617, 475, 220, 833 views); 1-5pm ET posts got 81-249. Tell Zach to upload in the evening.
- Fixed rules: no cursing, no filming (animation only), over 1 minute, NO sexual or childbirth angles, NO alcohol/drugs as the main subject, no gore detail, free voice (tts_free.py). Fact-check every claim with web search; say "reportedly" when disputed.
- Judge a video the next morning, not in the first hour. Put names/keywords in on-screen text and caption for TikTok search.

## Pipeline
1. `pip install --break-system-packages numpy pillow cairocffi opencv-python-headless soundfile`
2. If topics.json has a "next" entry whose use_on date is today or earlier, use it (then delete "next"). Otherwise pick a topic not in topics.json "done" (prefer "ideas", or research a fresher one). Web-search the facts.
3. Pick the series and episode number first. Write about 14-15 lines (~1,350-1,450 characters with the free voice, ~23 chars/sec) so the video runs 61-67 seconds. Line 1 = the two-sentence body-shock hook.
4. Voice (FREE, default): save {"text": lines} to WORK/lines.json and run `python3 tts_free.py WORK WORK/lines.json` (setup commands are at the top of tts_free.py; about 30s per line). Zach chose this free voice on 2026-12-22, so do NOT spend vidIQ credits on voiceovers, EXCEPT the midday task, which runs a voice test from 2026-12-24 (the two free-voice videos got 0 views) and uses the vidIQ narrator when credits allow, as its own prompt says.
5. (Only if tts_free.py fails completely) fall back to vidIQ: `vidiq_daily_credits_claim`, `vidiq_voiceover_generate` voiceId `JBFqnCBsd6RMkjVDRZzb`, scriptLines, maxCredits 28, then save {"text", "urls"} and run `python3 fetch_vo.py WORK WORK/lines.json`.
6. `cp example_render.py WORK/render.py`. Replace everything between `GAP_AFTER = [` (keep one 0.15 gap per line, 0.0 last) and the `SCENES = [...]` line with new scenes (one function per line), and the fx lines in audio() with sounds for the new story. Reuse lib drawings (draw.py: sky/hills/ground/cloud/sun; draw2.person; draw3.mp medieval people; draw10: kansas, clinic, doctor, goat, radio_tower, airplane, ballot, money, desert; draw11: mansion, glow, bottle, tycoon, horse, skull_xray, coffin, graveyard, scientist, newspaper; draw12: cottage, palace, bed, rabbit, doc_wig, king, letter, table, london). Add new drawings to a new lib/drawNN.py. Camera movement is automatic (cam() cycles punch/pan/push/pull per scene); set CAM_STYLE[i] = "shake" for impact scenes and "punch" for the hook.
7. Check frames: `python3 render.py sheet 0.05,5,15,30,45,60` and look at sheet.jpg. Fix overlaps (top text y 200-470, captions near y 1730).
8. `python3 build.py WORK "Title"` -> history/videos/<slug>.mp4. git add/commit/push.
9. Do NOT post through Windsor (automatic TikTok posts got 0 views on 2026-12-23). Send Zach the file with SendUserFile to upload himself in the TikTok app.
10. Send Zach: the file, the TikTok caption, and the YouTube Short title (he uploads to YouTube himself). Add the topic to topics.json "done" with a note, commit, push.
