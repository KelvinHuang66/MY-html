from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent
URL_FILE = ROOT / "public_url.txt"
LOG_FILE = ROOT / "serveo-daemon.log"


def wait_for_public_url(timeout: float) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if URL_FILE.exists():
            public_url = URL_FILE.read_text(encoding="utf-8").strip()
            if public_url.startswith("https://"):
                return public_url
        time.sleep(1)
    raise RuntimeError("Timed out waiting for serveo daemon to write public_url.txt")


def wait_for_url(url: str, timeout: float) -> bytes:
    deadline = time.time() + timeout
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                body = response.read()
                if response.status == 200 and b"AI" in body:
                    return body
        except Exception as exc:  # noqa: BLE001
            last_error = exc
        time.sleep(1)
    raise RuntimeError(f"Timed out verifying {url}: {last_error}")


def main() -> int:
    URL_FILE.unlink(missing_ok=True)
    LOG_FILE.unlink(missing_ok=True)
    creationflags = 0x00000008 | 0x00000200
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "serveo_daemon.py")],
        cwd=ROOT,
        creationflags=creationflags,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Serveo daemon PID: {proc.pid}")
    try:
        public_url = wait_for_public_url(75)
        body = wait_for_url(public_url, 30)
        print(f"Public URL ready: {public_url} ({len(body)} bytes)")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(str(exc), file=sys.stderr)
        if LOG_FILE.exists():
            print("--- serveo daemon log tail ---", file=sys.stderr)
            print("\n".join(LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()[-100:]), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
