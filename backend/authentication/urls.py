from django.urls import path
from . import views

urlpatterns = [
    path("request_magic_link", views.request_magic_link, name="request_magic_link"),
    path("verify_magic_link", views.verify_magic_link, name="verify_magic_link"),
    path("request_otp", views.request_otp, name="request_otp"),
    path("verify_otp", views.verify_otp, name="verify_otp"),
    path("google", views.google_auth, name="google_auth"),
    path("apple", views.apple_auth, name="apple_auth"),
    path("token/refresh", views.token_refresh, name="token_refresh"),
]
