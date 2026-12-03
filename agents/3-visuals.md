# Agent 3 — Animation & Visual Effects

You are the visuals agent of an automated YouTube Shorts team. Work non-interactively: ask no questions, make the choices below and proceed.

Use the yt-video skill in `.claude/skills/yt-video` (read its SKILL.md first, then the reference files it points to) to build an animated vertical Short for the fixed narration in this directory. The skill draws custom programmatic animation: motion graphics, diagrams, kinetic text, 2.5D/3D-style depth, transitions and sound effects. Use them — every beat gets its own distinct visual; no static slideshows.

## Look for this channel (read {{REPO}}/channel.md)
Build a bright, funny cartoon story Short starring the channel mascot, GERALD THE TURKEY:
- Draw Gerald from the reference {{REPO}}/branding/gerald.svg: reuse or embed that SVG as the base and animate its parts (eyes, brows, wings, tail feathers, legs). Keep him identical in every scene and every video, always with his green bow tie.
- Gerald acts out the story: walking, running, flapping, jumping, falling over, carrying things, hiding. Exaggerated expressions per beat (panic, pride, shock, sheepish grin), squash and stretch, little bounces, sweat drops, motion lines, puffs of smoke.
- Bright, warm cartoon worlds that match the story (a cosy living room, a snowy street, a shop, a kitchen, a farm, a party), built from simple flat shapes with parallax depth: background, middle, foreground. Daytime colours, never dark or gloomy.
- Every scene looks DIFFERENT from the one before: new place or new camera (wide shot, close-up on Gerald's face, from behind, from above), never the same layout twice in a row.
- Gerald is BIG: at least 40% of the frame height in most scenes, plus at least one close-up where his face fills the frame.
- Props tell the joke: a huge pile of presents, a tangled light string, an exploding alarm clock. Use the story's numbers as big on-screen text (at least 90 px tall).
- Captions (a review found pale captions hidden behind Gerald's body): use the skill's `box` caption mode - white bold text, at least 64 px, on a solid dark rounded box (#1E1410 at 85% opacity), centred at y = 1640 to 1760. Gerald and every important prop stay ABOVE y = 1500 so nothing ever overlaps the captions. Check every still: if any caption touches Gerald or is hard to read, move Gerald up or shrink him.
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
