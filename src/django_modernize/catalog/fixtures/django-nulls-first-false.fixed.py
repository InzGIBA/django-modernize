from django.db.models import F, OrderBy

qs = Book.objects.order_by(F("published").desc())
qs = Book.objects.order_by(F("published").asc(nulls_last=True))
qs = Book.objects.order_by(OrderBy(F("published")))
qs = Book.objects.order_by(F("published").asc(nulls_first=True))
