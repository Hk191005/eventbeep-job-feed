"""Read-only HTTP endpoint for the hiring task. Run with python -m jobfeed.api."""

import json
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .feed import load, search

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "jobs.json"


class JobsHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, jobs, **kwargs):
        self.jobs = jobs
        super().__init__(*args, **kwargs)

    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/jobs":
            self.send_json(404, {"error": "Not found"})
            return
        params = parse_qs(request.query)
        jobs = search(
            self.jobs,
            city=params.get("city", [None])[0],
            role_contains=params.get("q", [None])[0],
        )
        self.send_json(200, jobs)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(host="127.0.0.1", port=8000):
    handler = partial(JobsHandler, jobs=load(DATA_PATH))
    return ThreadingHTTPServer((host, port), handler)


if __name__ == "__main__":
    with make_server() as server:
        print("Job feed at http://127.0.0.1:8000/jobs")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
