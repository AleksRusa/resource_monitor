from django.http import JsonResponse
from app.mock import mock_machine_data


def mock_machine_api(request, mid: int) -> JsonResponse:
    data = mock_machine_data()
    return data
