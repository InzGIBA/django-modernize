from django.db import models
from django.db.models import Model, BooleanField


class Profile(Model):
    subscribed = BooleanField(null=True, default=None)
    legacy = models.BooleanField(null=True)
    flag = models.BooleanField(null=True)
