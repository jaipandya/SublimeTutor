# Start an X server and Sublime Text, with a copy of the
# package from /package (the repository: the copy keeps the test's plugin
# reloads away from a Sublime Text running outside), then play the chapters:
#   run.sh CHAPTER:TRACK [CHAPTER:TRACK ...] [-- live_test.py options]
set -u
PACKAGES=~/.config/sublime-text/Packages
mkdir -p "$PACKAGES/User" /tmp/shots
cp -r /package ~/package && rm -rf ~/package/.git
if [ "${INSTALL:-}" = 1 ]; then
  # The zipped install that tools/linux_live_test.sh made with git archive
  mkdir -p ~/.config/sublime-text/"Installed Packages"
  cp "/shots/Sublime Tutor.sublime-package" ~/.config/sublime-text/"Installed Packages"/
  export LIVE_RELOAD=~/.config/sublime-text/"Installed Packages/Sublime Tutor.sublime-package"
else
  ln -sfn ~/package "$PACKAGES/Sublime Tutor"
fi
# A debugging plugin, if one is given (tools/linux_live_test.sh with PROBE)
[ -d /probe ] && cp -r /probe "$PACKAGES/ZZProbe"
# No update checks or nags in the way of the keys
echo '{"update_check": false, "hot_exit": "disabled", "remember_workspace": false}' \
  > "$PACKAGES/User/Preferences.sublime-settings"
# FORGIVING=1 plays the coach as Windows has it (see "forgiving" in the settings)
[ "${FORGIVING:-}" = 1 ] && echo '{"forgiving": true}' \
  > "$PACKAGES/User/Sublime Tutor.sublime-settings"

Xvfb :99 -screen 0 1600x1000x24 -nolisten tcp >/dev/null 2>&1 &
sleep 1
/opt/sublime_text/sublime_text >/tmp/sublime.log 2>&1 &
for _ in $(seq 1 60); do
  xdotool search --class sublime_text >/dev/null 2>&1 && break
  sleep 0.5
done
sleep 3

status=0
first=1
for job in "$@"; do
  if [ "${job#/}" != "$job" ]; then
    # A script of its own in a mounted folder, such as /shots/click.py
    echo "=== $job"
    python3 "$job" || status=1
    continue
  fi
  chapter=${job%%:*}; track=${job##*:}
  edits="--no-edits"; [ $first = 1 ] && [ "${CHECK_EDITS:-1}" = 1 ] && edits=""
  first=0
  echo "=== $chapter ($track, linux)"
  python3 ~/package/tools/live_test.py --chapter "$chapter" --track "$track" $edits \
    --shots "/shots/$chapter" 2>&1 | grep -v "^Screenshots:" | tail -14 | cut -c1-900
  [ "${PIPESTATUS[0]}" = 0 ] || status=1
done
exit $status
