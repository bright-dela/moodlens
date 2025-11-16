from django.core.mail import send_mail
from django.conf import settings


def send_magic_link_email(email, token):
    magic_link = f"http://localhost:3000/auth/verify?token={token}"
    subject = "Your MoodLens Magic Link"
    message = f"""
    Hello,
    
    Click the link below to sign in to MoodLens:
    
    {magic_link}
    
    This link will expire in 15 minutes.
    
    If you didn't request this, please ignore this email.
    
    Best,
    The MoodLens Team
    """

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )


def send_otp_email(email, otp):
    subject = "Your MoodLens OTP Code"
    message = f"""
    Hello,
    
    Your OTP code is: {otp}
    
    This code will expire in 10 minutes.
    
    If you didn't request this, please ignore this email.
    
    Best,
    The MoodLens Team
    """

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
