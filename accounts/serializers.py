from rest_framework import serializers

from .forms import USERNAME_PATTERN
from .models import Account


class AccountSerializer(serializers.ModelSerializer):
    """Tuần tự hóa thông tin tài khoản an toàn (không bao gồm mật khẩu)."""

    display_name = serializers.CharField(read_only=True)

    class Meta:
        model = Account
        fields = (
            "id",
            "username",
            "full_name",
            "display_name",
            "email",
            "is_active",
            "created_at",
            "last_login",
        )
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer kiểm tra và tạo tài khoản mới trong accounts.sqlite3."""

    username = serializers.CharField(max_length=50)
    full_name = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True, default=None)
    password = serializers.CharField(write_only=True, min_length=6, max_length=128)
    password_confirm = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Account
        fields = ("id", "username", "full_name", "email", "password", "password_confirm")
        read_only_fields = ("id",)

    def validate_username(self, value: str) -> str:
        username = value.strip().lower()
        if len(username) < 3:
            raise serializers.ValidationError("Tên đăng nhập cần ít nhất 3 ký tự.")
        if not USERNAME_PATTERN.match(username):
            raise serializers.ValidationError(
                "Tên đăng nhập chỉ được chứa chữ cái không dấu, số và các ký tự . _ -"
            )
        if Account.objects.filter(username__iexact=username).exists():
            raise serializers.ValidationError("Tên đăng nhập này đã được sử dụng.")
        return username

    def validate_full_name(self, value: str) -> str:
        return value.strip()

    def validate_email(self, value):
        if not value:
            return None
        email = value.strip().lower()
        if Account.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Email này đã được đăng ký cho tài khoản khác.")
        return email

    def validate(self, attrs: dict) -> dict:
        password = attrs.get("password")
        password_confirm = attrs.pop("password_confirm", None)
        if password_confirm is not None and password_confirm != "" and password != password_confirm:
            raise serializers.ValidationError(
                {"password_confirm": "Mật khẩu xác nhận không khớp."}
            )
        return attrs

    def create(self, validated_data: dict) -> Account:
        raw_password = validated_data.pop("password")
        account = Account(**validated_data)
        account.set_password(raw_password)
        account.save()
        return account


class LoginSerializer(serializers.Serializer):
    """Serializer kiểm tra dữ liệu đầu vào khi đăng nhập qua API."""

    username = serializers.CharField(max_length=50)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_username(self, value: str) -> str:
        return value.strip().lower()


class UpdateAccountSerializer(serializers.ModelSerializer):
    """Serializer cập nhật tên đăng nhập và tên hiển thị (dùng cho cả PUT và PATCH)."""

    username = serializers.CharField(max_length=50, required=True)
    full_name = serializers.CharField(max_length=100, required=True, allow_blank=True)

    class Meta:
        model = Account
        fields = ("username", "full_name")

    def validate_username(self, value: str) -> str:
        username = value.strip().lower()
        if len(username) < 3:
            raise serializers.ValidationError("Tên đăng nhập cần ít nhất 3 ký tự.")
        if not USERNAME_PATTERN.match(username):
            raise serializers.ValidationError(
                "Tên đăng nhập chỉ được chứa chữ cái không dấu, số và các ký tự . _ -"
            )
        qs = Account.objects.filter(username__iexact=username)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Tên đăng nhập này đã được sử dụng.")
        return username

    def validate_full_name(self, value: str) -> str:
        return value.strip()
