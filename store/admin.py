from django.contrib import admin
from .models import Comment, Product


class CommentInline(admin.TabularInline):
    """Hiển thị và cho phép xóa nhanh bình luận ngay trong trang chi tiết sản phẩm."""

    model = Comment
    extra = 0
    fields = ("author_name", "content", "created_at")
    readonly_fields = ("author_name", "content", "created_at")
    can_delete = True


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "comment_count", "created_at")
    search_fields = ("name", "description")
    inlines = [CommentInline]

    @admin.display(description="Số bình luận")
    def comment_count(self, obj: Product) -> int:
        return obj.comments.count()


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "author_name", "short_content", "created_at")
    list_filter = ("product", "created_at")
    search_fields = ("author_name", "content", "product__name")
    readonly_fields = ("created_at",)
    list_per_page = 25

    @admin.display(description="Nội dung")
    def short_content(self, obj: Comment) -> str:
        return obj.content if len(obj.content) <= 80 else f"{obj.content[:77]}..."
