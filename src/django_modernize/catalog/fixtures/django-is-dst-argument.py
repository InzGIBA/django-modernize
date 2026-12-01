#//@ python: 3.8
#//@ django: 4.0
from django.db.models.functions import TruncDay
from django.utils import timezone

aware = timezone.make_aware(naive, timezone.utc, is_dst=None)  #~ django-is-dst-argument
days = Event.objects.datetimes("at", "day")
trunc = TruncDay("at", is_dst=False)  #~ django-is-dst-argument
