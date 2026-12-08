#!/usr/bin/env bash
# Keep a filtered log of the Sendspin bridge (an ESPHome device) on the HA host, to explain audio
# dropouts ('Source timestamp jumped' in MA) afterwards.
#
#   scripts/bridge-log.sh [--yaml sendspin-lenco-usb.yaml]   start (or restart) the capture
#   scripts/bridge-log.sh --status                             is it running, last lines
#   scripts/bridge-log.sh --fetch [--since 2026-12-08]         copy the log to ./debug-recordings/bridge-log/
#   scripts/bridge-log.sh --stop                               stop it
#
# Runs scripts/bridge_log_capture.py inside the ESPHome add-on container (`esphome logs --device
# OTA` in a reconnecting loop; log in the add-on's /data/bridge-log/, 5 MB + one old file). An
# ESPHome add-on restart or update stops it; start it again. Start it while no music plays: the
# first connect validates the device's config (a few seconds of CPU on the host).

source "$(dirname "$0")/_common.sh"

ACTION=start YAML="sendspin-lenco-usb.yaml" SINCE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --yaml) shift; YAML="${1:-}" ;;
    --status) ACTION=status ;;
    --fetch) ACTION=fetch ;;
    --since) shift; SINCE="${1:-}" ;;
    --stop) ACTION=stop ;;
    -h | --help) sed -n '2,13p' "$0"; exit 0 ;;
    *) die "unknown option: $1" ;;
  esac
  shift
done
[[ "$YAML" =~ ^[A-Za-z0-9._-]+\.yaml$ ]] || die "--yaml needs a file name like device.yaml"

ESPHOME="$(remote "$DOCKER ps --format '{{.Names}}'" | grep -m1 -E '_esphome$' || true)"
[[ -n "$ESPHOME" ]] || die "no ESPHome add-on container found"
LOG="/data/bridge-log/${YAML%.yaml}.log"
PIDFILE="/data/bridge-log/capture.pid"
# The add-on container has no ps: the capture writes its pid, and /proc tells whether it still runs.
running() {
  remote "$DOCKER exec '$ESPHOME' sh -c 'p=\$(cat $PIDFILE 2>/dev/null) && [ -d /proc/\$p ] && echo \$p'" || true
}
stop_it() {
  local pid
  pid="$(running)"
  if [[ -n "$pid" ]]; then remote "$DOCKER exec '$ESPHOME' kill $pid" || true; fi
}

case "$ACTION" in
  start)
    stop_it
    remote "$DOCKER exec -i '$ESPHOME' sh -c 'mkdir -p /data/bridge-log && cat > /data/bridge-log/bridge_log_capture.py'" \
      <"$REPO_ROOT/scripts/bridge_log_capture.py"
    remote "$DOCKER exec -d '$ESPHOME' python3 /data/bridge-log/bridge_log_capture.py '$YAML'"
    log "Capturing the log of $YAML in $ESPHOME:$LOG"
    ;;
  status)
    if [[ -n "$(running)" ]]; then log "running in $ESPHOME"; else warn "not running"; fi
    remote "$DOCKER exec '$ESPHOME' sh -c 'ls -la /data/bridge-log/ 2>/dev/null; tail -n 15 $LOG 2>/dev/null'"
    ;;
  fetch)
    dest="$REPO_ROOT/debug-recordings/bridge-log"
    mkdir -p "$dest"
    remote "$DOCKER exec '$ESPHOME' sh -c 'cat $LOG.1 $LOG 2>/dev/null'" \
      | { if [[ -n "$SINCE" ]]; then awk -v s="$SINCE" '$1 >= s'; else cat; fi; } \
      >"$dest/${YAML%.yaml}-$(date +%Y%m%d-%H%M%S).log"
    log "Saved to $dest"
    ;;
  stop)
    stop_it
    log "Stopped"
    ;;
esac
