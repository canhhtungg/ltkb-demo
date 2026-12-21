from django.db import models
from django.urls import reverse


class Product(models.Model):
    """Bảng sản phẩm với các trường gọn nhẹ, cần thiết."""

    name = models.CharField("Tên sản phẩm", max_length=150)
    price = models.PositiveIntegerField("Giá (VNĐ)")
    description = models.TextField("Mô tả sản phẩm")
    image = models.ImageField("Ảnh sản phẩm", upload_to="products/", blank=True, null=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Sản phẩm"
        verbose_name_plural = "Danh sách sản phẩm"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("store:product_detail", kwargs={"pk": self.pk})


class Comment(models.Model):
    """Bảng bình luận gắn với từng sản phẩm."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Sản phẩm",
    )
    account_id = models.PositiveIntegerField(
        "ID tài khoản",
        blank=True,
        null=True,
        help_text="Liên kết logic tới bảng tài khoản trong accounts.sqlite3.",
    )
    author_name = models.CharField("Tên người bình luận", max_length=80)
    content = models.TextField("Nội dung bình luận", max_length=1000)
    created_at = models.DateTimeField("Thời gian đăng", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Bình luận"
        verbose_name_plural = "Danh sách bình luận"

    def __str__(self) -> str:
        return f"{self.author_name} - {self.product.name}"
