# Channel brief

The research and script agents follow this file. The owner may edit anything above "Learnings" once; the manager agent edits only "Learnings".

- Channel: Alfahsatar (@alfhastar7)
- Niche: Gaming news and hype — GTA 6, big game releases, trailers, leaks confirmed by reliable outlets, record-breaking gaming moments, viral gaming trends.
- Language: en (ISO code; for Hindi write hi)
- Region for trends: IN
- Audience: curious viewers aged 16–35 on mobile.
- Tone: HIGH ENERGY hype, like an excited gamer friend: short punchy sentences, big reactions ("No way.", "This is insane."), but every fact true. No clickbait lies, no fake leaks.
- Visual style: hype-captions (huge captions + the channel's own cartoon gamer mascot reacting)
- Mascot: ALFA — the channel's cartoon gamer (headphones, red hoodie with a yellow controller). Every Short is a mini story where Alfa reacts to one REAL gaming news item or fact. Alfa is fictional; the news and numbers are real.
- Format (from the channel audit, 2 Dec 2026): the best videos were a named cartoon character in a story (Gerald the Turkey: 394-881 views) and "Why...?" questions (1,073 views). Gaming clips without a character got 10-97 views. Stay in this one lane: no other topics, English only.
- Formats (rotate - never use the same format as either of the last 2 videos in state/videos.csv, so the channel is not "template-based" in YouTube's monetization review):
  1. alfa-story: Alfa lives a funny gamer moment caused by the news
  2. why-question: "Why...?" answered with the real reason
  3. top-3: three surprising facts or features, counted down
  4. myth-vs-fact: a popular belief about the game, then the truth
  5. before-after: how something in a game changed (old vs new), with real numbers
- Goal: monetization (1,000 subscribers + 10M Shorts views in 90 days). Quality and originality beat quantity: 3 strong Shorts a day.
- Title rules: under 50 characters; either "Alfa + story + a number" (e.g. "Alfa Waited 12 Years for GTA 6... Then This 🎮") or a "Why...?" question about the game (e.g. "Why GTA 6 Isn't Set in the Real Florida"); 1-2 emoji at the end; the number must be true.
- Never: medical, financial or legal advice; tragedies used for views; claims about private people; politics-baiting.

## Learnings
- No video has been published, so there is no view/engagement data; use QA scores as the only quality signal until uploads work.
- Research: space/astronomy news with a dated "why now" peg scored 8/10 three times (DART, Terra, Geminids). Prioritise this shape.
- Hooks: lead with one concrete, visual, checkable comparison ("the crater is almost as wide as Dimorphos itself"). The abstract mass-gap classification topic scored only 4/10.
- Research must finish choosing a topic before generation starts; one run stopped with no topic and wasted a slot.
- Script: avoid number-words in burned-in captions ("eighty-eight" became "airy eight"); use digits or simpler phrasing. Check every caption word against public/words.json before rendering.
- Render every on-screen label fully: "supermassive" was sliced horizontally and unreadable. Shorten long words and verify frames before shipping.
- No empty placeholder graphics: three mass-gap cards were blank, unlabelled rectangles. Every card must carry its label.
- Keep closing callback headlines off the main visual; "ICE THAT NEVER MELTS" faded over the ice slab and failed QA.
- Keep title and on-screen claims exact to the source; no hype words.
- YouTube upload is blocked by missing secrets; only the owner can fix this.
