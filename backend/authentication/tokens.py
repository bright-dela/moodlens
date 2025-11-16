import secrets
from django.core.signing import Signer
from django.core.cache import cache


class TokenManager:
    def __init__(self):
        self.signer = Signer()

    def generate_magic_link_token(self, email):
        token = secrets.token_urlsafe(32)
        cache_key = f"magic_link:{token}"
        cache.set(cache_key, email, timeout=15 * 60)
        return token

    def verify_magic_link_token(self, token):
        cache_key = f"magic_link:{token}"
        email = cache.get(cache_key)
        if email:
            cache.delete(cache_key)
            return email
        return None

    def generate_otp(self, email):
        otp = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        cache_key = f"otp:{email}"
        cache.set(cache_key, otp, timeout=10 * 60)
        return otp

    def verify_otp(self, email, otp):
        cache_key = f"otp:{email}"
        stored_otp = cache.get(cache_key)
        if stored_otp and stored_otp == otp:
            cache.delete(cache_key)
            return True
        return False

    def check_rate_limit(self, identifier, limit_type):
        cache_key = f"rate_limit:{limit_type}:{identifier}"
        count = cache.get(cache_key, 0)

        if limit_type == "otp" and count >= 5:
            return False
        if limit_type == "magic_link" and count >= 3:
            return False

        cache.set(cache_key, count + 1, timeout=3600)
        return True


token_manager = TokenManager()
