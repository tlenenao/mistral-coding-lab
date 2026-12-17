#!/bin/sh
set -eu

mkdir -p /data/workspace /data/state /data/logs /data/reports /data/vibe
if [ ! -f /data/state/initialized ]; then
  cp -n /opt/lab/templates/MISSION.md /data/workspace/MISSION.md 2>/dev/null || true
  cp -n /opt/lab/templates/AGENTS.md /data/workspace/AGENTS.md 2>/dev/null || true
  touch /data/state/initialized
fi

python /opt/lab/configure_vibe.py
exec /opt/lab/bin/lab "$@"
