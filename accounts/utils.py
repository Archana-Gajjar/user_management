from django.core.mail import send_mail # built in  function
from django.conf import settings

def send_email(to_email, subject, message):
    print(" Sending email (console mode)")

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,  #values access 
        [to_email],
        fail_silently=False,
    )