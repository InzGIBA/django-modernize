from django.db import models


class Article(models.Model):
    title = models.CharField(max_length=100)

    def save(self, *, force_insert=False, force_update=False, using=None, update_fields=None):
        self.title = self.title.strip()
        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)
        super().save(update_fields=["title"])
        obj = Article()
        obj.save()
