from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

from .serializers import (
    RequestMagicLinkSerializer,
    VerifyMagicLinkSerializer,
    RequestOTPSerializer,
    VerifyOTPSerializer,
    GoogleAuthSerializer,
    AppleAuthSerializer,
    TokenRefreshSerializer,
    UserSerializer,
)
from .tokens import token_manager
from .utils import verify_google_token, verify_apple_token
from common.email_service import send_magic_link_email, send_otp_email

User = get_user_model()


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


@api_view(["POST"])
@permission_classes([AllowAny])
def request_magic_link(request):
    serializer = RequestMagicLinkSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data["email"]

    if not token_manager.check_rate_limit(email, "magic_link"):
        return Response(
            {"error": "Rate limit exceeded. Please try again later."},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    token = token_manager.generate_magic_link_token(email)
    send_magic_link_email(email, token)

    return Response(
        {"message": "Magic link sent to your email."}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def verify_magic_link(request):
    serializer = VerifyMagicLinkSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    token = serializer.validated_data["token"]
    email = token_manager.verify_magic_link_token(token)

    if not email:
        return Response(
            {"error": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST
        )

    user, created = User.objects.get_or_create(email=email)
    tokens = get_tokens_for_user(user)

    return Response(
        {"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def request_otp(request):
    serializer = RequestOTPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data["email"]

    if not token_manager.check_rate_limit(email, "otp"):
        return Response(
            {"error": "Rate limit exceeded. Please try again later."},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    otp = token_manager.generate_otp(email)
    send_otp_email(email, otp)

    return Response({"message": "OTP sent to your email."}, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([AllowAny])
def verify_otp(request):
    serializer = VerifyOTPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data["email"]
    otp = serializer.validated_data["otp"]

    if not token_manager.verify_otp(email, otp):
        return Response(
            {"error": "Invalid or expired OTP."}, status=status.HTTP_400_BAD_REQUEST
        )

    user, created = User.objects.get_or_create(email=email)
    tokens = get_tokens_for_user(user)

    return Response(
        {"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def google_auth(request):
    serializer = GoogleAuthSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    id_token = serializer.validated_data["id_token"]
    user = verify_google_token(id_token)

    if not user:
        return Response(
            {"error": "Invalid Google token."}, status=status.HTTP_400_BAD_REQUEST
        )

    tokens = get_tokens_for_user(user)

    return Response(
        {"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def apple_auth(request):
    serializer = AppleAuthSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    id_token = serializer.validated_data["id_token"]
    user_data = serializer.validated_data.get("user_data")
    user = verify_apple_token(id_token, user_data)

    if not user:
        return Response(
            {"error": "Invalid Apple token."}, status=status.HTTP_400_BAD_REQUEST
        )

    tokens = get_tokens_for_user(user)

    return Response(
        {"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def token_refresh(request):
    serializer = TokenRefreshSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        refresh = RefreshToken(serializer.validated_data["refresh"])
        tokens = {"access": str(refresh.access_token), "refresh": str(refresh)}
        return Response(tokens, status=status.HTTP_200_OK)
    except Exception:
        return Response(
            {"error": "Invalid refresh token."}, status=status.HTTP_400_BAD_REQUEST
        )
