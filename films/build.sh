#!/bin/sh
# Draw every film again, then check them all.  sh films/build.sh
cd "$(dirname "$0")/.." || exit 1
for f in films/*.py; do python3 skills/followshot/scripts/followshot.py "$f" --quiet & done; wait
python3 skills/followshot/scripts/check.py docs/films/*.svg docs/hero*.svg --no-sheet
