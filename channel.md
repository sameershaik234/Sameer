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
- Series (branding): every upload gets "| Ep N", EPISODE badge, watermark, spoken "Subscribe for N+1" and SUBSCRIBE card — never number titles yourself. Ep 1-12 uploaded; next Ep 13; all uploads blocked 10-19 Dec. Ep 1-5: 671.6 views/3.4 likes vs 644.6/3.8 for the 5 before by date — no reach lift; keep for branding, not growth.
- 3D test: 5 "3d" Shorts published (4 with data): 376 views/2.75 likes/46.3% watched vs same-day 2d 530.6/1.6/48.6%. 3D lowers reach; likes come only from "vs the Sun" (925/11). Stop: set gerald3d "off" (still "evening" in series.json); 3d also clashes with flat-science.
- Data: stats.json (19 Dec) has 7 runs + token error only — no totals/views/retention. Owner must refresh YT_REFRESH_TOKEN and grant yt-analytics.readonly; 7 QA-passed scripts await upload. Totals frozen 9 Dec (channel_history.csv): 24 subs, 14,008 views; live_stats.json frozen 9 Dec. Winning recipe (research): familiar everyday hook + exact number in first 3s + one real checkable fact + same-day IN peg. Winners: "Dino Track" 1,255/12, "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun" 925/11. Losers: Hindi mosquito 6/1, "63 Things" 67/0, "WiFi Soup" 56/0, "Carol Panic" 206/0.
- Retention (research + script): best "Dino Track" 49.0% stayed/54.5% watched (curve 1.19 at 5%, 0.68 at 25%, 0.45 at 50%) and "vs the Sun" 45.8%/46.6%; worst "Tardigrade Nap" 14.4%, "Hatless Cricket" 15.9% — curve spikes ~1.2 at 5%, halves by 25%. "Aurora" 77.8% watched but 19.2% stayed: replays are not a hook. Name the animal + number in the first 3 words, cut the middle beat, land the twist before 75%.
- Hook rule (most common QA note incl. 19 Dec): Gerald first, then absurdity + EXACT number in first 3 seconds; no flat scene label, explanatory second sentence, statistic before the joke, number twice, or fact-dump mid-story. 19 Dec repeats: "10 Million Lights" spoke "10 million lights" but not "10 million stars" until sentence 4; "Butterfly" and "Kiwi Egg" opened on setup. Title under 50 chars incl. emoji ("3.7-Metre Legs" ~51); 1-2 story emoji (🦃, not 🦊).
- Script rule: 24-30s, 60-75 words, one joke per beat, short storyteller sentences. Cut essay transitions ("However", "Because of this, ...") — 19 Dec "Plane 1%" used "Because of this" to overclaim causality. In gerald-learns Gerald must DISCOVER the fact, not already know it. No circular repeat, trailing beat or closing re-ask.
- Payoff rule: land ONE clear funny twist, show its cause in narration and visual, end on the reversal — not a moral, vague line or trailing beat. Set up the prize before the reveal ("Butterfly" sweet never set up; "Spider Crab" skipped the sweet-slip beat; "Kiwi Egg" ended "back on the egg"; "10 Million Lights" muddled the ninth bulb). gerald-tries/gerald-vs must go hilariously wrong — a plan that simply works is soft. Since 7 Dec, 2 Shorts sent back at 7.0 for weak/contradictory payoff ("80 Christmas Lights", "Bat"), both fixed in-house.
- Format rule: rotate; never repeat either of the last 2 (recent uploads: gerald-holiday, gerald-tries → next gerald-vs/gerald-learns/gerald-friends; friends max 1 in 4; gerald-vs only for everyday enemies, not a cheetah). English only — Hindi mosquito got 6 views.
- Fact rule (research + script; recurring 14-19 Dec): match the source exactly — "Frozen 14 Years" conflated a 14-year egg-to-moth life cycle with 14 years frozen; say kiwi egg is "15% of her body weight"; the 1% cooking oil did not power the Air India flight; a butterfly cannot carry off a sweet; mini-ICAL tracks muons (~58/m²/s), not neutrinos; wood frog freezes ~65% of body WATER, not "65% solid"; "300 bones" is "about 275-300"; speak the exact wow stat ("Million Tail Feathers" never said 1,000,000 hairs).
- One outcome + animator rule: title, script, thumbnail and description agree on ONE result and SAME number, and name what actually appears. Storyboard and show the cause before every payoff; keep Gerald fully in frame and every label/card drawn and readable — cut-off glyphs, empty cards, text hidden by Gerald/props flagged (2 Dec), none since. Since 7 Dec run scripts/layout_check.cjs and scripts/qa_review.py; reviewer must return a score. Keep flat bright cartoon.
