"""Serve a read-only view of the water-quality Hermes profile on this laptop."""
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re

LOG = Path(os.environ["LOCALAPPDATA"]) / "hermes/profiles/water-quality/logs/agent.log"
PORT = 18554
TURN = re.compile(r"\[([^\]]+)\] agent\.turn_context: conversation turn: .*? model=bae554-water:4b .*? msg=(.*)")


def water_activity():
    try:
        with LOG.open("rb") as log:
            log.seek(max(0, log.seek(0, 2) - 256_000))
            lines = log.read().decode("utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        lines = []
    session = ""
    request = ""
    activity = []
    for line in lines:
        turn = TURN.search(line)
        if turn:
            session, request = turn.groups()
            activity = [(line[11:19], "Hermes received the request")]
        elif session and f"[{session}]" in line:
            if "agent.conversation_loop: API call #" in line:
                event = "Ollama finished a model call"
            elif "agent.tool_executor: tool check_water_quality completed" in line:
                event = "check_water_quality completed"
            elif "agent.conversation_loop: Turn ended:" in line:
                event = "Hermes finished the response"
            elif "agent.tool_executor: Tool " in line and "returned error" in line:
                event = "A tool reported an error"
            else:
                continue
            activity.append((line[11:19], event))
    return request.strip("'"), activity


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/demo") or self.headers.get("Host") not in (
            f"127.0.0.1:{PORT}", f"localhost:{PORT}"
        ):
            self.send_error(404)
            return
        if self.path == "/demo":
            replay = Path(__file__).resolve().parents[1] / "demo" / "replay.html"
            self.send_page(replay.read_bytes())
            return
        request, activity = water_activity()
        rows = "".join(f"<li><time>{time}</time> {event}</li>" for time, event in activity)
        page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="refresh" content="4"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Water quality agent activity</title><style>
body{{font:16px/1.5 system-ui,sans-serif;color:#183832;background:#f7faf8;margin:0;padding:1.4rem;max-width:48rem}}
h1{{font-size:1.5rem}}h2{{font-size:1.05rem;margin-top:1.6rem}} ul{{list-style:none;padding:0}}
li{{padding:.4rem 0;border-bottom:1px solid #d8e2dc}}time{{font:13px monospace;color:#37594e}}
p{{overflow-wrap:anywhere}}small{{color:#48635a}}</style>
<h1>Water quality agent activity</h1><small>Hermes · bae554-water:4b · refreshes every 4 seconds</small>
<h2>Latest request in the profile log</h2><p>{escape(request) if request else "Waiting for a water-quality session."}</p>
<h2>Session activity</h2><ul>{rows}</ul></html>"""
        self.send_page(page.encode("utf-8"))

    def send_page(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", PORT), Preview) as server:
        print(f"Hermes preview: http://127.0.0.1:{PORT}/", flush=True)
        server.serve_forever()
