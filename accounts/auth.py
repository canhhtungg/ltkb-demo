"""Hàm tiện ích xử lý phiên đăng nhập cho model Account."""
from typing import Optional

from django.http import HttpRequest
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Account

SESSION_KEY = "account_id"


def get_current_account(request: HttpRequest) -> Optional[Account]:
    """Lấy tài khoản đang đăng nhập từ session (có cache trên request)."""
    if hasattr(request, "_cached_account"):
        return request._cached_account

    account_id = request.session.get(SESSION_KEY)
    account: Optional[Account] = None
    if account_id:
        account = Account.objects.filter(pk=account_id, is_active=True).first()
        if account is None:
            request.session.pop(SESSION_KEY, None)

    request._cached_account = account
    return account


def login_account(request: HttpRequest, account: Account) -> None:
    """Đăng nhập tài khoản vào session và cập nhật thời gian đăng nhập."""
    request.session.cycle_key()
    request.session[SESSION_KEY] = account.pk
    account.last_login = timezone.now()
    account.save(update_fields=["last_login"])
    request._cached_account = account


def logout_account(request: HttpRequest) -> None:
    """Đăng xuất và xóa toàn bộ session hiện tại."""
    request.session.flush()
    request._cached_account = None


def get_safe_next_url(request: HttpRequest, next_url: str, fallback: str) -> str:
    """Kiểm tra tham số `next` để tránh lỗi chuyển hướng mở (open redirect)."""
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return fallback
