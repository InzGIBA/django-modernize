#//@ python: 3.8
#//@ django: 4.0
from django.db import models
from django.db.models import Model, NullBooleanField


class Profile(Model):
    subscribed = NullBooleanField(default=None)  #~ django-nullboolean-field
    legacy = models.NullBooleanField()  #~ django-nullboolean-field
    flag = models.BooleanField(null=True)
