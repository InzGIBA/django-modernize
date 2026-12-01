#//@ python: 3.8
#//@ django: 4.2
from django.test import TestCase


class Tests(TestCase):
    def test_x(self):
        self.assertFormsetError(response, "formset", 0, "name", "Required")  #~ django-assert-names
        self.assertQuerysetEqual(qs, ["a"])  #~ django-assert-names
        self.assertFormSetError(response, "formset", 0, "name", "Required")
