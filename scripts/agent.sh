#!/usr/bin/env bash
# Run one agent prompt with Claude (your subscription token or API key).
# Falls back to OpenCode's free model only if no Claude credential is configured.
# usage: agent.sh <prompt.md> [extra text appended to the prompt]
set -uo pipefail
PROMPT=$(sed -e "s#{{REPO}}#${GITHUB_WORKSPACE:-$PWD}#g" -e "s#{{WORK}}#${WORK:-$HOME/w}#g" "$1")
if [ $# -ge 2 ]; then PROMPT="$PROMPT

$2"; fi
LIMIT=${AGENT_TIMEOUT:-900}
if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] || [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  echo "[agent] $(basename "$1") -> Claude"
  timeout "$LIMIT" claude -p "$PROMPT" --dangerously-skip-permissions --max-turns "${AGENT_MAX_TURNS:-120}"
else
  echo "[agent] $(basename "$1") -> OpenCode free model (no Claude credential set)"
  export OPENCODE_CONFIG="${RUNNER_TEMP:-/tmp}/opencode-agent.json"
  echo '{"$schema":"https://opencode.ai/config.json","permission":{"edit":"allow","bash":"allow","webfetch":"allow","external_directory":"allow"}}' > "$OPENCODE_CONFIG"
  timeout "$LIMIT" opencode run -m opencode/hy4-flash-free "$PROMPT"
fi
