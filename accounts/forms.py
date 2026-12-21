import re

from django import forms

from .models import Account

USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_.-]+$")


class LoginForm(forms.Form):
    """Biểu mẫu đăng nhập tài khoản."""

    username = forms.CharField(
        label="Tên đăng nhập",
        max_length=50,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Nhập tên đăng nhập...",
                "autocomplete": "username",
                "autofocus": True,
                "required": True,
            }
        ),
    )
    password = forms.CharField(
        label="Mật khẩu",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Nhập mật khẩu...",
                "autocomplete": "current-password",
                "required": True,
            }
        ),
    )

    def clean_username(self) -> str:
        return self.cleaned_data.get("username", "").strip().lower()


class RegisterForm(forms.ModelForm):
    """Biểu mẫu đăng ký tài khoản mới lưu vào accounts.sqlite3."""

    password = forms.CharField(
        label="Mật khẩu",
        strip=False,
        min_length=6,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Tối thiểu 6 ký tự...",
                "autocomplete": "new-password",
                "required": True,
            }
        ),
        error_messages={
            "min_length": "Mật khẩu cần ít nhất 6 ký tự.",
        },
    )
    password_confirm = forms.CharField(
        label="Xác nhận mật khẩu",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Nhập lại mật khẩu...",
                "autocomplete": "new-password",
                "required": True,
            }
        ),
    )

    class Meta:
        model = Account
        fields = ["username", "full_name", "email"]
        labels = {
            "username": "Tên đăng nhập",
            "full_name": "Họ và tên",
            "email": "Email (không bắt buộc)",
        }
        widgets = {
            "username": forms.TextInput(
                attrs={
                    "placeholder": "Ví dụ: nguyenvana",
                    "autocomplete": "username",
                    "autofocus": True,
                    "maxlength": "50",
                    "required": True,
                }
            ),
            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Tên hiển thị khi bình luận...",
                    "autocomplete": "name",
                    "maxlength": "100",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "tenban@example.com",
                    "autocomplete": "email",
                }
            ),
        }

    def clean_username(self) -> str:
        username = self.cleaned_data.get("username", "").strip().lower()
        if len(username) < 3:
            raise forms.ValidationError("Tên đăng nhập cần ít nhất 3 ký tự.")
        if not USERNAME_PATTERN.match(username):
            raise forms.ValidationError(
                "Tên đăng nhập chỉ được chứa chữ cái không dấu, số và các ký tự . _ -"
            )
        if Account.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Tên đăng nhập này đã được sử dụng.")
        return username

    def clean_full_name(self) -> str:
        return self.cleaned_data.get("full_name", "").strip()

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not email:
            return None
        if Account.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email này đã được đăng ký cho tài khoản khác.")
        return email

    def clean(self) -> dict:
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password and password_confirm and password != password_confirm:
            self.add_error("password_confirm", "Mật khẩu xác nhận không khớp.")
        return cleaned_data

    def save(self, commit: bool = True) -> Account:
        account: Account = super().save(commit=False)
        account.set_password(self.cleaned_data["password"])
        if commit:
            account.save()
        return account


class UpdateAccountForm(forms.ModelForm):
    """Biểu mẫu cơ bản để người dùng đổi tên đăng nhập hoặc họ tên hiển thị."""

    class Meta:
        model = Account
        fields = ["username", "full_name"]
        labels = {
            "username": "Tên đăng nhập",
            "full_name": "Tên hiển thị (Họ và tên)",
        }
        widgets = {
            "username": forms.TextInput(
                attrs={
                    "placeholder": "Nhập tên đăng nhập mới...",
                    "maxlength": "50",
                    "required": True,
                }
            ),
            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Tên hiển thị khi bình luận...",
                    "maxlength": "100",
                }
            ),
        }

    def clean_username(self) -> str:
        username = self.cleaned_data.get("username", "").strip().lower()
        if len(username) < 3:
            raise forms.ValidationError("Tên đăng nhập cần ít nhất 3 ký tự.")
        if not USERNAME_PATTERN.match(username):
            raise forms.ValidationError(
                "Tên đăng nhập chỉ được chứa chữ cái không dấu, số và các ký tự . _ -"
            )
        if (
            Account.objects.filter(username__iexact=username)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError("Tên đăng nhập này đã được sử dụng.")
        return username

    def clean_full_name(self) -> str:
        return self.cleaned_data.get("full_name", "").strip()
