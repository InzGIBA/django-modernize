from django.http import JsonResponse


def api(request):
    if request.accepts("application/json"):
        return JsonResponse({"ok": True})
    if req.accepts("application/json"):
        return JsonResponse({"ok": True})
    if data.is_ajax():
        return None
    return render(request, "x.html")
