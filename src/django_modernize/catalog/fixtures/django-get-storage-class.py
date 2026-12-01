#//@ python: 3.8
#//@ django: 4.2
from django.core.files.storage import get_storage_class

storage = get_storage_class(settings.DEFAULT_FILE_STORAGE)()  #~ django-get-storage-class
