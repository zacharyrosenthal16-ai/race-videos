# Wheel stories ("What hunts you / what saves you")
Why: @spinofdread (faceless, started Dec 8, 2026) had 7 of its 8 videos over 70K views, best 1.6M. Other accounts in the format typically get 13K to 450K, one only ~2K. A myth-only one (Grim Reaper vs Anubis) got 1.2M on 14.9K followers. It is getting crowded, so ours must be funnier and look better.
Files: toon.py = original characters (you, medusa, reaper, scythe), temple, beams, text. ep_medusa_reaper.py = complete example episode: copy it for a new one.
Recipe
1. Pick a hunter and a saviour from myth, legend, folklore, or ordinary things (your grandma, a goose). NEVER characters from films, shows, games or comics, and no real people. Check any myth detail.
2. Script 950 to 1,150 characters, 17 to 20 short turns, so it runs 60 to 75 seconds. Beats: wheel picks hunter (name by 2.5s), wheel picks saviour (by 6s), one-line intro of each, wake up somewhere strange, odds drop to 3%, saviour arrives with a dry one-word line, the hunter's power fails for a LOGICAL reason that comes from who the saviour is, saviour wins with something set up earlier, odds 99%, why he saved you (twist), "Follow, before ...". Deadpan jokes. No cursing, no gore.
3. Voices: vidiq_voiceover_generate with `dialogue` (~11 credits). Narrator N2lVS1w4EtoT3dr4eOWO, deep deadpan saviour nPczCjzI2devNBz1zQrb, villain woman pFZP5JQG7iQjIQuC4Bku. Then vidiq_edit_media transcribe_media (1 credit) for word times. Save vo.mp3 in work/<slug>/.
4. Paste word times into LN (Capital letter = new caption). Draw any new character in toon.py in the same style: thick dark outlines, flat colours, glowing accents. Change the picture at least every 2 to 3 seconds.
5. Look at stills for every scene (`python3 ep_x.py still 0.3 2.9 ...` -> /tmp/w.png), then render, then the 1am test in brands/README.md. Captions must never overlap labels.
You cannot hear it: say so.
Log in brands/log.json with "type":"wheel".
