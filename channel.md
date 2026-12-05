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
- Series test (6 Dec): episodes on — "| Ep N" title, EPISODE badge, watermark, spoken "Subscribe for episode N+1!" and SUBSCRIBE end card, all added automatically. Do not number titles yourself. Next is Ep 2; only Ep 1 is out (scheduled 6 Dec 03:47, so its 2 views are not a flop). Compare Ep 1-5 with the 5 before the test by date once Ep 5 is live.
- Research: pick an everyday, widely-known topic first — Wordle "5 Guesses" 1,079 views, "42 km in Space" 800, plum cake 398. Abstract science only when tied to daily life; science works with a thin plot if it has a number and fresh news ("1,000-Year Tardigrade Nap" 602).
- Winning recipe: familiar hook + concrete small number + one real, checkable fact + same-day IN news peg. "1-Metre Dino Track" is top at 1,252 views/12 likes. Quote current stats.json counts, not memory — YouTube revises them (was 1,101, then 1,175).
- Avoid season/date-only topics with no factual surprise: "7 December Weddings" 163 views, "Hatless Cricket Auction" 126.
- Titles: English only — the Hindi "मच्छर" Short got 5 views on an en channel. Start with "Gerald", real number when it fits, under 50 chars, 1-2 emoji at the end, include 🦃 and only emoji that appear in the story (plum cake used 🦊 with no fox).
- Script: 24-30s (60-75 words) to lift watch-through (Wordle only 47.7% watched); one clear joke per beat, twist at the end.
- Format rotation: last two uploads are gerald-learns then gerald-vs; next must be gerald-tries, gerald-holiday or gerald-friends (friends max 1 in 4). Never repeat either of the last two.
- QA/ops: write spoken numbers in words.json ("eighty-eight", not "airy eight"); every label/card fully drawn, not half-cut or empty (caused QA 6 and QA 4 rejections); log a failure reason on every run. Earlier "YouTube secrets missing" skips fixed by the team; uploads work again.
- Plum-cake upload was fine but its memory save clashed with a parallel run; team restored the row by hand. Space uploads 4h+ apart (same-minute posts got 8 views each); four uploads in 24h against a target of 3 did not hurt views.
- Don't judge videos under ~24h; re-check before calling a flop ("Faked the Aurora" 20 → 144, "10,000 km Mountain" 30 → 81).
