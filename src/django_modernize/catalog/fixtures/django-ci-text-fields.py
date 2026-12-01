#//@ python: 3.8
#//@ django: 4.2
from django.contrib.postgres.fields import CICharField, CIEmailField, CIText, CITextField
from django.db import models


class Person(CIText, models.Model):  #~ django-ci-text-fields
    name = CICharField(max_length=100)  #~ django-ci-text-fields
    email = CIEmailField()  #~ django-ci-text-fields
    notes = CITextField()  #~ django-ci-text-fields
    ok = models.CharField(db_collation="case_insensitive", max_length=10)
