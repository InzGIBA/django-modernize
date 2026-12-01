#//@ python: 3.8
#//@ django: 4.0
from django.utils.encoding import force_text, smart_text
from django.utils import encoding

force_text(obj)  #~ django-force-text
smart_text(obj)  #~ django-force-text
encoding.force_text(obj)  #~ django-force-text
force_str(obj)
