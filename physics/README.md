# Crush physics Shorts (TikTok @why_not_977 + YouTube Zach Rosenthal channel)
Format Zach chose (from an Instagram reel): one ball bounces in a ring while a crusher slams shut in the middle. It barely dodges the first 3 slams, then gets hit and splits; every later slam splits whatever it catches, faster and faster, until the count passes 999, everything explodes, and it rebuilds to the start so it loops. No narration.
Run: `python3 physics/make.py [press|spikes|jaws|blades|auto] [seed|auto] [hunter|spin|cross|wreck|classic]` (theme and crusher mode rotate by date when omitted; seed is searched automatically).
Crusher modes (added 2026-12-27 after Zach said every video looked the same):
- hunter: the crusher swivels to aim at the ball (red aiming laser) before each slam, so the near misses look like it's tracking it.
- spin: the crusher keeps rotating around the ring, faster and faster, and slams at whatever angle it has reached.
- cross: two crushers, one vertical and one horizontal, take turns slamming from 4 sides (with jaws it's "2 sharks. 1 ball.").
- wreck: a wrecking ball on a chain hangs from the top of the ring and swings across it, shattering every ball it touches (physics/sim_wreck.c). Zach's pick for a truly different crusher. Spiked ball with the spikes/blades themes.
- classic: the original fixed vertical slam. Only made when asked for. About 30-60 s on 2 cores. Writes videos/physics_<theme>-<mode>_<n>.mp4 and prints `CAPTION_JSON {...}` with the TikTok caption and YouTube title/description.
Never post these on @historytheyhid (mixing topics hurts that account). Zach uploads them himself.
YouTube (from 2026-12-29, Zach's call): the daily 4:34pm routine uploads the day's crush Short to the Zach Rosenthal YouTube channel automatically via `python3 physics/youtube.py` (picks today's physics video, or makes one if none), then `python3 physics/youtube.py record <video_id> <file>`. The flag Shorts (daily.py) no longer go to YouTube. Zach still posts the crush Short on TikTok @why_not_977 himself.
