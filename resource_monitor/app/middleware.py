from django.http import HttpRequest
from .security import decode_token


class SimpleUser:
    def __init__(self, username: str):
        self.username = username

    @property
    def is_authenticated(self) -> bool:
        return True


class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest):
        request.user = None
        jwt_token = request.COOKIES.get("access_token")
        if jwt_token:
            try:
                email = decode_token(jwt_token)
                if email:
                    request.user = SimpleUser(username=email)
            except Exception:
                pass
        return self.get_response(request)
