#//@ python: 3.8
#//@ django: 4.0
from django.utils.translation import gettext, ugettext, ugettext_lazy, ungettext_lazy
from django.utils.translation import ugettext_noop as _noop

ugettext("Welcome")  #~ django-ugettext
label = ugettext_lazy("Name")  #~ django-ugettext
n = ungettext_lazy("%s item", "%s items", 2)  #~ django-ugettext
noop = _noop("x")  #~ django-ugettext
noop2 = _noop("y")
gettext("Already")
