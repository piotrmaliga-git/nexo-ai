"""Single-user notes service. Run with a loopback port, or 0 for a free port."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sys


class Notes(BaseHTTPRequestHandler):
    notes = []

    def reply(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        if self.path != "/notes":
            return self.send_error(404)
        self.reply(200, self.notes)

    def do_POST(self):
        if self.path != "/notes":
            return self.send_error(404)
        note = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.notes.append(note)
        self.reply(201, note)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", int(sys.argv[1])), Notes) as server:
        print(server.server_port, flush=True)
        server.serve_forever()
