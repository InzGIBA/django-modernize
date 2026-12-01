#//@ python: 3.8
#//@ django: 4.1
from django.utils.functional import cached_property


class Report:
    @cached_property(name="summary")  #~ django-cached-property-name
    def summary(self):
        return compute()
