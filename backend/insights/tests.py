import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework import status
from moods.models import MoodCheckIn
from insights.services import InsightsService

User = get_user_model()


class InsightsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="test@example.com", display_name="Test User"
        )
        self.client.force_authenticate(user=self.user)

        for i in range(7):
            MoodCheckIn.objects.create(
                user=self.user,
                emoji_mood="happy",
                mood_score=4,
                triggers=["exercise"],
                created_at=timezone.now() - timedelta(days=i),
            )

    def test_weekly_insights(self):
        response = self.client.get("/insights/weekly")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("trend", response.data)
        self.assertEqual(len(response.data["trend"]), 7)

    def test_monthly_insights(self):
        response = self.client.get("/insights/monthly")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("trend", response.data)
        self.assertEqual(len(response.data["trend"]), 30)

    def test_trigger_insights(self):
        response = self.client.get("/insights/triggers")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("correlations", response.data)

    def test_recommendations(self):
        response = self.client.get("/insights/recommendations")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("recommendations", response.data)
        self.assertGreater(len(response.data["recommendations"]), 0)

    def test_insights_service_weekly_trend(self):
        service = InsightsService(self.user)
        trend = service.get_weekly_trend()
        self.assertEqual(len(trend), 7)
        self.assertIsNotNone(trend[0]["date"])

    def test_insights_service_trigger_correlations(self):
        service = InsightsService(self.user)
        correlations = service.get_trigger_correlations()
        self.assertIsInstance(correlations, list)
