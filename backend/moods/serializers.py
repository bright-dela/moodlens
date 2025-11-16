from rest_framework import serializers
from .models import MoodCheckIn


class MoodCheckInSerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodCheckIn
        fields = ["id", "emoji_mood", "mood_score", "triggers", "notes", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_mood_score(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Mood score must be between 1 and 5.")
        return value

    def validate_emoji_mood(self, value):
        valid_moods = ["happy", "calm", "neutral", "stressed", "sad"]
        if value not in valid_moods:
            raise serializers.ValidationError(
                f'Invalid mood. Must be one of: {", ".join(valid_moods)}'
            )
        return value

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
