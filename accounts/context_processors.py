from django.http import HttpRequest

from .auth import get_current_account


def current_account(request: HttpRequest) -> dict:
    """Đưa biến `current_account` vào mọi template."""
    return {"current_account": get_current_account(request)}
