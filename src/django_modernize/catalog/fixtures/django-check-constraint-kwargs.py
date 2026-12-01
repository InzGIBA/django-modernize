#//@ python: 3.10
#//@ django: 5.1
from django.db import models


class Adult(models.Model):
    age = models.IntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(age__gte=18), name="adult"),  #~ django-check-constraint-kwargs
            models.CheckConstraint(condition=models.Q(age__gte=18), name="adult2"),
        ]
