from django.urls import include, re_path
from django.urls import path
from django.http import HttpResponse


def home(request):
    return HttpResponse()


def detail(request, pk):
    return HttpResponse()


urlpatterns = [
    re_path(r"^items/(?P<pk>\d+)/$", detail),
    path("about/", home),
    path("plain/", home),
]

# Every pattern below is anchor-only: the whole statement moves to `path()`.
plain_patterns = [
    path("", home),
    path("about/", home),
    path("contact/", home),
]
