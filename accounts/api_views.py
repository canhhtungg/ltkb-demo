from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from store.models import Comment

from .auth import login_account, logout_account
from .drf_auth import IsAccountAuthenticated
from .models import Account
from .serializers import (
    AccountSerializer,
    LoginSerializer,
    RegisterSerializer,
    UpdateAccountSerializer,
)


class RegisterAPIView(APIView):
    """POST /api/register/ — Tạo tài khoản mới trong accounts.sqlite3 và khởi tạo phiên."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        account = serializer.save()
        login_account(request._request, account)
        return Response(
            {
                "message": "Đăng ký tài khoản thành công.",
                "account": AccountSerializer(account).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(APIView):
    """POST /api/login/ — Xác thực thông tin đăng nhập và cấp cookie phiên."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        account = Account.objects.filter(username__iexact=username).first()

        if account is None or not account.check_password(password):
            return Response(
                {"error": "Tên đăng nhập hoặc mật khẩu không chính xác."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not account.is_active:
            return Response(
                {"error": "Tài khoản này đang bị tạm khóa."},
                status=status.HTTP_403_FORBIDDEN,
            )

        login_account(request._request, account)
        return Response(
            {
                "message": "Đăng nhập thành công.",
                "account": AccountSerializer(account).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutAPIView(APIView):
    """POST /api/logout/ — Hủy phiên làm việc hiện tại."""

    permission_classes = [AllowAny]

    def post(self, request):
        logout_account(request._request)
        return Response(
            {"message": "Đã đăng xuất thành công."},
            status=status.HTTP_200_OK,
        )


class AccountProfileAPIView(APIView):
    """GET / PUT / PATCH /api/account/ — Xem và cập nhật thông tin tài khoản hiện tại."""

    permission_classes = [IsAccountAuthenticated]

    def _save_update(self, account: Account, serializer: UpdateAccountSerializer) -> Response:
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        account = serializer.save()
        Comment.objects.filter(account_id=account.pk).update(
            author_name=account.display_name[:80]
        )
        return Response(
            {
                "message": "Cập nhật thông tin tài khoản thành công.",
                "account": AccountSerializer(account).data,
            },
            status=status.HTTP_200_OK,
        )

    def get(self, request):
        return Response(
            {"account": AccountSerializer(request.user).data},
            status=status.HTTP_200_OK,
        )

    def put(self, request):
        serializer = UpdateAccountSerializer(
            request.user,
            data=request.data,
            partial=False,
        )
        return self._save_update(request.user, serializer)

    def patch(self, request):
        serializer = UpdateAccountSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        return self._save_update(request.user, serializer)
