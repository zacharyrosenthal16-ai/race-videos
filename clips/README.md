# 8-second NFL fan jokes (Zach Rosenthal YouTube channel)
Why: the channel's biggest videos ever were 8 to 16 second clips from July 2025: robot dating joke 118K, Cowboys fans 53K, Packers fans 32K, Lions 31K. December 2026 Shorts all ended around 1,000 to 1,400.
FORMAT (Zach, Jan 1, 2027): every clip is "THE AVERAGE ___ FAN" on screen from the first frame, acting out ONE well-known stereotype about how that fan base behaves (Eagles fans scream at the TV, Cowboys fans say it's their year, Packers fans wear cheese, Bills fans jump on folding tables, Jets fans expect the worst). Title: "The average Eagles fan 😭 #shorts #nfl #eagles". Caption with caption.py "THE AVERAGE" "EAGLES FAN".
Rules
- The stereotype is about how the fans BEHAVE (game day habits, excuses, superstitions, food, traditions). Never sexuality, race, gender, religion or looks (some 2025 clips used gay-fan jokes: do not repeat those). No real players, coaches or owners. No logos, no cursing.
- CHECK THE STANDINGS FIRST (fetch_sports_data nfl). A "Lions always lose" joke was nearly made while they were 12-3. Any record or result mentioned must be true this week, and the stereotype must not clash with how the season is going.
- Say which fan it is in huge text from the first second ("THE AVERAGE COWBOYS FAN"). Zach could not tell from the jersey alone.
- One person, one action, one clear facial change halfway. Plain team-colour jersey "with no logos or text".
- No writing, dates or numbers in the scene: AI gets them wrong (a calendar said 2026 instead of 2027).
- Cost: vidiq_generate_video minimax-h3 8s 480p draft 24 credits, then vidiq_media_upscale 1080p 16 credits. Look at frames BEFORE paying for the upscale. Then clips/caption.py.
- On YouTube set containsSyntheticMedia true (realistic AI person).
Log in brands/log.json with "type":"clip".

- Run the 1am test in brands/README.md. The turn in the joke should come by about 2.5 seconds: trim the start and end of the 8s clip if needed (the Cowboys clip was cut from 8s to 5.7s).
- Hands or head cut off at the top, or no empty wall for the text? Put a team-colour bar on top first, then caption.py with y positions [78,200,1620]:
  `ffmpeg -ss 0.3 -i HD.mp4 -vf "scale=1080:1920,setsar=1,crop=1080:1620:0:0,pad=1080:1920:0:300:color=0x1238b0,drawbox=0:292:1080:10:color=0xd8202f:t=fill" -t 6.4 -crf 15 in.mp4`
