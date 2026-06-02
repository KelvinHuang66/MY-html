from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        message = format % args
        Path("server.log").open("a", encoding="utf-8").write(message + "\n")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), QuietHandler)
    Path("server.log").write_text("Serving http://127.0.0.1:8000/\n", encoding="utf-8")
    server.serve_forever()
