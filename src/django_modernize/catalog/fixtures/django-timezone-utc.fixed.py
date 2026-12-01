from django.utils import timezone
import datetime

now = timezone.now().astimezone(datetime.timezone.utc)
aware = datetime(2024, 1, 1, tzinfo=datetime.timezone.utc)
later = timezone.localtime(now, datetime.timezone.utc)
