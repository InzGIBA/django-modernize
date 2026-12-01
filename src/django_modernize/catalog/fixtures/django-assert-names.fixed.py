from django.test import TestCase


class Tests(TestCase):
    def test_x(self):
        self.assertFormSetError(response, "formset", 0, "name", "Required")
        self.assertQuerySetEqual(qs, ["a"])
        self.assertFormSetError(response, "formset", 0, "name", "Required")
