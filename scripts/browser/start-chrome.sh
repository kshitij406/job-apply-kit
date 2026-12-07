#!/usr/bin/env bash
# Start a separate Chrome that Claude can drive (remote debugging on localhost only).
# It uses its OWN profile folder, so your normal browser, passwords and cookies are untouched.
# Sign in to your email and job portals in this window once; it remembers them.
PORT="${JOBKIT_CDP_PORT:-9222}"
PROFILE="${JOBKIT_CHROME_PROFILE:-$HOME/.jobkit-chrome}"
if curl -s "localhost:$PORT/json/version" >/dev/null 2>&1; then echo "Chrome already running on $PORT"; exit 0; fi
for c in google-chrome google-chrome-stable chromium chromium-browser \
         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
  if command -v "$c" >/dev/null 2>&1 || [ -x "$c" ]; then BIN="$c"; break; fi
done
[ -z "$BIN" ] && { echo "Chrome/Chromium not found. Install it or set the path in this script."; exit 1; }
nohup "$BIN" --remote-debugging-port="$PORT" --remote-debugging-address=127.0.0.1 \
  --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check >/dev/null 2>&1 &
for i in $(seq 1 20); do curl -s "localhost:$PORT/json/version" >/dev/null && { echo "Chrome ready on $PORT (profile $PROFILE)"; exit 0; }; sleep 0.5; done
echo "Chrome did not start on $PORT"; exit 1
