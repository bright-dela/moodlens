from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.contrib.auth import get_user_model

User = get_user_model()


class MoodCheckIn(models.Model):
    MOOD_CHOICES = [
        ("happy", "Happy"),
        ("calm", "Calm"),
        ("neutral", "Neutral"),
        ("stressed", "Stressed"),
        ("sad", "Sad"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mood_checkins"
    )
    emoji_mood = models.CharField(max_length=20, choices=MOOD_CHOICES)
    mood_score = models.IntegerField()
    triggers = ArrayField(models.CharField(max_length=100), default=list, blank=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mood_checkins"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.emoji_mood} - {self.created_at}"
