from django.utils.functional import cached_property


class Report:
    @cached_property
    def summary(self):
        return compute()
