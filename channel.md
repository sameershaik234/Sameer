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
- Series test: every upload gets "| Ep N", EPISODE badge, watermark, "Subscribe for episode N+1!" and a SUBSCRIBE card automatically — do not number titles yourself. Ep 1-12 out, next Ep 13 (blocked by upload failure). Ep 1-5: 671.6 views/3.4 likes vs 644.6/3.8 for the five before the test — no lift. Keep as branding, not growth.
- Winning recipe (research): familiar everyday hook + concrete number + one real, checkable fact + same-day IN news peg. Source state/live_stats.json, not stats.json (token broken: no totals, no per-video data). Last 7 days' top: "5 Guesses" 1,122/6, "42 km Space" 996/6, "vs the Sun" 925/11, "Kulkuls" 892/2; all-time "1-Metre Dino Track" 1,255/12. Losers: "WiFi Soup" 56/0, "63 Things" 67/0, "Carol Panic" 206/0. Quote the file, not memory.
- Retention (research + script): best "Dino Track" kept 49.0% stayed/54.5% watched (curve 1.19 at 5%, 0.68 at 25%, 0.45 at 50%) and "vs the Sun" 45.8%/46.6% (0.66 at 25%) — both lead with a concrete thing + number. Worst "Tardigrade Nap" 14.4% and "Hatless Cricket" 15.9%: both spike at 5% (1.22/1.20) then halve by 25%. Every curve drops at 25% and again at 50%: number/absurdity in the first 3 seconds, cut the middle beat, land the twist before 75%. "Aurora" was watched 77.8% but kept only 19.2% — high watch % does not mean the hook worked.
- Hook rule (most common QA note, ~10 recent Shorts): name the animal/thing, the absurdity and the number in the first 3 seconds. Failed: "389 km/h" in sentence 4, "One walnut.", "Christmas carol concert:", "sweet sat two body lengths", "Your phone", "one monster trailer", "A puffin can hold sixty-one fish", "Hook is slow: lost sweet, no torch". No flat scene label, explanatory second sentence, or statistic before the joke. "Gerald" first, title under 50 chars including emoji (Ep 13 hit 55; 50/51 also flagged), 1-2 story emoji (🦃, not 🦊).
- Script rule (recurring QA note): 24-30s (60-75 words), one joke per beat, short storyteller sentences. Cut essay transitions ("Because of this", "However, WWF says") and spec-sheet lines. Speak the twist AND its cause; never leave the twist only in visuals, repeat the opening ("blamed his eyes again", "snooze again"), end circularly, or add a trailing beat after the payoff ("Gerald tried copying again"). The moral must match what is shown: "1 Day For A Week" had Gerald finish every task, so the lesson was false.
- One outcome (writer + animator): title, script, thumbnail and description must agree on ONE result and the SAME number, and name the thing that actually appears ("1,200 Beats" omitted "heart"; "Met a Beetle" had no beetle). Match the CTA word (description "Follow" vs narration "Subscribe"). Pick one ending: "63 Things" success vs failure, "9-Hour" vs "all morning", wifi vs soup, icing only in description, tail vs feather.
- Animator rule (recurring QA note): storyboard and show the cause before every payoff (bulb into dead socket, wrong-way fold, school joining); keep Gerald fully in frame and every label/card drawn and readable — cut-off glyphs, empty cards and text hidden by Gerald/props were flagged. Run scripts/layout_check.cjs and scripts/qa_review.py; the reviewer must return a score. Keep flat bright-cartoon: '3d' look conflicts with flat-science ("Carol Panic", "63 Things"); '3d' = 3D rig, '2d'/empty = flat.
- Topic choice: fact + daily-life tie + number + fresh news wins; date/festival-only with no factual surprise underperforms ("7 December Weddings" 166, "Hatless Cricket Auction" 126). English only — Hindi mosquito got 6 views.
- Format rotation: never repeat either of the last two rows in state/videos.csv (now gerald-holiday then gerald-learns); next must be gerald-tries, gerald-vs or gerald-friends (friends max 1 in 4).
- 3D test: 5 published 3d, 4 with stats: 376 views/2.8 likes/46.3% watched (n=2) vs same-day 2d 531/1.6/48.6% (n=2). Only "vs the Sun" (925/11) drives likes; no reach or retention gain; no new data since 9 Dec. Keep `gerald3d: "off"` — stop 3D, return to flat cartoon.
