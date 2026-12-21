from rest_framework import serializers

from .models import Comment, Product


class CommentSerializer(serializers.ModelSerializer):
    """Serializer cho bình luận sản phẩm."""

    content = serializers.CharField(max_length=1000)

    class Meta:
        model = Comment
        fields = ("id", "product", "account_id", "author_name", "content", "created_at")
        read_only_fields = ("id", "product", "account_id", "author_name", "created_at")

    def validate_content(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Nội dung bình luận không được để trống.")
        return cleaned


class ProductSerializer(serializers.ModelSerializer):
    """Serializer cho sản phẩm trưng bày."""

    comment_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Product
        fields = ("id", "name", "price", "description", "image", "created_at", "comment_count")
        read_only_fields = fields
