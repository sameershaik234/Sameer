# Channel brief

The research, script and visuals agents follow this file. The owner may edit anything above "Learnings"; the manager agent edits only "Learnings".

- Channel: Alfahsatar (@alfhastar7)
- Niche (since 3 Dec 2026): funny cartoon mini stories starring GERALD THE TURKEY. Chosen from the channel audit: Gerald's Shorts were the channel's best performers (394-881 views), ahead of everything else. One lane only; gaming, science and 3D animal plans are paused.
- Output: 3 free Shorts a day, 30-40 seconds, narrated, with music.
- Language: en
- Region for trends: IN
- Audience: everyone on mobile who likes funny, feel-good cartoon Shorts. Setting stays "not made for kids".
- Mascot: GERALD THE TURKEY. Reference drawing: branding/gerald.svg — brown round body, big fan of orange and yellow tail feathers, red wattle, yellow beak and legs, big worried eyes, and his signature tiny GREEN BOW TIE. Gerald is lovable, a bit nervous and over-ambitious; his plans go hilariously wrong, then end with a sweet or funny twist. Gerald is never hurt, eaten or in real danger.
- Story source: the research agent picks something people care about RIGHT NOW (the season, a holiday, a trend, a viral moment, a big event, an everyday struggle) and Gerald lives it. Examples that worked: "Gerald the Turkey Survived Thanksgiving... Then Black Friday Happened", "Gerald Tried to Wrap 347 Christmas Presents", "Gerald's New Year's Resolution Lasted 4 Seconds". Stories are fiction; any real-world fact mentioned must be true.
- Formats (rotate; never the same as either of the last 2 videos in state/videos.csv, so the channel is not "template-based" for monetization review):
  1. gerald-tries: Gerald tries something ambitious and it escalates
  2. gerald-vs: Gerald against an everyday enemy (alarm clock, wifi, the cold, a diet)
  3. gerald-holiday: Gerald survives a holiday or season moment
  4. gerald-learns: Gerald discovers a REAL surprising animal or world fact the hard way
  5. gerald-friends: Gerald with one recurring friend (a calm penguin named Pip) — max 1 in 4 videos
- Tone: warm and funny, a storyteller narrator, short sentences, one clear joke per beat, a twist at the end.
- Title rules (from the best titles on this channel): start with "Gerald", a concrete number when it fits, under 50 characters, 1-2 emoji at the end (e.g. "Gerald Tried to Wrap 347 Christmas Presents 🎄🦃").
- Visual style: flat-science (used as a base; see agents/3-visuals.md for Gerald's bright cartoon look)
- Never: existing characters or brands, real people, violence, Gerald being hurt or cooked, gross content, medical/financial advice.
- Goal: monetization (1,000 subscribers + 10M Shorts views in 90 days).

## Learnings
- Series test: every upload gets "| Ep N", EPISODE badge, watermark, "Subscribe for episode N+1!" and a SUBSCRIBE card automatically — do not number titles yourself. Ep 1-12 out, next Ep 13 (blocked by upload failure). Ep 1-5 averaged 671.6 views/3.4 likes vs 644.6/3.8 for the five before the test: no lift. Keep as branding, not growth.
- Winning recipe: familiar everyday hook + concrete number + one real, checkable fact + same-day IN news peg. Source is state/live_stats.json (stats.json has no per-video data while the token is broken). Last 7 days' top: "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun" 925/11, "Kulkuls" 892/2; all-time "1-Metre Dino Track" 1,255/12. Losers: "WiFi 5G Soup" 56/0, "63 Things" 67/0, "Carol Panic" 206/0. Quote the stats file, not memory.
- Retention: "vs the Sun" kept 45.8% (curve 1.14 at 5%, 0.66 at 25%, 0.34 at 50%) and "Aurora" was watched 77.8% (0.94 at 25%, 0.64 at 50%) vs "Tardigrade Nap" 14.4% (1.22 cold open then 0.62 at 25%) and "Hatless Cricket" 15.9%. Every Short spikes at 5%, then drops by 25% and again at 50%: give the surprising number in the first 3 seconds, cut the middle beat, land the twist before 75%.
- Hook rule (most common QA note, ~10 recent Shorts): name the animal/thing, the absurdity and the number in the first 3 seconds. "389 km/h" in sentence 4, "One walnut.", "Christmas carol concert:", "sweet sat two body lengths", "Your phone" and "one monster trailer" all Failed. No flat scene label, explanatory second sentence, or statistic before the joke. "Gerald" first, title under 50 chars including emoji (Ep 13 hit 55; 50/51 also flagged), 1-2 story emoji (🦃, not 🦊).
- Script rule (recurring QA note): 24-30s (60-75 words), one joke per beat, short storyteller sentences. Cut essay transitions ("Because of this", "However, WWF says", "he learned") and spec-sheet lines. Speak the twist AND its cause; never leave the twist only in visuals, repeat the opening ("blamed his eyes again", "snooze again") or end circularly.
- One outcome: title, script, thumbnail and description must agree on ONE result and the SAME number. Rec flags: "1,200 Beats" read as wing beats vs heart, Ep 11 "9-Hour" vs "all morning", Ep 9 and "63 Things" success vs failure, wifi vs soup, icing only in description.
- Animator rule (recurring QA note): storyboard and narrate the cause before every payoff (bulb into dead socket, wrong-way fold, school joining); keep Gerald fully in frame and every label/card drawn and readable. Keep the flat bright-cartoon style: '3d' look was flagged twice as conflicting with flat-science. Run scripts/layout_check.cjs (text hidden by Gerald, Gerald hidden by props) and scripts/qa_review.py; the reviewer must return a score.
- Topic choice: fact + daily-life tie + number + fresh news wins; date/festival-only with no factual surprise underperforms ("7 December Weddings" 166, "Hatless Cricket Auction" 126). English only — Hindi mosquito got 6 views.
- Format rotation: never repeat either of the last two uploads (now gerald-tries then gerald-learns); next must be gerald-holiday or gerald-friends (friends max 1 in 4).
- 3D test: no new data since 10 Dec. 5 published 3d Shorts, 4 with stats (avg 376 views/2.8 likes, view-% 46.3 on 2) vs same-day 2d (avg 531/1.6, view-% 48.6 on 2). Only "vs the Sun" (925/11) drives the like lead; no reach or retention gain. Keep recommendation `gerald3d: "off"` — stop 3D, return to flat cartoon.
