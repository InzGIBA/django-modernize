import datetime
import zoneinfo

TZ = zoneinfo.ZoneInfo("Europe/Paris")
NOW = datetime.now(tz=datetime.timezone.utc)
