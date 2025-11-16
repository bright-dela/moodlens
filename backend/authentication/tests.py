import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from authentication.tokens import token_manager

User = get_user_model()


class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.test_email = "test@example.com"

    def test_request_magic_link(self):
        response = self.client.post(
            "/auth/request_magic_link", {"email": self.test_email}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("message", response.data)

    def test_request_magic_link_invalid_email(self):
        response = self.client.post(
            "/auth/request_magic_link", {"email": "invalid-email"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_magic_link_invalid_token(self):
        response = self.client.post(
            "/auth/verify_magic_link", {"token": "invalid-token"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_request_otp(self):
        response = self.client.post("/auth/request_otp", {"email": self.test_email})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_verify_otp_invalid(self):
        response = self.client.post(
            "/auth/verify_otp", {"email": self.test_email, "otp": "000000"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_creation(self):
        user = User.objects.create_user(email=self.test_email, display_name="Test User")
        self.assertEqual(user.email, self.test_email)
        self.assertEqual(user.display_name, "Test User")

    def test_token_generation(self):
        token = token_manager.generate_magic_link_token(self.test_email)
        self.assertIsNotNone(token)
        self.assertGreater(len(token), 0)

    def test_otp_generation(self):
        otp = token_manager.generate_otp(self.test_email)
        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit())
