from django.urls import path
from app import views

urlpatterns = [
    path("auth/login", views.login_view),
    path("auth/logout", views.logout_view),
    path("auth/register", views.register_view),
    path("auth/me", views.me_view),
    path("", views.incidents_page),
    path("api/incidents", views.incidents_api),
    path("events/incidents", views.incidents_events),
]
