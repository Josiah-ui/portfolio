import os
import re
import smtplib
import ssl
from email.message import EmailMessage

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
CORS(app, origins=[os.getenv("SITE_ORIGIN", "*")])


class MailConfigurationError(ValueError):
    pass


def mail_settings():
    host = os.getenv("SMTP_HOST", "").strip()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("MAIL_FROM", username).strip()
    recipient = os.getenv("CONTACT_EMAIL", "josiahubabughike@gmail.com").strip()
    security = os.getenv("SMTP_SECURITY", "starttls").strip().lower()

    missing = [
        key
        for key, value in (
            ("SMTP_HOST", host),
            ("SMTP_USERNAME", username),
            ("SMTP_PASSWORD", password),
            ("MAIL_FROM", sender),
        )
        if not value
    ]
    if missing:
        raise MailConfigurationError(
            "Missing required email settings: " + ", ".join(missing)
        )

    try:
        port = int(os.getenv("SMTP_PORT", "587"))
    except ValueError as exc:
        raise MailConfigurationError("SMTP_PORT must be a valid port number.") from exc
    if not 1 <= port <= 65535:
        raise MailConfigurationError("SMTP_PORT must be between 1 and 65535.")
    if security not in ("starttls", "ssl"):
        raise MailConfigurationError("SMTP_SECURITY must be 'starttls' or 'ssl'.")

    email_pattern = r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+"
    if not re.fullmatch(email_pattern, sender) or not re.fullmatch(
        email_pattern, recipient
    ):
        raise MailConfigurationError(
            "MAIL_FROM and CONTACT_EMAIL must be valid email addresses."
        )

    return {
        "host": host,
        "port": port,
        "username": username,
        "password": password,
        "sender": sender,
        "recipient": recipient,
        "security": security,
    }


def send_contact_email(settings, name, sender_email, body):
    message = EmailMessage()
    message["From"] = settings["sender"]
    message["To"] = settings["recipient"]
    message["Reply-To"] = sender_email
    message["Subject"] = "New portfolio contact form message"
    message.set_content(
        f"Name: {name}\n"
        f"Email: {sender_email}\n\n"
        f"Message:\n{body}"
    )

    context = ssl.create_default_context()
    if settings["security"] == "ssl":
        with smtplib.SMTP_SSL(
            settings["host"],
            settings["port"],
            timeout=15,
            context=context,
        ) as server:
            server.login(settings["username"], settings["password"])
            server.send_message(message)
    else:
        with smtplib.SMTP(
            settings["host"],
            settings["port"],
            timeout=15,
        ) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(settings["username"], settings["password"])
            server.send_message(message)


@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.post("/api/contact")
def contact():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="A JSON object is required."), 400

    name = data.get("name")
    sender_email = data.get("email")
    body = data.get("message")
    if not all(isinstance(value, str) for value in (name, sender_email, body)):
        return jsonify(error="Name, email and message are required."), 400

    name = name.strip()
    sender_email = sender_email.strip()
    body = body.strip()
    email_pattern = r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+"
    if (
        not name
        or len(name) > 100
        or not re.fullmatch(email_pattern, sender_email)
        or len(sender_email) > 150
        or not body
        or len(body) > 2000
    ):
        return jsonify(error="Name, valid email and message are required."), 400

    try:
        settings = mail_settings()
    except MailConfigurationError as exc:
        app.logger.error("Contact email is not configured: %s", exc)
        return jsonify(error="Contact email is not configured on the server yet."), 503

    try:
        send_contact_email(settings, name, sender_email, body)
    except (smtplib.SMTPException, OSError, ssl.SSLError):
        app.logger.exception("Contact email delivery failed.")
        return jsonify(
            error="Email delivery failed. Please try again later or contact me directly."
        ), 502

    return jsonify(ok=True), 201


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "").lower() == "true")
