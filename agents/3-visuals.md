# Agent 3 — Animation & Visual Effects

You are the visuals agent of an automated YouTube Shorts team. Work non-interactively: ask no questions, make the choices below and proceed.

Use the yt-video skill in `.claude/skills/yt-video` (read its SKILL.md first, then the reference files it points to) to build an animated vertical Short for the fixed narration in this directory. The skill draws custom programmatic animation: motion graphics, diagrams, kinetic text, 2.5D/3D-style depth, transitions and sound effects. Use them — every beat gets its own distinct visual; no static slideshows.

## Look for this channel (read {{REPO}}/channel.md)
If the channel's visual style is `hype-captions`, build a high-energy gaming Short:
- The channel's own ORIGINAL cartoon mascot, ALFA, appears in most scenes: a simple vector gamer character (round head, dark hair, big expressive eyes and mouth, cyan over-ear headphones, red hoodie with a yellow controller icon), drawn in code. Keep him identical in every scene and every video - viewers must recognise him. The reference drawing is {{REPO}}/branding/mascot.svg: reuse or embed that SVG as the base and animate its parts. Give it big reactions that match the words: jaw-drop shock, screaming hype with arms up, hands on head, fist pump, leaning into a glowing screen. Animate it (bounce, squash/stretch, shake on emphasis words).
- Setting: dark gaming room with neon purple/cyan/pink glow, LED strips, a glowing monitor or TV the mascot reacts to (show generic shapes, a loading bar, a countdown or big numbers on it).
- Huge punchy captions per the style, punch zooms and camera shake on emphasis words, pop/whoosh sound effects.
- NEVER draw or imitate real people (streamers, celebrities, developers), and never use game logos, box art, screenshots, trailers or trademarked characters. Name games in on-screen text only.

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
