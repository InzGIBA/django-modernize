from django.urls import path, re_path

urlpatterns = [
    path("items/", views.items),
    path("", views.home),
    re_path("about/", views.about),
    re_path(r"^items/(?P<pk>\d+)/$", views.detail),
    path("plain/", views.plain),
]
