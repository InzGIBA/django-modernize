from django.core.signing import Signer, TimestampSigner

signer = TimestampSigner(key=SECRET_KEY, sep=":", salt="salt")
plain = Signer(key=SECRET_KEY)
