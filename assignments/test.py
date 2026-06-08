from django.core.mail import send_mail
from django.conf import settings

send_mail(
    subject='Test Email from CollegeSync',
    message='This is a test message to verify your email settings.',
    from_email=settings.DEFAULT_FROM_EMAIL,
    recipient_list=['nepolianytofficial@gmail.com'],  # 👈 change to your own email
    fail_silently=False,  # show full error if fails
)
