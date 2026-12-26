"""Offline check of the preview gate: `uv run python test_preview.py`.

A local server plays the preview service; nothing is sent to Telegram.
"""

import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace as NS

os.environ["TG_BOT_TOKEN"] = "1:dummy"
os.environ["DATA_DIR"] = tempfile.mkdtemp()
os.environ["DELETE_ORIGINAL"] = "1"

import main


def og(tag: str) -> bytes:
    return f"<html><head>{tag}</head></html>".encode()


# path: (status, headers, body)
HTML = {"Content-Type": "text/html; charset=utf-8"}
PAGES = {
    "/video": (200, {"Content-Type": "video/mp4"}, b"x"),
    "/image": (200, {"Content-Type": "image/jpeg"}, b"x"),
    "/redirect": (302, {"Location": "/video"}, b""),
    "/card": (200, HTML, og('<meta property="og:video" content="/video?a=1&amp;b=2"/>')),
    "/card-reversed": (200, HTML, og('<meta content="/video" property="og:video">')),
    "/card-dead-video": (200, HTML, og('<meta property="og:video" content="/404"/>')),
    "/card-loop": (200, HTML, og('<meta property="og:video" content="/card-loop"/>')),
    "/card-image": (200, HTML, og('<meta property="og:image" content="/image"/>')),
    "/card-dead-image": (200, HTML, og('<meta property="og:image" content="/404"/>')),
    "/card-placeholder": (200, HTML, og('<meta property="og:image" content="/og-default.png"/>')),
    "/og-default.png": (200, {"Content-Type": "image/png"}, b"x"),
    "/home": (200, HTML, og("<title>Download reels</title>")),
    "/landing": (302, {"Location": "/home"}, b""),
    "/redirect-loop": (302, {"Location": "/redirect-loop"}, b""),
    "/json": (200, {"Content-Type": "application/json"}, b"{}"),
    "/broken-image": (504, {"Content-Type": "image/png"}, b"x"),
    "/404": (404, HTML, b""),
}
LOADS = {"/video", "/image", "/redirect", "/card", "/card-reversed", "/card-image", "/og-default.png"}


class Service(BaseHTTPRequestHandler):
    def do_GET(self):
        status, headers, body = PAGES[self.path.split("?")[0]]
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Service)
threading.Thread(target=server.serve_forever, daemon=True).start()
host = f"127.0.0.1:{server.server_port}"

for path in PAGES:
    assert main.preview_loads(f"http://{host}{path}") == (path in LOADS), path
assert not main.preview_loads("http://127.0.0.1:1/refused")

# A page of the original site is the service giving up, whatever tags it has.
main.DEFAULT_DOMAINS["127.0.0.1"] = "original site"
assert not main.preview_loads(f"http://{host}/card")
del main.DEFAULT_DOMAINS["127.0.0.1"]

calls = []
main.bot.send_message = lambda **kw: calls.append("send")
main.bot.delete_message = lambda **kw: calls.append("delete")
main.DOMAINS["tiktok.com"] = host
main.FALLBACK_DOMAINS.clear()


def handle(text):
    calls.clear()
    user = NS(id=1, first_name="A", last_name=None)
    chat = NS(id=1, type="group")
    main.replace_links(NS(text=text, chat=chat, from_user=user, message_id=7))
    return calls


assert handle("look http://vm.tiktok.com/video") == ["send", "delete"]
assert handle("look http://vm.tiktok.com/landing") == []

# Fallbacks are asked in order, each only when the ones before it have no media.
main.DOMAINS["instagram.com"] = "first.example"
main.FALLBACK_DOMAINS["instagram.com"] = ["second.example", "first.example", "third.example"]
main.bot.send_message = lambda **kw: calls.append(kw["text"].split('"')[1])
for alive, expected in (
    ("first", ["ask first", "http://first.example/p/1", "delete"]),
    ("second", ["ask first", "ask second", "http://second.example/p/1", "delete"]),
    ("third", ["ask first", "ask second", "ask third", "http://third.example/p/1", "delete"]),
    ("none", ["ask first", "ask second", "ask third"]),
):
    main.preview_loads = lambda url, alive=alive: (
        calls.append("ask " + url.split("/")[2].split(".")[0]) or alive in url
    )
    assert handle("http://instagram.com/p/1") == expected, (alive, calls)

# User text, links and names reach Telegram as valid HTML.
main.preview_loads = lambda url: True
sent = []
main.bot.send_message = lambda **kw: sent.append(kw["text"])
main.replace_links(
    NS(
        text='i <3 <b> & "you" http://instagram.com/p/1?a="><b>&b=2',
        chat=NS(id=1, type="group"),
        from_user=NS(id=1, first_name="<Bob>", last_name="&Co"),
        message_id=7,
    )
)
assert "i &lt;3 &lt;b&gt; &amp; &quot;you&quot;" in sent[0], sent
assert 'href="http://first.example/p/1?a=&quot;&gt;&lt;b&gt;&amp;b=2"' in sent[0], sent
assert "&lt;Bob&gt; &amp;Co" in sent[0], sent
assert sent[0].count("<") == sent[0].count("<a ") + sent[0].count("</a>"), sent

# No request at all: links that would point it at another host, and home pages.
main.preview_loads = lambda url: calls.append(url) or True
for text in (
    "tiktok.com@169.254.169.254/x",
    "https://tiktok.com.evil.host/x",
    "tiktok.com:80@evil.host/x",
    "https://www.instagram.com/",
    "https://www.instagram.com/?igsh=1",
    "instagram.com",
):
    assert handle(text) == [], text

print("ok")
