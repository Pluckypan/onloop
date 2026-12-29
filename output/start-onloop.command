#!/bin/bash
# Opens the ON LOOP practice studio on a local trusted origin.
# Web MIDI works reliably on http://127.0.0.1 (not always from file://).
cd "$(dirname "$0")" || exit 1
PORT=8765
while lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; do
  PORT=$((PORT + 1))
done
URL="http://127.0.0.1:${PORT}/index.html"
( sleep 0.7
  if [ -d "/Applications/Microsoft Edge.app" ]; then
    open -a "Microsoft Edge" "$URL"
  elif [ -d "/Applications/Google Chrome.app" ]; then
    open -a "Google Chrome" "$URL"
  else
    open "$URL"
  fi ) &
exec python3 -m http.server "$PORT" --bind 127.0.0.1
