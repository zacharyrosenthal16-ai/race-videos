# 8-second NFL fan jokes (Zach Rosenthal YouTube channel)
Why: the channel's biggest videos ever were 8 to 16 second clips from July 2025: robot dating joke 118K, Cowboys fans 53K, Packers fans 32K, Lions 31K. December 2026 Shorts all ended around 1,000 to 1,400.
Rules
- Joke about the TEAM'S SEASON or fan habits. Never sexuality, race, gender, religion or looks (some 2025 clips used gay-fan jokes: do not repeat those). No real players, coaches or owners. No logos, no cursing.
- CHECK THE STANDINGS FIRST (fetch_sports_data nfl). A "Lions always lose" joke was nearly made while they were 12-3. The joke must be true this week.
- Say which fan it is in huge text from the first second ("COWBOYS FANS"). Zach could not tell from the jersey alone.
- One person, one action, one clear facial change halfway. Plain team-colour jersey "with no logos or text".
- No writing, dates or numbers in the scene: AI gets them wrong (a calendar said 2026 instead of 2027).
- Cost: vidiq_generate_video minimax-h3 8s 480p draft 24 credits, then vidiq_media_upscale 1080p 16 credits. Look at frames BEFORE paying for the upscale. Then clips/caption.py.
- On YouTube set containsSyntheticMedia true (realistic AI person).
Log in brands/log.json with "type":"clip".

- Run the 1am test in brands/README.md. The turn in the joke should come by about 2.5 seconds: trim the start and end of the 8s clip if needed (the Cowboys clip was cut from 8s to 5.7s).
