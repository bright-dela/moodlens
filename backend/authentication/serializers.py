from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "display_name", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class RequestMagicLinkSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class VerifyMagicLinkSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)


class RequestOTPSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    otp = serializers.CharField(required=True, min_length=6, max_length=6)


class GoogleAuthSerializer(serializers.Serializer):
    id_token = serializers.CharField(required=True)


class AppleAuthSerializer(serializers.Serializer):
    id_token = serializers.CharField(required=True)
    user_data = serializers.JSONField(required=False)


class TokenRefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=True)
