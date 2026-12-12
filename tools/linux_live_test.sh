#!/bin/bash
# Play chapters in Sublime Text for Linux, in Docker, with real key presses.
#
#   tools/linux_live_test.sh [CHAPTER:TRACK ...]     (default: every chapter)
#   SHOTS=/some/folder tools/linux_live_test.sh lines:python
#
# Needs Docker. Nothing on your own desktop is touched: Sublime Text runs in
# an X server inside the container. Screenshots go to $SHOTS (default: a
# temporary folder, printed at the end).
set -eu
cd "$(dirname "$0")/.."
SHOTS=${SHOTS:-$(mktemp -d)}
if [ $# = 0 ]; then
  set -- lines:python words:web tidy:ops selections:mix cursors:python find:web \
         goto:ops panes:mix folding:python power:web
fi
docker build -q -t sublime-tutor-linux tools/linux >/dev/null
if [ "${INSTALL:-}" = 1 ]; then
  # Play what Package Control installs: the archive, as a zipped package.
  # git stash create covers changes not committed yet
  tree=$(git stash create || true)
  git archive --format=zip -o "$SHOTS/Sublime Tutor.sublime-package" "${tree:-HEAD}"
fi
PROBE_MOUNT=()
[ -n "${PROBE:-}" ] && PROBE_MOUNT=(-v "$PROBE:/probe:ro")
# The container has no browser: one that writes the URL it is given to the
# screenshots folder lets a test check Report a problem
docker run --rm -e FORGIVING="${FORGIVING:-}" -e INSTALL="${INSTALL:-}" \
  -e "BROWSER=python3 -c 'import sys; open(\"/shots/opened.txt\", \"a\").write(sys.argv[1])' %s" \
  -v "$PWD:/package:ro" -v "$SHOTS:/shots" ${PROBE_MOUNT[@]+"${PROBE_MOUNT[@]}"} \
  sublime-tutor-linux "$@"
status=$?
echo "Screenshots: $SHOTS"
exit $status
