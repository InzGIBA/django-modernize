#//@ python: 3.8
#//@ django: 4.1
from django.utils import timezone
from django.utils.timezone import utc

now = timezone.now().astimezone(timezone.utc)  #~ django-timezone-utc
aware = datetime(2024, 1, 1, tzinfo=utc)  #~ django-timezone-utc
later = timezone.localtime(now, timezone.utc)  #~ django-timezone-utc
