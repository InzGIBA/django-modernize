#//@ python: 3.12
#//@ django: 6.0
from django.core.mail import EmailMessage, send_mail

send_mail(subject, message, from_email, to, True)  #~ django-mail-positional-args
send_mail(subject, message, from_email, to, fail_silently=True)
msg = EmailMessage(subject, body, from_email, to, bcc)  #~ django-mail-positional-args
