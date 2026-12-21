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
- Data (research): 21 Dec stats.json has 7 runs, no totals/views/retention; 6 QA-passed Shorts failed upload (HTTP 400), 1 QA reject. Totals frozen 9 Dec (channel_history.csv): 24 subs, 14,008 views; live_stats.json frozen 9 Dec. Owner must refresh YT_REFRESH_TOKEN and grant yt-analytics.readonly; 77 QA-passed Shorts stuck since 10 Dec. Winning recipe: everyday hook + exact number in first 3s + one true checkable fact + same-day IN peg. Winners: "Dino Track" 1,255/12, birds "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun" 925/11. Losers: Hindi mosquito 6/1, "63 Things" 67/0, "WiFi Soup" 56/0.
- Retention (research + script): best "Dino Track" 49.0% stayed/54.5% watched (curve 1.19 at 5%, 0.68 at 25%, 0.45 at 50%) and "vs the Sun" 45.8%/46.6%; worst "Tardigrade Nap" 14.4%, "Hatless Cricket" 15.9%. Curve spikes ~1.2 at 5%, halves by 25%. "Aurora" 77.8% watched but 19.2% stayed: replays are not a hook. Name animal + number in first 3 words, cut the middle beat, land the twist before 75%.
- Hook rule (most common QA note): Gerald first, then absurdity + EXACT number in first 3 seconds; no flat scene label, random fact, verbless noun list, explanatory second sentence, statistic before joke, number twice, or fact-dump mid-story. 21 Dec repeats: "2,000 km/h" missing from Wind's first 2 sentences; Geese opened on a disjointed "a goose flew four thousand metres"; 3 Suns' "Nobody believed him" flat.
- Script rule: 24-30s, 60-75 words, one joke per beat, short storyteller sentences. Cut stiff essay words ("However", "Because of this", "Nobody believed him"); gerald-learns must have Gerald DISCOVER the fact, and the format tag must match the story. No circular repeat, trailing beat or closing re-ask.
- Payoff rule: ONE clear funny twist, show its cause in narration and visual, end on the reversal, set up the prize before the reveal. gerald-tries/gerald-vs must go hilariously wrong — a plan that simply works is soft. Since 7 Dec, 4 QA rejects: two 7 Dec (weak payoff, fixed in-house), 20/21 Dec near-duplicates (0.80, 0.84), dropped. No remakes.
- Fact rule (research + script): match source exactly, SPEAK the wow number, don't overstate. 21 Dec: say exactly 24 eyes (not "dozens"; 24 + 2 old ≠ 26), axolotl "about 40-50 days" not "40 days", don't call a real star system "in One Christmas Star". Older: wood frog freezes ~65% of body WATER; kiwi egg ~15% of mother's weight; "300 bones" is ~275-300.
- Format rule: rotate; never repeat either of the last 2; gerald-friends max 1 in 4; gerald-vs only for everyday enemies, not a cheetah. Check rotation before topics like "30,000 Sweets" (0.84 duplicate). English only — Hindi mosquito got 6 views.
- One outcome + title + animator rule: title, script, thumbnail and description agree on ONE result and SAME number, naming what appears. Titles start "Gerald", under 50 chars incl. 1-2 emoji (🦃 not 🦊), use the fact number, never "Ep 13" as the story number (3 Suns ~52, Axolotl exactly 50 chars). Set cartoon Shorts to a Comedy/Entertainment category, not 28 (Science & Technology). Storyboard the cause; keep Gerald fully in frame, labels drawn/readable, no cut-off glyphs or props hiding text. Since 7 Dec every Short runs scripts/layout_check.cjs and one-message scripts/qa_review.py (must return a score). Keep flat bright cartoon.
- Series (branding): every upload gets "| Ep N", EPISODE badge, watermark, spoken "Subscribe for N+1" and SUBSCRIBE card — never number titles yourself. Ep 1-12 out, next Ep 13 (21 Dec's 7 uploads failed). Ep 1-5: 671.6 views/3.4 likes vs 644.6/3.8 for the 5 before by date — no lift; keep for branding, not growth.
- 3D test (decided): 5 "3d" uploaded, 4 with data: 376 views/2.75 likes/46.3% watched vs same-day 2d 530.6/1.6/48.6%; all likes from "vs the Sun" (925/11). 3D lowers reach and clashes with the flat-science cartoon. Stop: set gerald3d "off" (series.json still "evening").
