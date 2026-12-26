"""Read-only local ASGI packaging smoke. Never invoke simulation or run endpoints."""
import asyncio
import unittest
from pathlib import Path

from api.index import app as hosted_app
from server import app as local_app


async def get(app, path):
    messages = []
    sent_request = False

    async def receive():
        nonlocal sent_request
        if not sent_request:
            sent_request = True
            return {"type": "http.request", "body": b"", "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    await app(
        {
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
            "http_version": "1.1", "method": "GET", "scheme": "http",
            "path": path, "raw_path": path.encode("ascii"), "query_string": b"",
            "root_path": "", "headers": [(b"host", b"test.local")],
            "server": ("test.local", 80), "client": ("127.0.0.1", 1),
        },
        receive, send,
    )
    starts = [message for message in messages if message["type"] == "http.response.start"]
    if len(starts) != 1:
        raise AssertionError("expected one response start")
    body = b"".join(message.get("body", b"") for message in messages
                    if message["type"] == "http.response.body")
    return starts[0]["status"], dict(starts[0]["headers"]), body


class DashboardPackagingTests(unittest.TestCase):
    def assert_index(self, app):
        status, headers, body = asyncio.run(get(app, "/"))
        self.assertEqual(status, 200)
        self.assertTrue(headers[b"content-type"].startswith(b"text/html"))
        self.assertEqual(body, Path("public/index.html").read_bytes())

    def test_local_dashboard_root(self):
        self.assert_index(local_app)

    def test_hosted_app_root_in_process(self):
        self.assert_index(hosted_app)

    def test_health(self):
        status, headers, _ = asyncio.run(get(local_app, "/api/health"))
        self.assertEqual(status, 200)
        self.assertTrue(headers[b"content-type"].startswith(b"application/json"))

    def test_local_static_image(self):
        status, headers, body = asyncio.run(get(local_app, "/images/system_architecture.png"))
        self.assertEqual(status, 200)
        self.assertEqual(headers[b"content-type"], b"image/png")
        self.assertEqual(body, Path("public/images/system_architecture.png").read_bytes())


if __name__ == "__main__":
    unittest.main()
