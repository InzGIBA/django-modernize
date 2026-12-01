#//@ python: 3.10
#//@ django: 5.1
from django.contrib import admin


class ArticleAdmin(admin.ModelAdmin):
    def log_deletion(self, request, obj, object_id):  #~ django-log-deletion
        logger.info("deleted %s", obj)
