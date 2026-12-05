#!/bin/sh
# Reset demonstration, as a user would run it.
# Generate content, kill the process, restart it, run recall, and show
# the journey state, queue, and owner conversation intact.
set -e
DB="${1:-$HOME/.local/share/persona-content-loop/loop.db}"
echo "Store: $DB"
persona-loop --db "$DB" init
persona-loop --db "$DB" pass
echo "--- items before the kill ---"
persona-loop --db "$DB" recall | grep -E "Queue:"
echo "--- start a talk session, then kill it ---"
( printf 'I am Aries\nKeep going, my star.\n' | persona-loop --db "$DB" talk & echo $! > /tmp/persona-loop-talk.pid )
sleep 2
kill -9 "$(cat /tmp/persona-loop-talk.pid)" 2>/dev/null || true
sleep 1
echo "--- recall after the kill ---"
persona-loop --db "$DB" recall
echo "--- reset test ---"
persona-loop --db "$DB" reset-test
