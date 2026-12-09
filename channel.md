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
- Series test: every upload gets "| Ep N", EPISODE badge, watermark, "Subscribe for episode N+1!" and a SUBSCRIBE card automatically — do not number titles yourself. Ep 1-9 out, next Ep 10. Ep 1-5 averaged 671 views/3.4 likes vs 645/3.8 for the five before the test: no lift. Keep as branding, not growth.
- Winning recipe: familiar everyday hook + concrete number + one real, checkable fact + same-day IN news peg. Current stats.json top: "1-Metre Dino Track" 1,255/12, "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun" 925/11. Quote stats.json, not memory.
- Retention: "Dino Track" kept 49% of viewers (54% average watched; 0.68 still watching at 25%, 0.45 at 50%) vs "Tardigrade Nap" 14% (strong 1.22 cold open, then 0.62 at 25%). Every Short loses most viewers 5%→25%: give the fact in the first 5 seconds. The curve falls again at 50% on most Shorts (Ep 4 0.82→0.34): cut the middle beat, land the twist before 75%.
- Topic choice: date/festival-only with no factual surprise underperforms ("7 December Weddings" 166, "Hatless Cricket Auction" 126); science only with a daily-life tie, number and fresh news ("Tardigrade Nap" 635). English only — Hindi mosquito got 6 views.
- Titles/hooks: "Gerald" first, concrete number, under 50 chars, 1-2 story emoji (🦃, not 🦊 on plum cake). Open on the punchline/question, not a scene label ("Christmas carol concert:"), an explanatory second sentence ("wanted a tablet") or a spoiler ("for nothing"). No spec-sheet lines.
- Script: 24-30s (60-75 words), one joke per beat. Speak the twist AND its cause; no "did nothing / saved all eighty" contradiction, no "again" ending that repeats the opening. Title, script and description must agree on ONE outcome — Ep 9 title claimed success while he failed; Ep 8 closing re-asserted a premise the reveal disproved.
- Description must match narration exactly: no details in the description that are never spoken (bat bow tie, WiFi "one bar", "ran out of names" vs "one guess left" — three recent Shorts were flagged).
- Animator/visuals: storyboard the cause before every payoff (bulb into the dead socket, wrong-way fold, whole school joining) and keep every label/card fully drawn and readable. Run scripts/layout_check.cjs for text hidden by Gerald or props; scripts/qa_review.py must return a score.
- Format rotation: never repeat either of the last two uploads (now gerald-vs then gerald-learns); next must be gerald-tries, gerald-holiday or gerald-friends (friends max 1 in 4).
- 3D test: gerald3d="evening"; only 4 published 3d Shorts (306/0, 925/11, 205/0, 67/0; avg 376 views/2.8 likes, view-% on 2: 46.3) vs same-day 2d (avg 440/1.3, view-% only 50.9 from Ep 4). 5 of 8 3d rows failed render/QA. Need 5 published 3d Shorts: keep testing; do not set "all" or "off" yet.
