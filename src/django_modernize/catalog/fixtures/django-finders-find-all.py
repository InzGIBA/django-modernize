#//@ python: 3.10
#//@ django: 5.2
from django.contrib.staticfiles import finders

first = finders.find("css/base.css")
all_matches = finders.find("css/*.css", all=True)  #~ django-finders-find-all
