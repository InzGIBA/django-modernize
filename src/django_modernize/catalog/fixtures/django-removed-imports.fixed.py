from django.contrib.gis.admin import OSMGeoAdmin
from django.contrib.sitemaps import ping_google
from django.db.models.enums import ChoicesType
from django.utils.itercompat import is_iterable
from django.utils.http import is_safe_url
from django.utils import baseconv
from django.utils.translation import gettext
