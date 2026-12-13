import os
import re
import time
import threading
import html
import resend
import logging
from collections import defaultdict
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = Flask(__name__)

# ---------- Config ----------
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "").strip()
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL", "").strip()

RESEND_FROM_EMAIL = os.getenv(
    "RESEND_FROM_EMAIL",
    "onboarding@resend.dev"
).strip()
ALLOWED_ORIGINS = [
    o.strip().rstrip("/")
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,https://avins.netlify.app"
    ).split(",")
    if o.strip()
]
PORT = int(os.getenv("PORT", 5000))
resend.api_key = RESEND_API_KEY

MAX_NAME = 100
MAX_EMAIL = 254
MAX_MESSAGE = 5000

# ---------- CORS ----------
CORS(
    app,
    resources={r"/*": {"origins": ALLOWED_ORIGINS}},
    supports_credentials=True,
    methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

# ---------- Simple in-memory rate limiter (per IP) ----------
RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW = 600
_hits = defaultdict(list)
_lock = threading.Lock()


def is_rate_limited(ip: str) -> bool:
    now = time.time()
    with _lock:
        _hits[ip] = [t for t in _hits[ip] if now - t < RATE_LIMIT_WINDOW]
        if len(_hits[ip]) >= RATE_LIMIT_MAX:
            return True
        _hits[ip].append(now)
        return False


def get_client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


# ---------- Helpers ----------
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_single_line(value: str) -> str:
    return re.sub(r"[\r\n]+", " ", value).strip()


def send_email(name: str, sender_email: str, message: str) -> None:
    if not RESEND_API_KEY:
        raise RuntimeError("RESEND_API_KEY is not configured.")

    safe_name = html.escape(name)
    safe_email = html.escape(sender_email)
    safe_message = html.escape(message)

    params = {
        "from": f"Portfolio Contact <{RESEND_FROM_EMAIL}>",
        "to": [RECEIVER_EMAIL],
        "reply_to": sender_email,
        "subject": f"Portfolio Contact: New message from {name}",
        "html": f"""
            <h2>New Portfolio Contact Message</h2>
            <p>You received a new message from your portfolio website.</p>
            <p><strong>Name:</strong> {safe_name}</p>
            <p><strong>Email:</strong> {safe_email}</p>
            <hr>
            <p><strong>Message:</strong></p>
            <pre style="white-space: pre-wrap;">{safe_message}</pre>
            <hr>
        """,
    }

    app.logger.info("Sending email through Resend API...")

    response = resend.Emails.send(params)

    app.logger.info("Resend API accepted the email request: %s", response)


@app.before_request
def log_request():
    app.logger.info("%s %s from %s", request.method, request.path, get_client_ip())


# ---------- Routes ----------
@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "service": "portfolio-backend"}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/send-message", methods=["POST"])
def send_message():
    if not RESEND_API_KEY or not RECEIVER_EMAIL:
        app.logger.error("Resend configuration is missing.")
        return jsonify({
            "success": False,
            "error": "Server email is not configured."
        }), 500

    if is_rate_limited(get_client_ip()):
        return jsonify({"success": False, "error": "Too many requests. Please try again later."}), 429

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Invalid JSON body."}), 400

    name = clean_single_line(str(data.get("name", "")))
    email = clean_single_line(str(data.get("email", "")))
    message = str(data.get("message", "")).strip()

    if not name or not email or not message:
        return jsonify({"success": False, "error": "Name, email and message are required."}), 400

    if len(name) > MAX_NAME:
        return jsonify({"success": False, "error": "Name is too long."}), 400

    if len(email) > MAX_EMAIL or not EMAIL_REGEX.match(email):
        return jsonify({"success": False, "error": "Invalid email address."}), 400

    if len(message) > MAX_MESSAGE:
        return jsonify({"success": False, "error": "Message is too long."}), 400

    try:
        send_email(name, email, message)

    except Exception:
        app.logger.exception("Failed to send email through Resend.")
        return jsonify({
            "success": False,
            "error": "Failed to send message."
        }), 500

    app.logger.info("Email sent to %s", RECEIVER_EMAIL)
    return jsonify({"success": True, "message": "Message sent successfully."}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)