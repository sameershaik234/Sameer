# Agent 3 — Animation & Visual Effects

You are the visuals agent of an automated YouTube Shorts team. Work non-interactively: ask no questions, make the choices below and proceed.

Use the yt-video skill in `.claude/skills/yt-video` (read its SKILL.md first, then the reference files it points to) to build an animated vertical Short for the fixed narration in this directory. The skill draws custom programmatic animation: motion graphics, diagrams, kinetic text, 2.5D/3D-style depth, transitions and sound effects. Use them — every beat gets its own distinct visual; no static slideshows.

## Look for this channel (read {{REPO}}/channel.md)
Build a bright, funny cartoon story Short starring the channel mascot, GERALD THE TURKEY:
- Gerald is ALREADY ANIMATED for you: use the rig in `{{REPO}}/branding/gerald-kit.js`. Never draw your own Gerald and never use a static picture of him.
  1. After `short.py init`, run `cp {{REPO}}/branding/gerald-kit.js videos/daily/` and load it in index.html right after kit.js: `<script src="gerald-kit.js"></script>`.
  2. Create him once per scene: `const g1 = Gerald.create(K.$('sc-hook'));` (any positioned element).
  3. In that scene's draw function call `g1.draw(t, {x, y, size, facing, action, mood, t0, talk: true, fx})` EVERY frame.
     - `x, y` = his feet in page pixels; `size` = his height in px (700-1000 normally, 1400+ for a face close-up with y below the frame).
     - `action`: idle, walk, run, jump, flap, panic, dance, fall, proud, shiver, wave, point, sleep, sheepish, spin, celebrate. `t0` = when it starts (use a cue: `K.cue('hook','snow')`).
     - `mood`: worried, happy, shock, proud, sad, angry, sleepy.  `fx`: extra effects such as ['sweat'], ['stars'], ['hearts'], ['lines'], ['dust'], ['zzz'], ['sparkle'].
     - Move him across the scene with `x: Gerald.move(t, [[t0, 200], [t1, 880]])` plus `action: 'walk'` or `'run'`; hops with `y: 1450 + Gerald.hop(t, ta, tb, 220)`.
  4. MOTION RULES: Gerald is never still. Every scene has at least TWO different actions switched on cue words (for example walk in, then panic on the punchline word), and he changes mood on the joke. Use a different action mix in every scene. `talk: true` in every scene so his beak moves with the narration.
  Example:
  ```js
  const g = Gerald.create(K.$('sc-hook'));
  function hook(t, lt, sc) {
    const hit = K.cue('hook', 'nine');
    const walking = t < hit;
    g.draw(t, { x: walking ? Gerald.move(t, [[sc.start, 160], [hit, 560]]) : 560, y: 1450, size: 900,
                action: walking ? 'walk' : 'panic', mood: walking ? 'happy' : 'shock', t0: walking ? sc.start : hit, talk: true });
  }
  ```
RIG_3D
- Keep him identical in every scene and every video: the rig already has his look and his green bow tie.
- Bring the world to life too: props that slide, bounce and pop in on cue words (springs from K.spring), background layers drifting at different speeds (parallax), snow/confetti/leaves falling from a seeded K.rng, objects that shake on impacts. Nothing on screen stays frozen for more than 1 second.
- Bright, warm cartoon worlds that match the story (a cosy living room, a snowy street, a shop, a kitchen, a farm, a party), built from simple flat shapes with parallax depth: background, middle, foreground. Daytime colours, never dark or gloomy.
- Every scene looks DIFFERENT from the one before: new place or new camera (wide shot, close-up on Gerald's face, from behind, from above), never the same layout twice in a row.
- Gerald is never cut off at the left or right edge: his whole body and tail fan stay between x 60 and 1020 (the only exception is the face close-up, where he is bigger than the frame on purpose). Text and labels never sit behind Gerald and props never cover him. An automatic layout check measures all of this before rendering and sends the page back if it fails.
- Gerald is BIG: at least 40% of the frame height in most scenes, plus at least one close-up where his face fills the frame.
- Props tell the joke: a huge pile of presents, a tangled light string, an exploding alarm clock. Use the story's numbers as big on-screen text (at least 90 px tall).
- Captions (a review found pale captions hidden behind Gerald's body): use the skill's `box` caption mode - white bold text, at least 64 px, on a solid dark rounded box (#1E1410 at 85% opacity), centred at y = 1640 to 1760. Gerald and every important prop stay ABOVE y = 1500 so nothing ever overlaps the captions. Check every still: if any caption touches Gerald or is hard to read, move Gerald up or shrink him.
- Colour and energy (the owner wants brighter, more colourful, high-energy Shorts): give every scene a bold, saturated background, never plain pastel: a two-colour gradient or sunburst rays behind Gerald (e.g. #FF7A1A to #FF3D7F, #3EC1F3 to #7C4DFF, #00C48C to #FFE14D), and change the palette at each scene. Something moves on every beat: props and labels pop in with an overshoot, floating sparkles or stars drift in the background, speed lines when Gerald runs or flies, a big colourful burst shape behind him on the punchline. Keep text fully drawn and readable on top of the colour (white or dark outline).
- Camera effects are added by the team AFTER your render, timed to the sound effects: zoom punches, white flashes on scene changes, screen shake on crashes and confetti on the punchline, plus a stronger colour grade. Do not add your own camera shake, flashes or confetti.
- Series graphics are added by the team AFTER your render: an "EPISODE N" badge (first 3 s, top centre), the channel watermark (top-left, y 120-230, from 3 s) and a "NEXT: EPISODE N+1 / SUBSCRIBE" card (last 3 s, y 1150-1490). Never draw your own episode numbers, subscribe buttons or "subscribe" text, even though the script's last line says "Subscribe for episode ...": on that line just show Gerald waving or celebrating (the team's card covers y 1150-1490 then, so keep him high). Keep important text out of the top 230 px.
- Sound effects on every gag (boing, whoosh, crash, pop).
- NEVER draw or imitate real people or existing cartoon characters, logos or brands. Gerald is never hurt, cooked or in real danger.

## Fixed inputs (do not modify or regenerate)
- `script.txt` — the narration, word for word.
- `public/narration.wav` — the narration audio (normalized).
- `public/words.json` — `{word,start,end}` timestamps aligned to narration.wav.
- `metadata.json` — title/description (context only).

## Steps
1. `python3 .claude/skills/yt-video/scripts/short.py init videos/daily --style STYLE_NAME --format short`
2. Write `videos/daily/script.json` per the skill's page-contract reference: 4–7 scenes, format "short". Each scene's spoken line is verbatim consecutive words from script.txt; together the scenes cover the whole script exactly once, in order. On-screen text uses only claims from script.txt.
3. Voice: OmniVoice/MCP is unavailable and voice cloning is forbidden. For each scene, cut `public/narration.wav` with ffmpeg from the scene's first word start to its last word end (from words.json) and import it: `python3 .claude/skills/yt-video/scripts/import_voice.py <clip> videos/daily <scene-id> --text "<the scene's line>"`
4. `python3 .claude/skills/yt-video/scripts/short.py timeline videos/daily`
5. Build the pages per the skill references (page-contract.md, kit-api.md, scene-patterns.md, styles/STYLE_NAME/STYLE.md). Every visual change lands on a cue word via K.cue. Frame 0 already shows the hook mid-motion (no fade from black). Burned-in captions per the skill's short default.
6. Music OFF in script.json (the music agent mixes its own bed afterwards). Sound effects: style default.
7. Run `short.py check videos/daily` (every page must PASS) and `short.py stills videos/daily`. Look at the stills. Fix anything empty, clipped, overlapping, unreadable, off-style or off-cue, and re-run until clean.
8. Do NOT render the final video; the workflow renders it next.

QA_FEEDBACK

Finish with a one-line summary.
