import json
import logging
from django.http import HttpRequest, HttpResponse, JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta

from .models import Incident, User
from .security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_token,
)

logger = logging.getLogger("views.py")


def _is_authenticated(request: HttpRequest) -> bool:
    return bool(getattr(request, "user", None))


@csrf_exempt
def login_view(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return HttpResponse(status=405)
    try:
        data = json.loads(request.body or b"{}")
    except Exception:
        return JsonResponse({"error": "invalid_payload"}, status=400)
        data = {}
    email = (data.get("email") or data.get("username") or "").strip().lower()
    password = (data.get("password") or "").strip()
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        logger.error(f"User {email} does not exist")
        return JsonResponse({"error": "unauthorized"}, status=401)
    if not verify_password(password, user.password):
        logger.error(f"User {email} password does not match")
        return JsonResponse({"error": "unauthorized"}, status=401)
    access_token = create_access_token({"sub": user.email}, expires_minutes=60)
    resp = JsonResponse({"ok": True, "email": user.email})
    resp.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        samesite="Lax",
        secure=False,
        max_age=3600,
    )

    return resp


def logout_view(request: HttpRequest) -> HttpResponse:
    resp = JsonResponse({"ok": True})
    resp.delete_cookie("access_token")
    return resp


def incidents_api(request: HttpRequest) -> HttpResponse:
    if not _is_authenticated(request):
        return JsonResponse({"error": "unauthorized"}, status=401)
    qs = Incident.objects.select_related("machine").order_by("-start_time")[:200]
    data = [
        {
            "id": i.id,
            "machine": i.machine.name,
            "type": i.type,
            "start_time": i.start_time.isoformat(),
            "end_time": i.end_time.isoformat() if i.end_time else None,
            "is_active": i.is_active,
            "details": i.details,
        }
        for i in qs
    ]
    return JsonResponse({"incidents": data})


def incidents_page(request: HttpRequest) -> HttpResponse:
    return render(request, "login.html")


def incidents_events(request: HttpRequest) -> HttpResponse:
    if not _is_authenticated(request):
        return HttpResponse(status=401)

    def event_stream():
        last_ts = timezone.now() - timedelta(seconds=10)
        while True:
            now = timezone.now()
            new_incidents = (
                Incident.objects.filter(start_time__gte=last_ts)
                .select_related("machine")
                .order_by("start_time")
            )
            for i in new_incidents:
                payload = json.dumps(
                    {
                        "machine": i.machine.name,
                        "type": i.type,
                        "start_time": i.start_time.isoformat(),
                        "details": i.details,
                    }
                )
                yield f"event: incident\n" f"data: {payload}\n\n"
            last_ts = now
            yield ": keep-alive\n\n"
            import time

            time.sleep(10)

    resp = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    resp["Cache-Control"] = "no-cache"
    return resp


@csrf_exempt
def register_view(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return HttpResponse(status=405)
    try:
        data = json.loads(request.body or b"{}")
    except Exception:
        data = {}
    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    if not email or not password:
        return JsonResponse({"error": "invalid_payload"}, status=400)
    if User.objects.filter(email=email).exists():
        return JsonResponse({"error": "email_exists"}, status=400)
    user = User.objects.create(email=email, password=get_password_hash(password))
    return JsonResponse({"id": user.id, "email": user.email})


def me_view(request: HttpRequest) -> HttpResponse:

    token = request.COOKIES.get("access_token")
    if not token:
        return JsonResponse({"error": "unauthorized"}, status=401)
    try:
        email = decode_token(token)
    except Exception:
        return JsonResponse({"error": "unauthorized"}, status=401)
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({"error": "unauthorized"}, status=401)
    return JsonResponse({"id": user.id, "email": user.email})
