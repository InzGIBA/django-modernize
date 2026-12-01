from django.db import models


class Adult(models.Model):
    age = models.IntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(age__gte=18), name="adult"),
            models.CheckConstraint(condition=models.Q(age__gte=18), name="adult2"),
        ]
