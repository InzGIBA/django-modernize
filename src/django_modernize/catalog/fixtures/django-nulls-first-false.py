#//@ python: 3.8
#//@ django: 4.1
from django.db.models import F, OrderBy

qs = Book.objects.order_by(F("published").desc(nulls_last=False))  #~ django-nulls-first-false
qs = Book.objects.order_by(F("published").asc(nulls_first=False, nulls_last=True))  #~ django-nulls-first-false
qs = Book.objects.order_by(OrderBy(F("published"), nulls_last=False))  #~ django-nulls-first-false
qs = Book.objects.order_by(F("published").asc(nulls_first=True))
