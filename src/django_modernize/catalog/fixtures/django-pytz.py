#//@ python: 3.9
#//@ django: 4.0
import pytz  #~ django-pytz

TZ = pytz.timezone("Europe/Paris")  #~ django-pytz
NOW = datetime.now(tz=pytz.utc)  #~ django-pytz
