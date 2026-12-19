#!/bin/sh
# Starts qb_bridge.py by itself at every login on a Mac and restarts it if it stops. Run once, from the folder that holds qb_bridge.py:
#   sh install-mac.sh            (install or update)
#   sh install-mac.sh remove     (stop and remove)
# It also asks Ollama to work on 1 question at a time (OLLAMA_NUM_PARALLEL=1) after every login: quit and reopen Ollama once after installing.
# (3 at once on a 16 GB Mac filled the memory: each answer took 3-15 minutes and many ran out of tokens; see CHANGELOG 2026-12-19 (33).)
set -e
DIR=$(cd "$(dirname "$0")" && pwd)
LA="$HOME/Library/LaunchAgents"; B="$LA/uz.kegeyliqm.aibridge.plist"; E="$LA/uz.kegeyliqm.ollamaenv.plist"
PY=$(command -v python3)
launchctl unload "$B" 2>/dev/null || true; launchctl unload "$E" 2>/dev/null || true
if [ "$1" = "remove" ]; then rm -f "$B" "$E"; launchctl unsetenv OLLAMA_NUM_PARALLEL; echo "Removed. The bridge no longer starts by itself."; exit 0; fi
[ -f "$DIR/bridge_config.json" ] && grep -q '"token"' "$DIR/bridge_config.json" || { echo "First run:  python3 qb_bridge.py --setup CODE  (code from the portal)"; exit 1; }
mkdir -p "$LA"
cat > "$B" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>uz.kegeyliqm.aibridge</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$DIR/qb_bridge.py</string></array>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>StandardOutPath</key><string>/dev/null</string>
  <key>StandardErrorPath</key><string>$DIR/bridge-errors.log</string>
</dict></plist>
EOF
cat > "$E" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>uz.kegeyliqm.ollamaenv</string>
  <key>ProgramArguments</key><array><string>/bin/launchctl</string><string>setenv</string><string>OLLAMA_NUM_PARALLEL</string><string>1</string></array>
  <key>RunAtLoad</key><true/>
</dict></plist>
EOF
launchctl load "$E"; launchctl load "$B"
echo "Installed. The bridge runs now and after every login. Log: $DIR/bridge.log"
launchctl setenv OLLAMA_NUM_PARALLEL 1
echo "Quit Ollama (menu bar) and open it again once, so it works on 1 question at a time."
echo "Stop for good:  sh install-mac.sh remove      Pause: in the portal (Question bank -> AI check)."
