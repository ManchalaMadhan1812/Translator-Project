from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class PasswordResetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="translator",
            email="translator@example.com",
            password="old-password-123",
        )

    def test_request_sends_reset_link(self):
        response = self.client.post(
            "/api/password-reset/",
            {"email": self.user.email},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["detail"],
            "If an account uses that email, reset instructions have been created.",
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        self.assertIn("/password-reset/confirm/?uid=", mail.outbox[0].body)

    def test_unknown_email_gets_same_response_without_email(self):
        response = self.client.post(
            "/api/password-reset/",
            {"email": "unknown@example.com"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["detail"],
            "If an account uses that email, reset instructions have been created.",
        )
        self.assertEqual(mail.outbox, [])

    def test_browser_reset_page_is_available(self):
        response = self.client.get(reverse("password-reset-page"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reset your password")

    @override_settings(DEBUG=True)
    def test_confirm_changes_password_and_revokes_existing_token(self):
        Token.objects.create(user=self.user)
        reset_response = self.client.post(
            "/api/password-reset/",
            {"email": self.user.email},
            format="json",
        )

        response = self.client.post(
            "/api/password-reset/confirm/",
            {
                "uid": reset_response.data["reset_uid"],
                "token": reset_response.data["reset_token"],
                "new_password": "new-password-456",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("new-password-456"))
        self.assertFalse(Token.objects.filter(user=self.user).exists())