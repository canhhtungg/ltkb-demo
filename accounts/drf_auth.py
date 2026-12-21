from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import BasePermission

from .auth import get_current_account
from .models import Account


class AccountSessionAuthentication(BaseAuthentication):
    """Xác thực DRF dựa trên session cookie của bảng Account trong accounts.sqlite3."""

    def authenticate(self, request):
        account = get_current_account(request._request)
        if account is None:
            return None
        return (account, None)

    def authenticate_header(self, request) -> str:
        return "Session"


class IsAccountAuthenticated(BasePermission):
    """Chỉ cho phép truy cập khi phiên làm việc gắn với một Account hợp lệ."""

    message = "Bạn cần đăng nhập để thực hiện thao tác này."

    def has_permission(self, request, view) -> bool:
        return isinstance(request.user, Account) and request.user.is_active
