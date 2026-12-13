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
- Series (branding only): every upload gets "| Ep N", EPISODE badge, watermark, spoken "Subscribe for N+1" and a SUBSCRIBE card — never number titles yourself. Ep 1-12 uploaded, next Ep 13 (blocked by upload failure). Ep 1-5: 671.6 views/3.4 likes vs 644.6/3.8 for the 5 before — no lift. Keep for branding, not growth.
- Winning recipe (research): familiar everyday hook + exact number in first 3s + one real checkable fact + same-day IN peg. Source state/live_stats.json — stats.json is broken (no totals/per-video data; snapshot 9 Dec). Last 7 days: "vs the Sun" 925/11, "Charger" 892/3, "Kulkuls" 892/2; all-time "Dino Track" 1,255/12. Losers: "WiFi Soup" 56/0, "63 Things" 67/0, "Carol Panic" 206/0.
- Retention (research + script): best "Dino Track" 49.0% stayed/54.5% watched (curve 1.19 at 5%, 0.68 at 25%) and "vs the Sun" 45.8%/46.6% — both lead with a thing + number. Worst "Tardigrade Nap" 14.4%, "Hatless Cricket" 15.9%: spike at 5%, halve by 25%. Curves drop at 25% and 50%: number first 3s, cut middle beat, twist before 75%. "Aurora" 77.8% watched but 19.2% stayed — high watch % is not a good hook.
- Hook rule (most common QA note; again 12 Dec: "69 km/h" mid-sentence, "16,414" in sentence 4): name the thing, absurdity and EXACT number (not "sixteen thousand") in the first 3 seconds. No flat scene label, explanatory second sentence or statistic before the joke. "Gerald" first, title under 50 chars incl. emoji (Ep 13 hit 55), 1-2 story emoji (🦃, not 🦊).
- Script rule (recurring QA note): 24-30s, 60-75 words, one joke per beat, short storyteller sentences. Cut essay transitions ("Because of this", "However, WWF says") and spec lines. In gerald-learns Gerald must DISCOVER the fact, not already know it ("1 Day For A Week" used it as an excuse). Speak the twist AND its cause; no closing re-ask or filler after payoff ("565 km/h", "16,414"), no circular repeat or trailing beat. Since 7 Dec, 2 Shorts were sent back at QA 7.0 for weak/contradictory payoff — most common fault is the promised twist missing from narration.
- One outcome (writer + animator): title, script, thumbnail and description must agree on ONE result and SAME number, and name what actually appears. "1,200 Beats" omitted "heart", "Met a Beetle" had no beetle, woodpecker copy direction reversed, "40,000 Muscles" tagged gerald-vs but played as fact-learn. Match CTA word; pick one ending ("63 Things", "9-Hour", wifi vs soup, icing only in description).
- Animator rule (recurring QA note): storyboard and show the cause before every payoff; keep Gerald fully in frame and every label/card drawn and readable — cut-off glyphs, empty cards and text hidden by Gerald/props were flagged. Since 7 Dec run scripts/layout_check.cjs and scripts/qa_review.py; reviewer must return a score. Keep flat bright cartoon; "3d" conflicts with flat-science.
- Topic choice: fact + daily-life tie + number + fresh news wins; date/festival-only with no factual surprise underperforms ("7 December Weddings" 166, "Hatless Cricket" 126). English only — Hindi mosquito got 6 views.
- Format rotation: never repeat either of the last two rows in state/videos.csv (now gerald-vs then gerald-learns); next must be gerald-tries, gerald-holiday or gerald-friends (friends max 1 in 4).
- 3D test: 5 published 3d; 4 with stats: 376 views/2.8 likes/46.3% watched (n=2) vs same-day 2d 531/1.6/48.6% (n=2). Only "vs the Sun" (925/11) drives likes; no reach or retention gain; no new data since 9 Dec. Keep gerald3d "off" (series.json still "evening" — recommendation not applied).
