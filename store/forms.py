from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    """Biểu mẫu gửi bình luận cho sản phẩm (chỉ cho phép người dùng đã đăng nhập)."""

    class Meta:
        model = Comment
        fields = ["content"]
        labels = {
            "content": "Nội dung bình luận",
        }
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Chia sẻ cảm nhận của bạn về sản phẩm này...",
                    "maxlength": "1000",
                    "required": True,
                }
            ),
        }

    def clean_content(self) -> str:
        content = self.cleaned_data.get("content", "").strip()
        if len(content) < 3:
            raise forms.ValidationError("Nội dung bình luận cần ít nhất 3 ký tự.")
        return content
