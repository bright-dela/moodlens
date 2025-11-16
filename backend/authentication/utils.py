import jwt
import requests
from django.conf import settings
from .models import User


def verify_google_token(id_token):
    try:
        response = requests.get(
            f"https://oauth2.googleapis.com/tokeninfo?id_token={id_token}"
        )
        if response.status_code != 200:
            return None

        data = response.json()

        if data.get("aud") != settings.GOOGLE_OAUTH_CLIENT_ID:
            return None

        email = data.get("email")
        display_name = data.get("name", "")

        if not email:
            return None

        user, created = User.objects.get_or_create(
            email=email, defaults={"display_name": display_name}
        )

        return user
    except Exception:
        return None


def verify_apple_token(id_token, user_data=None):
    try:
        unverified_header = jwt.get_unverified_header(id_token)

        keys_response = requests.get("https://appleid.apple.com/auth/keys")
        keys = keys_response.json()["keys"]

        public_key = None
        for key in keys:
            if key["kid"] == unverified_header["kid"]:
                public_key = jwt.algorithms.RSAAlgorithm.from_jwk(key)
                break

        if not public_key:
            return None

        decoded = jwt.decode(
            id_token,
            public_key,
            algorithms=["RS256"],
            audience=settings.APPLE_OAUTH_CLIENT_ID,
        )

        email = decoded.get("email")
        if not email:
            return None

        display_name = ""
        if user_data and "name" in user_data:
            name_data = user_data["name"]
            first_name = name_data.get("firstName", "")
            last_name = name_data.get("lastName", "")
            display_name = f"{first_name} {last_name}".strip()

        user, created = User.objects.get_or_create(
            email=email, defaults={"display_name": display_name}
        )

        return user
    except Exception:
        return None
