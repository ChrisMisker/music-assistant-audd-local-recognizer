"""
Keep a filtered log of an ESPHome device on the HA host (runs in the ESPHome add-on container).

    docker exec -d <esphome container> python3 /data/bridge-log/bridge_log_capture.py <device yaml>

Streams `esphome logs <yaml> --device OTA`, keeps only the lines that help explain audio dropouts
of a Sendspin source (Wi-Fi, roaming, sendspin, capture buffer, slow components, signal), adds the
host time, and writes them to /data/bridge-log/<device>.log (rotated at 5 MB, one old file kept).
Reconnects after 10 s whenever the stream ends (device reboot, Wi-Fi loss). Read-only towards the
device: it only receives the log lines the device sends anyway. Its pid is in capture.pid; SIGTERM
stops it and the esphome process. Started and stopped by scripts/bridge-log.sh.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import TextIO

OUT_DIR = Path("/data/bridge-log")
ESPHOME = "/usr/local/bin/esphome"
MAX_BYTES = 5 * 1024 * 1024
KEEP = re.compile(
    r"sendspin|capture|buffer|wifi|roam|rssi|signal|bssid|disconnect|reconnect|took a long time"
    r"|\[W\]|\[E\]|reboot|reset reason",
    re.IGNORECASE,
)
ANSI = re.compile(r"\x1b\[[0-9;]*m")
child: subprocess.Popen[str] | None = None


def _now() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def _open(log: Path) -> TextIO:
    if log.exists() and log.stat().st_size > MAX_BYTES:
        log.replace(log.with_suffix(".log.1"))
    return log.open("a", buffering=1)


def _stop(_signum: int, _frame: object) -> None:
    if child is not None and child.poll() is None:
        child.terminate()
    sys.exit(0)


def main() -> None:
    """Capture until stopped."""
    global child
    yaml = sys.argv[1]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "capture.pid").write_text(str(os.getpid()))
    signal.signal(signal.SIGTERM, _stop)
    log = OUT_DIR / (Path(yaml).stem + ".log")
    while True:
        out = _open(log)
        out.write(f"{_now()} capture: connecting\n")
        with subprocess.Popen(  # noqa: S603 (fixed command, yaml name checked by bridge-log.sh)
            [ESPHOME, "logs", yaml, "--device", "OTA"],
            cwd="/config/esphome",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        ) as child:
            assert child.stdout is not None
            for raw in child.stdout:
                line = ANSI.sub("", raw.rstrip())
                if KEEP.search(line):
                    out.write(f"{_now()} {line}\n")
                    if out.tell() > MAX_BYTES:
                        out.close()
                        out = _open(log)
        out.write(f"{_now()} capture: ended ({child.returncode})\n")
        out.close()
        time.sleep(10)


if __name__ == "__main__":
    main()
