#//@ python: 3.8
#//@ django: 4.0
from django.conf.urls import include, url  #~ django-conf-urls-url
from django.urls import path
from django.http import HttpResponse


def home(request):
    return HttpResponse()


def detail(request, pk):
    return HttpResponse()


urlpatterns = [
    url(r"^items/(?P<pk>\d+)/$", detail),  #~ django-conf-urls-url
    url("about/", home),  #~ django-conf-urls-url
    path("plain/", home),
]

# Every pattern below is anchor-only: the whole statement moves to `path()`.
plain_patterns = [
    url(r"^$", home),  #~ django-conf-urls-url
    url(r"^about/$", home),  #~ django-conf-urls-url
    url("contact/", home),  #~ django-conf-urls-url
]
