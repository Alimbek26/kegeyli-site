#!/bin/sh
# Installs the Kegeyli storage agent on the Oracle server (Storage page of the portal, sql/145).
# Run on the server:  curl -fsSL https://raw.githubusercontent.com/Alimbek26/kegeyli-site/main/_src/tools/oracle-agent/install.sh -o /tmp/kq-install.sh && sudo sh /tmp/kq-install.sh
# It asks for the key from the portal page (typed, never shown), writes /etc/kq-agent.json (root only)
# and starts a systemd timer that runs the agent every 5 minutes. Run it again to change the key.
set -eu
[ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }
command -v python3 >/dev/null || { echo "python3 is needed"; exit 1; }

SRC=https://raw.githubusercontent.com/Alimbek26/kegeyli-site/main/_src/tools/oracle-agent/kq_agent.py
mkdir -p /opt/kq-agent
curl -fsSL "$SRC" -o /opt/kq-agent/kq_agent.py
chmod 755 /opt/kq-agent/kq_agent.py

printf 'Paste the key from the portal page and press Enter: '
stty -echo 2>/dev/null || true
read KEY
stty echo 2>/dev/null || true
echo
case "$KEY" in kqo_*) ;; *) echo "That does not look like a portal key (it starts with kqo_)"; exit 1;; esac

# services worth watching: the ones that exist on this server
SVCS=""
for s in jurnal-api caddy piima-bot piima-jurnal-bot ollama nginx docker; do
  if systemctl list-unit-files "$s.service" --no-legend 2>/dev/null | grep -q .; then SVCS="$SVCS\"$s\","; fi
done
SVCS="[${SVCS%,}]"

umask 077
printf '{"key": "%s", "services": %s}\n' "$KEY" "$SVCS" > /etc/kq-agent.json
chmod 600 /etc/kq-agent.json

cat > /etc/systemd/system/kq-agent.service <<'EOF'
[Unit]
Description=Kegeyli storage agent (one report)
After=network-online.target
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /opt/kq-agent/kq_agent.py
EOF
cat > /etc/systemd/system/kq-agent.timer <<'EOF'
[Unit]
Description=Kegeyli storage agent every 5 minutes
[Timer]
OnBootSec=1min
OnUnitActiveSec=5min
[Install]
WantedBy=timers.target
EOF
systemctl daemon-reload
systemctl enable --now kq-agent.timer
systemctl start kq-agent.service || true
echo "Done. Watching services: $SVCS"
echo "Check: systemctl status kq-agent.timer   ·   last report: journalctl -u kq-agent -n 5"
