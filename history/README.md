# Daily history video (TikTok @historytheyhid + YouTube Short)

## Format that works (from data)
- 62 to 75 seconds (TikTok Creator Rewards only pays on videos over 1 minute).
- First frame: the most shocking visual already on screen + big claim text. Never open with a date.
- Claim-first first line ("This man drank radioactive water every day... until his jaw fell off.").
- 12 to 15 short lines, one scene per line, fast cuts, camera zoom/pan on every scene.
- Text on screen: short headline per scene (top), auto captions (bottom, from render.py).
- End line: a question viewers want to answer OR a tease of tomorrow's story, then "Follow for more history they didn't teach you."
- Topics: dark/weird medical, scams, strange wars, disasters, inventions. NO sexual or childbirth angles, NO alcohol/drugs as the main subject, and no death toll in the opening line or first frame (these got held or limited: rabbit hoax sat at 0 for hours, London Beer Flood got 0 views twice on 2026-12-23). Lead with the weird/funny/shocking twist instead of deaths. No cursing. Fact-check every claim with web search; say "reportedly" when disputed.
- Put names/keywords in on-screen text and caption for TikTok search.

## Pipeline
1. `pip install --break-system-packages numpy pillow cairocffi opencv-python-headless soundfile`
2. If topics.json has a "next" entry whose use_on date is today or earlier, use it (then delete "next"). Otherwise pick a topic not in topics.json "done" (prefer "ideas", or research a fresher one). Web-search the facts.
3. Write 12-15 lines (about 900-1100 characters) so the video runs 62-75 seconds.
4. Voice (FREE, default): save {"text": lines} to WORK/lines.json and run `python3 tts_free.py WORK WORK/lines.json` (setup commands are at the top of tts_free.py; about 30s per line). Zach chose this free voice on 2026-12-22, so do NOT spend vidIQ credits on voiceovers.
5. (Only if tts_free.py fails completely) fall back to vidIQ: `vidiq_daily_credits_claim`, `vidiq_voiceover_generate` voiceId `JBFqnCBsd6RMkjVDRZzb`, scriptLines, maxCredits 28, then save {"text", "urls"} and run `python3 fetch_vo.py WORK WORK/lines.json`.
6. `cp example_render.py WORK/render.py`. Replace everything between `GAP_AFTER = [` (keep one 0.15 gap per line, 0.0 last) and the `SCENES = [...]` line with new scenes (one function per line), and the fx lines in audio() with sounds for the new story. Reuse lib drawings (draw.py: sky/hills/ground/cloud/sun; draw2.person; draw3.mp medieval people; draw10: kansas, clinic, doctor, goat, radio_tower, airplane, ballot, money, desert; draw11: mansion, glow, bottle, tycoon, horse, skull_xray, coffin, graveyard, scientist, newspaper; draw12: cottage, palace, bed, rabbit, doc_wig, king, letter, table, london). Add new drawings to a new lib/drawNN.py. Camera movement is automatic (cam() cycles punch/pan/push/pull per scene); set CAM_STYLE[i] = "shake" for impact scenes and "punch" for the hook.
7. Check frames: `python3 render.py sheet 0.05,5,15,30,45,60` and look at sheet.jpg. Fix overlaps (top text y 200-470, captions near y 1730).
8. `python3 build.py WORK "Title"` -> history/videos/<slug>.mp4. git add/commit/push.
9. Do NOT post through Windsor (automatic TikTok posts got 0 views on 2026-12-23). Send Zach the file with SendUserFile to upload himself in the TikTok app.
10. Send Zach: the file, the TikTok caption, and the YouTube Short title (he uploads to YouTube himself). Add the topic to topics.json "done" with a note, commit, push.
