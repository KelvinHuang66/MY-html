from __future__ import annotations

import re
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SSH = Path(r"C:\Windows\System32\OpenSSH\ssh.exe")
PORT = 8011
LOCAL_URL = f"http://127.0.0.1:{PORT}/"
URL_FILE = ROOT / "public_url.txt"
LOG_FILE = ROOT / "serveo-daemon.log"
PUBLIC_URL_RE = re.compile(r"https://[^\s\]\)\x1b]+")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def log(message: str) -> None:
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")


def wait_for_local() -> None:
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(LOCAL_URL, timeout=3) as response:
                body = response.read()
                if response.status == 200 and b"AI" in body:
                    log(f"Local URL ready: {LOCAL_URL} ({len(body)} bytes)")
                    return
        except Exception as exc:  # noqa: BLE001
            last_error = exc
        time.sleep(0.5)
    raise RuntimeError(f"Local server did not become ready: {last_error}")


def main() -> int:
    LOG_FILE.write_text("", encoding="utf-8")
    URL_FILE.unlink(missing_ok=True)

    subprocess.run([sys.executable, str(ROOT / "src" / "generate_site.py")], cwd=ROOT, check=True)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    wait_for_local()

    command = [
        str(SSH),
        "-o",
        "StrictHostKeyChecking=no",
        "-o",
        "ServerAliveInterval=30",
        "-R",
        f"80:127.0.0.1:{PORT}",
        "serveo.net",
    ]
    proc = subprocess.Popen(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            log(line)
            match = PUBLIC_URL_RE.search(line)
            if match:
                public_url = match.group(0).rstrip(".")
                if "twitter.com" in public_url or "ssh.com" in public_url or "admin.localhost" in public_url:
                    continue
                URL_FILE.write_text(public_url, encoding="utf-8")
                log(f"Public URL ready: {public_url}")
        return proc.wait()
    finally:
        server.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
