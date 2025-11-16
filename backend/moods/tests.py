import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from moods.models import MoodCheckIn

User = get_user_model()


class MoodsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="test@example.com", display_name="Test User"
        )
        self.client.force_authenticate(user=self.user)

    def test_create_mood_checkin(self):
        response = self.client.post(
            "/moods/",
            {
                "emoji_mood": "happy",
                "mood_score": 4,
                "triggers": ["work", "exercise"],
                "notes": "Feeling great today!",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["emoji_mood"], "happy")

    def test_create_mood_invalid_score(self):
        response = self.client.post(
            "/moods/",
            {"emoji_mood": "happy", "mood_score": 10, "triggers": [], "notes": ""},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_mood_checkins(self):
        MoodCheckIn.objects.create(
            user=self.user, emoji_mood="calm", mood_score=3, triggers=["meditation"]
        )
        response = self.client.get("/moods/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data["results"]), 0)

    def test_get_mood_detail(self):
        mood = MoodCheckIn.objects.create(
            user=self.user, emoji_mood="neutral", mood_score=3, triggers=[]
        )
        response = self.client.get(f"/moods/{mood.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["emoji_mood"], "neutral")

    def test_delete_mood(self):
        mood = MoodCheckIn.objects.create(
            user=self.user, emoji_mood="sad", mood_score=2, triggers=["stress"]
        )
        response = self.client.delete(f"/moods/{mood.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(MoodCheckIn.objects.filter(id=mood.id).exists())

    def test_unauthorized_access(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/moods/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
