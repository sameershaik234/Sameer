# AI YouTube Team — 7 agents, 3 Shorts a day, no owner work

Runs free on GitHub Actions. Claude (your subscription) is the brain of every agent.

| # | Agent | What it does | File |
|---|-------|--------------|------|
| 1 | Researcher | Reads your channel's niche + today's YouTube trending, niche top videos and Google News; picks one hot topic and checks facts | `agents/1-research.md`, `scripts/fetch_trends.py` |
| 2 | Script writer | 30–38 s hook-first script, title, description, hashtags (`framework.md` rules) | `agents/2-script.md` |
| 3 | Animator | Custom animated motion graphics, 2.5D/3D-style depth, kinetic captions, transitions, sound FX (yt-video skill) | `agents/3-visuals.md` |
| 4 | Voice & music | Free Kokoro voice (en, hi, …), word timing, original synthesised music ducked under the voice | `scripts/voice.py`, `scripts/music.py` |
| 5 | Quality check | Technical checks (9:16, length, audio, black/frozen frames, duplicates) + Claude looks at frames and fact-checks. Rejects → animator fixes once → re-check. Still bad → not uploaded | `scripts/qa_check.py`, `agents/5-qa.md` |
| 6 | Uploader | Uploads to YouTube as public Short with the AI-content disclosure | `scripts/upload_youtube.py` |
| 7 | Manager | Every 24 h: stats + report to you as a GitHub issue (emailed to you), and updates the team's learnings | `agents/7-manager.md`, `report.yml` |

Schedule (IST): videos at 09:17, 14:47, 20:17 · report at 21:53. Change in `.github/workflows/*.yml`.

## One-time setup (about 20 minutes, then nothing)

### 1. Put this repo on GitHub
Keep it **public**: public repos get unlimited free Actions minutes (private gets 2,000/month, which is not enough for 3 videos a day). Your keys stay secret either way, because they live in GitHub Secrets, not in the code.

### 2. Connect Claude
On your computer, with Claude Code installed: `claude setup-token` → copy the token.
GitHub repo → Settings → Secrets and variables → Actions → **New repository secret**: `CLAUDE_CODE_OAUTH_TOKEN` = that token.
(Or use an API key instead: secret `ANTHROPIC_API_KEY`.)

### 3. Connect YouTube
1. https://console.cloud.google.com → new project → **APIs & Services → Library** → enable **YouTube Data API v3**.
2. **OAuth consent screen** → External → add your Gmail as a test user → then click **Publish app** (otherwise the token expires after 7 days).
3. **Credentials → Create credentials → OAuth client ID → Desktop app** → copy the Client ID and Client secret.
4. On your computer: `python3 scripts/get_youtube_token.py CLIENT_ID CLIENT_SECRET` → sign in with the channel's account → copy the refresh token.
5. Add secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

Note: YouTube marks uploads from unverified API projects as **private** until the project passes Google's free API audit (https://support.google.com/youtube/contact/yt_api_form). Apply once; until it's approved, the videos are still made and uploaded, and the daily report tells you.

### 4. Turn it on
Actions tab → enable workflows → **ai-youtube-team → Run workflow** once to test. From then on it runs itself.

## Controls (optional)
- `channel.md`: pin the niche/language (`Niche: AUTO` = follow your channel's existing videos). Write `Language: hi` for Hindi.
- Repo variable `UPLOAD_ENABLED=false` pauses uploads (videos still made, kept as run artifacts for 7 days).
- Repo variable `PRIVACY=private` uploads privately instead of public.

## Honest limits
- The animations are code-drawn motion graphics (diagram/explainer styles), not photoreal AI video.
- Claude subscription usage: each video is several agent runs; on Pro you may hit limits with 3 a day — Max or an API key is safer.
- YouTube can demonetise channels for mass-produced, repetitive content. The QA agent blocks duplicates and low-quality renders, but the risk is yours as the owner.
