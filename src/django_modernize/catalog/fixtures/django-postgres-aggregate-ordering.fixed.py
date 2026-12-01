from django.contrib.postgres.aggregates import ArrayAgg, StringAgg

ArrayAgg("tags", order_by="name")
StringAgg("name", delimiter=", ", order_by="-name")
ArrayAgg("tags")
