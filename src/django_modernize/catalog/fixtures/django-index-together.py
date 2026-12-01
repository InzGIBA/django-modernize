#//@ python: 3.8
#//@ django: 4.2
from django.db import models
from django.db.models import Index, Model


class Article(Model):
    title = models.CharField(max_length=100)

    class Meta:
        index_together = [["author", "status"], ["created_at"]]  #~ django-index-together


class Comment(Model):
    body = models.TextField()

    class Meta:
        indexes = [Index(fields=["post"])]
        index_together = [["author", "created_at"]]  #~ django-index-together
