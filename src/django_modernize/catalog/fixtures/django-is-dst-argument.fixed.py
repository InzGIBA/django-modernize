from django.db.models.functions import TruncDay
from django.utils import timezone

aware = timezone.make_aware(naive, timezone.utc)
days = Event.objects.datetimes("at", "day")
trunc = TruncDay("at")
