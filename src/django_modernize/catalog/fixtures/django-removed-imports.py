#//@ python: 3.12
#//@ django: 6.1
from django.contrib.gis.admin import OSMGeoAdmin  #~ django-removed-imports
from django.contrib.sitemaps import ping_google  #~ django-removed-imports
from django.db.models.enums import ChoicesMeta  #~ django-removed-imports
from django.utils.itercompat import is_iterable  #~ django-removed-imports
from django.utils.http import is_safe_url  #~ django-removed-imports
from django.utils import baseconv  #~ django-removed-imports
from django.utils.translation import gettext
