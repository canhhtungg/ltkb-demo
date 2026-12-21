from django import forms
from django.contrib import admin

from .models import Account


class AccountAdminForm(forms.ModelForm):
    new_password = forms.CharField(
        label="Đặt mật khẩu mới",
        required=False,
        widget=forms.PasswordInput(render_value=False),
        help_text="Để trống nếu muốn giữ nguyên mật khẩu hiện tại.",
    )

    class Meta:
        model = Account
        fields = ("username", "full_name", "email", "is_active")

    def clean(self) -> dict:
        cleaned_data = super().clean()
        if not self.instance.pk and not cleaned_data.get("new_password"):
            self.add_error("new_password", "Vui lòng nhập mật khẩu khi tạo tài khoản mới.")
        return cleaned_data

    def save(self, commit: bool = True) -> Account:
        account: Account = super().save(commit=False)
        new_password = self.cleaned_data.get("new_password")
        if new_password:
            account.set_password(new_password)
        if commit:
            account.save()
        return account


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    form = AccountAdminForm
    list_display = ("id", "username", "full_name", "email", "is_active", "last_login", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("username", "full_name", "email")
    readonly_fields = ("created_at", "last_login")
    fieldsets = (
        ("Thông tin tài khoản", {"fields": ("username", "full_name", "email", "is_active")}),
        ("Bảo mật", {"fields": ("new_password",)}),
        ("Thời gian", {"fields": ("last_login", "created_at")}),
    )
