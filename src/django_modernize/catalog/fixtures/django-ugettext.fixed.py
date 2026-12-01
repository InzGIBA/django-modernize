from django.utils.translation import gettext, gettext_lazy, ngettext_lazy
from django.utils.translation import gettext_noop as _noop

gettext("Welcome")
label = gettext_lazy("Name")
n = ngettext_lazy("%s item", "%s items", 2)
noop = _noop("x")
noop2 = _noop("y")
gettext("Already")
