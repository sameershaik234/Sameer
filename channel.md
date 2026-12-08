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
- Series test: all Shorts are numbered — "| Ep N" title, EPISODE badge, watermark, spoken "Subscribe for episode N+1!" and SUBSCRIBE end card, added automatically; do not number titles yourself. Ep 1-7 out, next Ep 8. Ep 1-5 averaged 654 views/3.4 likes vs 645/3.8 for the 5 Shorts before the test by date: no lift. Keep the style as branding; do not rely on it for growth.
- Winning recipe: familiar everyday hook + concrete small number + one real, checkable fact + same-day IN news peg. Top in current stats.json: "1-Metre Dino Track" 1,255/12, "5 Guesses" 1,122/6, "42 km in Space" 996/6, "vs the Sun: 3,000 Nits" 869/11. Quote stats.json counts, not memory — YouTube revises them.
- Avoid season/date-only topics with no factual surprise ("7 December Weddings" 165, "Hatless Cricket Auction" 126). Use science only with a daily-life tie, a number and fresh news ("1,000-Year Tardigrade Nap" 635).
- Titles/hooks: English only — Hindi "मच्छर" got 6 views. "Gerald" first, real number, under 50 chars, 1-2 emoji from the story only (🦃, not 🦊 on plum cake). Open on the punchline/question, not a scene label ("Christmas carol concert:") or an explanatory second sentence ("wanted a tablet"); never spoil the twist in the cold open ("for nothing").
- Script: 24-30s (60-75 words), one joke per beat. The promised twist and its cause must be spoken in the narration, not left to visuals; no contradictory payoff ("did nothing" then "saved all eighty"), no "again" ending that just repeats the opening, no spec-sheet lines, no description/script mismatch — these caused both 7 Dec QA-7 rejections.
- Visuals: show the cause on screen before the payoff — a new bulb entering the dead socket, the wrong-way fold, the whole school joining the guitar — and keep every label/card fully drawn and readable. Check text hidden by Gerald or props with scripts/layout_check.cjs.
- Format rotation: last two uploads are gerald-holiday then gerald-tries; next must be gerald-vs, gerald-learns or gerald-friends (friends max 1 in 4). Never repeat either of the last two.
- Topics (8 Dec, 21 Shorts): surprising real-fact stories (dino track, birds, space run, the Sun, tardigrade) average about 770 views; festival/local-event stories (cricket, weddings, shoes, carols, bow tie) about 470. 3D vs 2D made no clear difference (Ep 2 306, Ep 3 896, Ep 6 206). Likes are about 1% and there are 0 comments: viewers watch but do not react, so the payoff must be a real "wait, WHAT?" fact.
- QA/ops: write spoken numbers in words.json ("eighty-eight", not "airy eight"); one-message reviewer must return a score; log a failure reason on every run. Two 7 Dec Shorts were sent back for missing/contradictory payoffs; three 6 Dec "3d" runs failed at render and the team recovered with two QA-8 uploads.
- Upload ops: space uploads 4h+ apart (same-minute posts got 8 views each); a parallel-run memory clash on the plum-cake Short was repaired by hand. Re-check videos under ~24h before calling a flop ("Faked the Aurora" 20 → 144, "10,000 km Mountain" 30 → 81).
- 3D test: gerald3d="evening". Only 3 published 3d Shorts (305/0, 869/11, 206/0; avg 460 views/3.7 likes); 5 of 8 3d rows failed render or QA. Same-day 2d on 7 Dec averaged 604/1.5; no view-% data in any file. Keep testing; choose "all" or "off" only after 5 published 3d Shorts can be compared with same-day 2d ones.
