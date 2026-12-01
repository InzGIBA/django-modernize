#//@ python: 3.10
#//@ django: 5.2
from django.contrib.postgres.aggregates import ArrayAgg, StringAgg

ArrayAgg("tags", ordering="name")  #~ django-postgres-aggregate-ordering
StringAgg("name", delimiter=", ", ordering="-name")  #~ django-postgres-aggregate-ordering
ArrayAgg("tags")
