#!/usr/bin/env bash
# Runs the gauntlet once a day, headless. Point launchd (macOS), a systemd timer or cron at this file
# (examples next to it). bash, not zsh: Linux machines often don't have zsh.
# Skips the day if today's report already exists, and never runs twice at once.
set -u
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
OSS_HOME="${OSS_HOME:?set OSS_HOME to your gauntlet home}"
export OSS_HOME
DAY=$(date +%F)
LOGDIR="$OSS_HOME/logs"
LOG="$LOGDIR/$DAY.log"
LOCK="${TMPDIR:-/tmp}/oss-gauntlet.lock"
mkdir -p "$LOGDIR"

[ -f "$OSS_HOME/reports/$DAY.md" ] && exit 0
if [ -f "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then
  exit 0
fi
echo $$ > "$LOCK"
trap 'rm -f "$LOCK"' EXIT

cd "$OSS_HOME"
echo "$(date) start" >> "$LOGDIR/scheduler.log"
claude -p "/oss-gauntlet

Daily headless run, nobody watching. Follow RULES.md to the letter.
If the package passes all 6 gates, publish it with bin/oss ship <id> --yes.
If anything needs a human decision, don't publish: leave it ready and say so in the report.
Finish by writing reports/$DAY.md and repeating the report as the last message." \
  --permission-mode auto > "$LOG" 2>&1
RC=$?
echo "$(date) end rc=$RC" >> "$LOGDIR/scheduler.log"

MSG="Run finished (rc=$RC). reports/$DAY.md"
grep -q "github.com/.*/pull/" "$OSS_HOME/reports/$DAY.md" 2>/dev/null && MSG="A contribution was published. reports/$DAY.md"
if [ "${OSS_NOTIFY:-1}" = 0 ]; then
  :  # notifications off (tests, servers)
elif command -v osascript >/dev/null; then
  osascript -e "display notification \"$MSG\" with title \"oss-gauntlet\"" 2>/dev/null
elif command -v notify-send >/dev/null; then
  notify-send oss-gauntlet "$MSG" 2>/dev/null
fi
exit 0
