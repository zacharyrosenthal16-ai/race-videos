# Daily history video (TikTok @historytheyhid + YouTube Short)

## Format that works (from data)
GOAL: followers on @historytheyhid. TEST WEEK started 2026-12-26 (Zach paused everything else; 1 history video a day).
Data 2026-12-25 (9 videos, ~2,900 views, 0 followers, 0 profile visits, 2 shares): about HALF of viewers leave by second 3, 65-90% by second 10, only 2-7% finish. TikTok shows each video to a small test group and stops pushing when early retention is this low, so every video stalled at 100-800 views. Research: completion rate and the first 3 seconds are the top ranking signals. So the new rules:
- 25 to 35 seconds (6 to 8 short lines, about 450-650 characters). Shorter = higher completion. Creator Rewards (over 1 minute) does not matter until 10K followers.
- SERIES: every video belongs to a named series shown on screen in the first frame and in the caption, with an episode number, e.g. "WORST DOCTORS IN HISTORY #3", "HISTORY'S BIGGEST SCAMS #2", "WARS THAT MAKE NO SENSE #1". Keep 2-3 series rotating so viewers have a reason to follow. Track episode numbers in topics.json "series".
- First frame = the payoff image, already moving (the goat in the clinic, the jaw glowing), plus the big claim text. No title card, no date, no slow build.
- Line 1 is the whole hook in under 2 seconds spoken (about 35-40 characters). Something on screen must change every 1-1.5 seconds.
- No question-and-follow outro (wastes the last seconds). Final line is the twist itself; then a 1-second end card: "PART OF <SERIES> - FOLLOW FOR #<n+1>".
- Topics: weird medical, scams and hoaxes did best; also strange wars, spies, inventions. NO sexual or childbirth angles, NO alcohol/drugs as the main subject, no death toll in the opening. No cursing. Fact-check every claim with web search; say "reportedly" when disputed.
- Judge a video the next morning, not in the first hour (this account is slow to start).
- Put names/keywords in on-screen text and caption for TikTok search.

## Pipeline
1. `pip install --break-system-packages numpy pillow cairocffi opencv-python-headless soundfile`
2. If topics.json has a "next" entry whose use_on date is today or earlier, use it (then delete "next"). Otherwise pick a topic not in topics.json "done" (prefer "ideas", or research a fresher one). Web-search the facts.
3. Write 6-8 lines (about 450-650 characters) so the video runs 25-35 seconds. Pick the series and episode number first.
4. Voice (FREE, default): save {"text": lines} to WORK/lines.json and run `python3 tts_free.py WORK WORK/lines.json` (setup commands are at the top of tts_free.py; about 30s per line). Zach chose this free voice on 2026-12-22, so do NOT spend vidIQ credits on voiceovers, EXCEPT the midday task, which runs a voice test from 2026-12-24 (the two free-voice videos got 0 views) and uses the vidIQ narrator when credits allow, as its own prompt says.
5. (Only if tts_free.py fails completely) fall back to vidIQ: `vidiq_daily_credits_claim`, `vidiq_voiceover_generate` voiceId `JBFqnCBsd6RMkjVDRZzb`, scriptLines, maxCredits 28, then save {"text", "urls"} and run `python3 fetch_vo.py WORK WORK/lines.json`.
6. `cp example_render.py WORK/render.py`. Replace everything between `GAP_AFTER = [` (keep one 0.15 gap per line, 0.0 last) and the `SCENES = [...]` line with new scenes (one function per line), and the fx lines in audio() with sounds for the new story. Reuse lib drawings (draw.py: sky/hills/ground/cloud/sun; draw2.person; draw3.mp medieval people; draw10: kansas, clinic, doctor, goat, radio_tower, airplane, ballot, money, desert; draw11: mansion, glow, bottle, tycoon, horse, skull_xray, coffin, graveyard, scientist, newspaper; draw12: cottage, palace, bed, rabbit, doc_wig, king, letter, table, london). Add new drawings to a new lib/drawNN.py. Camera movement is automatic (cam() cycles punch/pan/push/pull per scene); set CAM_STYLE[i] = "shake" for impact scenes and "punch" for the hook.
7. Check frames: `python3 render.py sheet 0.05,5,15,30,45,60` and look at sheet.jpg. Fix overlaps (top text y 200-470, captions near y 1730).
8. `python3 build.py WORK "Title"` -> history/videos/<slug>.mp4. git add/commit/push.
9. Do NOT post through Windsor (automatic TikTok posts got 0 views on 2026-12-23). Send Zach the file with SendUserFile to upload himself in the TikTok app.
10. Send Zach: the file, the TikTok caption, and the YouTube Short title (he uploads to YouTube himself). Add the topic to topics.json "done" with a note, commit, push.
