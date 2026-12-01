from django.core.mail import EmailMessage, send_mail

send_mail(subject, message, from_email, to, fail_silently=True)
send_mail(subject, message, from_email, to, fail_silently=True)
msg = EmailMessage(subject, body, from_email, to, bcc=bcc)
