from django.urls import path
from . import views

urlpatterns = [
    path("mock/machine/<int:mid>/", views.mock_machine_api, name="mock_machine_api"),
]
