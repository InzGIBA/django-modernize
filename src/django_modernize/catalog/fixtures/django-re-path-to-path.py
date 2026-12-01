#//@ python: 3.8
#//@ django: 3.2
from django.urls import path, re_path

urlpatterns = [
    re_path(r"^items/$", views.items),  #~ django-re-path-to-path
    re_path(r"^$", views.home),  #~ django-re-path-to-path
    re_path("about/", views.about),
    re_path(r"^items/(?P<pk>\d+)/$", views.detail),
    path("plain/", views.plain),
]
