from django.db import models
from django.db.models import Index, Model


class Article(Model):
    title = models.CharField(max_length=100)

    class Meta:
        indexes = [Index(fields=['author', 'status']), Index(fields=['created_at'])]


class Comment(Model):
    body = models.TextField()

    class Meta:
        indexes = [Index(fields=["post"])]
        index_together = [["author", "created_at"]]
