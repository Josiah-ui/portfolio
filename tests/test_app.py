import os
import smtplib
import unittest
from unittest.mock import MagicMock, patch

import app


MAIL_ENV = {
    "SMTP_HOST": "smtp.example.com",
    "SMTP_PORT": "587",
    "SMTP_SECURITY": "starttls",
    "SMTP_USERNAME": "sender@example.com",
    "SMTP_PASSWORD": "test-password",
    "MAIL_FROM": "sender@example.com",
    "CONTACT_EMAIL": "josiahubabughike@gmail.com",
}


class ContactEndpointTests(unittest.TestCase):
    def setUp(self):
        app.app.config["TESTING"] = True
        self.client = app.app.test_client()

    def test_sends_email_for_valid_submission(self):
        with (
            patch.dict(os.environ, MAIL_ENV),
            patch("app.send_contact_email") as send_email,
        ):
            response = self.client.post(
                "/api/contact",
                json={
                    "name": "Ada",
                    "email": "ada@example.com",
                    "message": "Hello",
                },
            )

        self.assertEqual(response.status_code, 201)
        send_email.assert_called_once()

    def test_missing_email_configuration_returns_service_unavailable(self):
        with patch.dict(os.environ, {}, clear=True):
            response = self.client.post(
                "/api/contact",
                json={
                    "name": "Ada",
                    "email": "ada@example.com",
                    "message": "Hello",
                },
            )

        self.assertEqual(response.status_code, 503)

    def test_invalid_submission_is_rejected_without_sending(self):
        with (
            patch.dict(os.environ, MAIL_ENV),
            patch("app.send_contact_email") as send_email,
        ):
            response = self.client.post(
                "/api/contact",
                json={
                    "name": "Ada",
                    "email": "not-an-email",
                    "message": "Hello",
                },
            )

        self.assertEqual(response.status_code, 400)
        send_email.assert_not_called()

    def test_email_failure_is_reported_without_archiving(self):
        with (
            patch.dict(os.environ, MAIL_ENV),
            patch("app.send_contact_email", side_effect=smtplib.SMTPException),
        ):
            response = self.client.post(
                "/api/contact",
                json={
                    "name": "Ada",
                    "email": "ada@example.com",
                    "message": "Hello",
                },
            )

        self.assertEqual(response.status_code, 502)

    def test_health_endpoint_is_ready(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})


class SendContactEmailTests(unittest.TestCase):
    def test_uses_starttls_and_sets_reply_to(self):
        smtp = MagicMock()
        smtp_context = MagicMock()
        smtp_context.__enter__.return_value = smtp
        settings = {
            "host": "smtp.example.com",
            "port": 587,
            "username": "sender@example.com",
            "password": "test-password",
            "sender": "sender@example.com",
            "recipient": "josiahubabughike@gmail.com",
            "security": "starttls",
        }

        with patch("app.smtplib.SMTP", return_value=smtp_context):
            app.send_contact_email(
                settings,
                "Ada",
                "ada@example.com",
                "Hello Josiah",
            )

        smtp.starttls.assert_called_once()
        message = smtp.send_message.call_args.args[0]
        self.assertEqual(message["To"], "josiahubabughike@gmail.com")
        self.assertEqual(message["Reply-To"], "ada@example.com")
        self.assertIn("Hello Josiah", message.get_content())


if __name__ == "__main__":
    unittest.main()
