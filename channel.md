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
- Series (branding): every upload gets "| Ep N", EPISODE badge, watermark, spoken "Subscribe for N+1" and a SUBSCRIBE card — never number titles yourself. Ep 1-12 uploaded; next Ep 13 (all uploads blocked since 10 Dec). Ep 1-5: 671.6 views/3.4 likes vs 644.6/3.8 for the 5 before by date — no lift; keep for branding, not growth.
- 3D test: only 4 3d Shorts published (3 render-failed), no new data since 9 Dec. 3d: 376 views/2.75 likes/46.3% watched (n=2) vs same-day 2d 531/1.6/48.6% (n=2) — no reach/retention gain; only "vs the Sun" (925/11) drives likes. Set gerald3d "off" (series.json still "evening"); "3d" also conflicts with flat-science.
- Data: stats.json has runs + token errors only, no totals/views/retention — refresh YT_REFRESH_TOKEN and grant yt-analytics.readonly. Last known totals (channel_history.csv, 9 Dec): 24 subs, 14,008 views; live_stats.json frozen 9 Dec. Winning recipe (research): familiar everyday hook + exact number in first 3s + one real checkable fact + same-day IN peg. Winners: "Dino Track" 1,255/12, "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun" 925/11. Losers: "WiFi Soup" 56/0, "63 Things" 67/0, "Carol Panic" 206/0, Hindi mosquito 6/1.
- Retention (research + script): best "Dino Track" 49.0% stayed/54.5% watched (curve 1.19 at 5%, 0.68 at 25%) and "vs the Sun" 45.8%/46.6%; worst "Tardigrade Nap" 14.4%, "Hatless Cricket" 15.9% — spike at 5%, halve by 25%. "Aurora" 77.8% watched but 19.2% stayed: replays are not a hook. Name the animal + number in the first 3 words, cut the middle beat (curves drop at 25%/50%), land the twist before 75%.
- Hook rule (most common QA note; 13-15 Dec: "four billion years" twice, "389 km/h" in sentence 4, "69 km/h" mid-sentence, "16,414"/"96 km/h" dry first, "220dB Shrimp" low energy, "7.8-Kilo Brain"/"8.78x" expository): Gerald first, then absurdity + EXACT number (not "sixteen thousand") in the first 3 seconds. No flat scene label, explanatory second sentence or statistic before the joke; title under 50 chars incl. emoji; 1-2 story emoji (🦃, not 🦊).
- Script rule: 24-30s, 60-75 words, one joke per beat, short storyteller sentences. Cut essay transitions ("Because of this", "However, WWF says") and spec lines. In gerald-learns Gerald must DISCOVER the fact, not already know it ("1 Day For A Week" used it as an excuse). Speak the twist AND its cause; one clean payoff, no circular repeat, trailing beat or closing re-ask ("565 km/h", "16,414"). Since 7 Dec, 2 Shorts sent back at 7.0 for weak/contradictory payoff — most common fault is the promised twist missing from narration.
- Fact rule (research + script; recurring 14-15 Dec QA): match the source exactly. mini-ICAL tracks muons (~58/m²/s), not neutrinos ("100 Trillion" conflated them); a wood frog freezes ~65% of body WATER, not "65% solid"; 7.8/1.4 ≈ 5.6, say "about five times". A set-up fact must pay off (pterygoid jaw-walk never resolved); align dessert names ("plum cake" vs "cake").
- One outcome (writer + animator): title, script, thumbnail and description must agree on ONE result and SAME number, and name what actually appears. Recent: giraffe sweet "across the room" yet "on his tail feather"; "1,200 Beats" omitted "heart"; "Met a Beetle" had no beetle; woodpecker copy direction reversed. Match CTA word; pick one ending ("63 Things", "9-Hour", wifi vs soup).
- Animator rule (recurring QA note): storyboard and show the cause before every payoff; keep Gerald fully in frame and every label/card drawn and readable — cut-off glyphs, empty cards and text hidden by Gerald/props were flagged. Since 7 Dec run scripts/layout_check.cjs and scripts/qa_review.py; reviewer must return a score. Keep flat bright cartoon.
- Topic + format: fact + daily-life tie + number + fresh IN peg wins; date/festival-only with no factual surprise underperforms ("7 December Weddings" 166, "Hatless Cricket" 126). English only — Hindi mosquito got 6 views. Rotate formats; never repeat either of the last two rows in state/videos.csv (now gerald-learns, gerald-tries); next gerald-holiday/gerald-vs/gerald-friends (friends max 1 in 4). Use gerald-vs only for everyday enemies — a cheetah or wood frog is not one.
