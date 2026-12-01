#//@ python: 3.8
#//@ django: 4.0
from django.http import JsonResponse


def api(request):
    if request.is_ajax():  #~ django-is-ajax
        return JsonResponse({"ok": True})
    if req.is_ajax():  #~ django-is-ajax
        return JsonResponse({"ok": True})
    if data.is_ajax():
        return None
    return render(request, "x.html")
