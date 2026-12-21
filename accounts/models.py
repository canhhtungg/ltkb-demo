from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Account(models.Model):
    """Bảng tài khoản người dùng được lưu trong database riêng (accounts.sqlite3)."""

    username = models.CharField("Tên đăng nhập", max_length=50, unique=True)
    full_name = models.CharField("Họ và tên", max_length=100, blank=True)
    email = models.EmailField("Email", unique=True, blank=True, null=True)
    password = models.CharField("Mật khẩu (đã mã hóa)", max_length=128)
    is_active = models.BooleanField("Đang hoạt động", default=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)
    last_login = models.DateTimeField("Đăng nhập gần nhất", blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Tài khoản"
        verbose_name_plural = "Danh sách tài khoản"

    def __str__(self) -> str:
        return self.username

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def display_name(self) -> str:
        full_name = self.full_name.strip()
        return full_name if full_name else self.username

    def set_password(self, raw_password: str) -> None:
        self.password = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.password)
