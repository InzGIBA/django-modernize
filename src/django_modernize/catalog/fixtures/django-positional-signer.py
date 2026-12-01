#//@ python: 3.8
#//@ django: 4.2
from django.core.signing import Signer, TimestampSigner

signer = TimestampSigner(SECRET_KEY, ":", "salt")  #~ django-positional-signer
plain = Signer(key=SECRET_KEY)
