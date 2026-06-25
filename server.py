from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

OPERATIONS = {
    "add":      ("addition",       lambda a, b: a + b),
    "subtract": ("subtraction",    lambda a, b: a - b),
    "multiply": ("multiplication", lambda a, b: a * b),
}

class CalcHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path.lstrip("/")

        if route not in OPERATIONS:
            self._respond(404, {"error": f"Unknown route '/{route}'"})
            return

        params = parse_qs(parsed.query)
        try:
            a = float(params["a"][0])
            b = float(params["b"][0])
        except (KeyError, ValueError, IndexError):
            self._respond(400, {"error": "Query params 'a' and 'b' must be numbers"})
            return

        label, op = OPERATIONS[route]
        self._respond(200, {"a": a, "b": b, "operation": label, "result": op(a, b)})

    def _respond(self, code, body):
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(payload))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}")


if __name__ == "__main__":
    server = HTTPServer(("localhost", 5000), CalcHandler)
    print("Listening on http://localhost:5000")
    server.serve_forever()
