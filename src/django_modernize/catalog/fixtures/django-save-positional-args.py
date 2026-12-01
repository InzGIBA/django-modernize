#//@ python: 3.10
#//@ django: 5.1
from django.db import models


class Article(models.Model):
    title = models.CharField(max_length=100)

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):  #~ django-save-positional-args
        self.title = self.title.strip()
        super().save(force_insert, force_update, using, update_fields)  #~ django-save-positional-args
        super().save(update_fields=["title"])
        obj = Article()
        obj.save()
