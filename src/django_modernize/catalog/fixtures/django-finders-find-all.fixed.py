from django.contrib.staticfiles import finders

first = finders.find("css/base.css")
all_matches = finders.find("css/*.css", find_all=True)
