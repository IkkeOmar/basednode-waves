#!/usr/bin/env python3
"""
Lightweight, zero-cookie SMTP relay for BasedNode website contact forms.
Listens on 127.0.0.1:8085 (proxied by Nginx at POST /api/contact).
Stores nothing on disk or database — validates input, applies anti-spam checks,
and delivers straight to omar@basednode.xyz via local Stalwart SMTP (STARTTLS).
"""
import collections
import email.message
import json
import os
import re
import smtplib
import ssl
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = int(os.environ.get("CONTACT_PORT", "8085"))
SMTP_HOST = os.environ.get("MAIL_SMTP_HOST", "mail.basednode.xyz")
SMTP_PORT = int(os.environ.get("MAIL_SMTP_PORT", "587"))
SMTP_USER = os.environ.get("MAIL_SMTP_USER", "booking@basednode.xyz")
SMTP_PASS = os.environ.get("MAIL_SMTP_PASS", "")
TO_ADDR = os.environ.get("CONTACT_TO", "omar@basednode.xyz")
FROM_NAME = os.environ.get("CONTACT_FROM_NAME", "BasedNode Website")

EMAIL_RE = re.compile(r"^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]{2,}$")
RATE_WINDOW_SEC = 900  # 15 minutes
RATE_MAX_REQ = 6
_rate_log = collections.defaultdict(list)


def _clean_header(val: str) -> str:
    return re.sub(r"[\r\n]+", " ", (val or "")).strip()


def _client_ip(headers, fallback: str) -> str:
    for h in ("CF-Connecting-IP", "X-Real-IP", "X-Forwarded-For"):
        v = headers.get(h)
        if v:
            return v.split(",")[0].strip()
    return fallback


def _rate_ok(ip: str) -> bool:
    now = time.time()
    hits = [t for t in _rate_log[ip] if now - t < RATE_WINDOW_SEC]
    _rate_log[ip] = hits
    if len(hits) >= RATE_MAX_REQ:
        return False
    hits.append(now)
    return True


def _send_email(name: str, company: str, sender_email: str, message: str, page: str, lang: str, ip: str):
    if not SMTP_PASS:
        raise RuntimeError("SMTP password not configured")

    msg = email.message.EmailMessage()
    safe_name = _clean_header(name)
    safe_company = _clean_header(company)
    safe_email = _clean_header(sender_email)

    subj_who = f"{safe_name} ({safe_company})" if safe_company else safe_name
    msg["Subject"] = f"[BasedNode] New message from {subj_who}"
    msg["From"] = f"{FROM_NAME} <{SMTP_USER}>"
    msg["To"] = TO_ADDR
    msg["Reply-To"] = f"{safe_name} <{safe_email}>"

    body = (
        f"New inquiry from the BasedNode website ({page or '/'})\n"
        f"{'-' * 52}\n"
        f"Name:     {safe_name}\n"
        f"Company:  {safe_company or '(not provided)'}\n"
        f"Email:    {safe_email}\n"
        f"Language: {lang or 'en'}\n"
        f"{'-' * 52}\n\n"
        f"{message.strip()}\n\n"
        f"{'-' * 52}\n"
        f"Tip: Hit Reply in your mail client to answer {safe_email} directly.\n"
    )
    msg.set_content(body, subtype="plain", charset="utf-8")

    ctx = ssl.create_default_context()
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
        server.ehlo()
        server.starttls(context=ctx)
        server.ehlo()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[contact-api] {self.address_string()} - " + (fmt % args), flush=True)

    def _json(self, code: int, payload: dict):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"ok": True})
            return
        self._json(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        if self.path.rstrip("/") != "/api/contact":
            self._json(404, {"ok": False, "error": "not_found"})
            return

        ip = _client_ip(self.headers, self.client_address[0])
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._json(400, {"ok": False, "error": "bad_request"})
            return

        if length <= 0 or length > 32768:
            self._json(400, {"ok": False, "error": "payload_size"})
            return

        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._json(400, {"ok": False, "error": "invalid_json"})
            return

        if not isinstance(data, dict):
            self._json(400, {"ok": False, "error": "invalid_json"})
            return

        # Honeypot check (silent success for bots)
        if str(data.get("website") or "").strip():
            self._json(200, {"ok": True})
            return

        # Minimum human dwell time check (optional elapsedMs from client)
        elapsed_ms = data.get("elapsedMs")
        if isinstance(elapsed_ms, (int, float)) and elapsed_ms < 800:
            self._json(200, {"ok": True})
            return

        name = str(data.get("name") or "").strip()
        company = str(data.get("company") or "").strip()
        sender_email = str(data.get("email") or "").strip()
        message = str(data.get("message") or "").strip()
        page = str(data.get("page") or "/").strip()[:120]
        lang = str(data.get("lang") or "en").strip()[:16]

        errors = {}
        if len(name) < 1 or len(name) > 120:
            errors["name"] = "required"
        if not EMAIL_RE.match(sender_email) or len(sender_email) > 200:
            errors["email"] = "invalid"
        if len(message) < 3 or len(message) > 6000:
            errors["message"] = "required"

        if errors:
            self._json(422, {"ok": False, "error": "validation", "fields": errors})
            return

        if not _rate_ok(ip):
            self._json(429, {"ok": False, "error": "rate_limited"})
            return

        try:
            _send_email(name, company, sender_email, message, page, lang, ip)
        except Exception as exc:
            print(f"[contact-api] SMTP send failed: {exc}", flush=True)
            self._json(502, {"ok": False, "error": "delivery_failed"})
            return

        print(f"[contact-api] Delivered inquiry from {sender_email} (ip={ip})", flush=True)
        self._json(200, {"ok": True})


if __name__ == "__main__":
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"[contact-api] Listening on http://{HOST}:{PORT}", flush=True)
    srv.serve_forever()
