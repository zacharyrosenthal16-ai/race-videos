# Wheel stories ("What hunts you / what saves you")
Why: @spinofdread (faceless, started Dec 8, 2026) had 7 of its 8 videos over 70K views, best 1.6M. Other accounts in the format typically get 13K to 450K, one only ~2K. A myth-only one (Grim Reaper vs Anubis) got 1.2M on 14.9K followers. It is getting crowded, so ours must be funnier and look better.
Files: toon.py = original characters (you, medusa, reaper, scythe), temple, beams, text. ep_medusa_reaper.py = complete example episode: copy it for a new one.
Recipe
1. FAMOUS NAMES ONLY (Zach, Jan 1, 2027: he wants characters everybody knows). Use the biggest names from myth, legend and old books: Zeus, Hades, Poseidon, Hercules, Anubis, Dracula, Frankenstein's monster, the Headless Horseman, the Mummy, Bigfoot, the Big Bad Wolf, Robin Hood, King Arthur, Sherlock Holmes, Santa, Krampus. Draw our own designs, never the look from a film, comic, show or game. At least one of the two must be instantly known by a 15-year-old. He asked for Thanos, Doctor Strange and Superman: not possible, do not draw them or lookalikes.
   SAVIOUR = SOMEONE THE VIEWER CAN SEND IT TO (Zach, Jan 1, 2027: not grandma, a brother or sister "so they have someone to share it with"). Say just "your brother" or "your sister", never little/big/older (Zach, Jan 1: wider audience). Rotate brother, sister, best friend, cousin, dad, mom. The joke comes from how that person really acts. The LAST line names only that person: "Send this to your brother. You owe him." (never "brother or sister"), with a big SEND THIS TO YOUR ___ card.
   HUNTER = a big name from the list above, or something current that nobody owns: an evil AI robot, an alien, a zombie, a giant shark, a final boss.
   Best example to copy: ep_vampire_brother.py (brother() in toon.py; his lines are pitched up 1.2x).
   Pick a hunter and a saviour from myth, legend, folklore, or ordinary things (your grandma, a goose). NEVER characters from films, shows, games or comics, and no real people. Check any myth detail.
2. Script 950 to 1,150 characters, 17 to 20 short turns, so it runs 60 to 75 seconds. Beats: wheel picks hunter (name by 2.5s), wheel picks saviour (by 6s), one-line intro of each, wake up somewhere strange, odds drop to 3%, saviour arrives with a dry one-word line, the hunter's power fails for a LOGICAL reason that comes from who the saviour is, saviour wins with something set up earlier, odds 99%, why he saved you (twist), "Follow, before ...". Deadpan jokes. No cursing, no gore.
3. Voices: vidiq_voiceover_generate with `dialogue` (~11 credits). Narrator N2lVS1w4EtoT3dr4eOWO, deep deadpan saviour nPczCjzI2devNBz1zQrb, villain woman pFZP5JQG7iQjIQuC4Bku. Then vidiq_edit_media transcribe_media (1 credit) for word times. Save vo.mp3 in work/<slug>/.
4. Paste word times into LN (Capital letter = new caption). Draw any new character in toon.py in the same style: thick dark outlines, flat colours, glowing accents. Change the picture at least every 2 to 3 seconds.
5. Look at stills for every scene (`python3 ep_x.py still 0.3 2.9 ...` -> /tmp/w.png), then render, then the 1am test in brands/README.md. Captions must never overlap labels.
You cannot hear it: say so.
Log in brands/log.json with "type":"wheel".

DONE SO FAR (do not repeat the pair): Medusa/Grim Reaper, vampire/brother, evil robot/sister (Jan 2).
Newest example to copy: ep_robot_sister.py. New in toon.py: robot(), sister(), toaster(), charger(), battery(), outlet(), house(), roomdoor(), closet(), bigphone().
Research Jan 2: @survive.it1 (TikTok, 44K followers) 10 latest: 1.5M, 624K, 133K, and the other seven 8K to 82K. So the format hits sometimes, not every time.
When a video file is replaced under the same name, upload it with the commit hash in the raw.githubusercontent.com link, because the main link can serve the old copy for a few minutes.

## Opening rule from Jan 3, 2027 (replaces the slow double wheel)
Why: TikTok's own graph for the Dec 28 draft meme (@why_not_977, 94% For You traffic, ~100 views) showed only about 37% still watching at 2 seconds, about 17% at 6 seconds. TikTok did show it to strangers; they left at the opening. Our wheel stories spend 2.5s on a spinning wheel before anything is at stake.
- Frame 1: the hunter is already on screen, big and moving, with one plain line such as "MEDUSA IS HUNTING YOU". No spinning wheel for the hunter. It must be clear at once who it is and that YOU are in danger. Not a flash from later in the story (Zach rejected that).
- Then ONE wheel, "WHO SAVES YOU?", lands by about 3.5 seconds.
- Story under way by 6 seconds: drop the long VS screen or cut it to about 2 seconds.
- Narrator starts on the first frame with the danger, for example "Medusa is hunting you. One spin decides who saves you."
Log it as "opening": "hunter first" so it can be compared with the double-wheel episodes (Medusa, Vampire, Robot).
