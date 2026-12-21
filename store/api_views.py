from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.drf_auth import IsAccountAuthenticated

from .models import Comment, Product
from .serializers import CommentSerializer, ProductSerializer


class ProductListAPIView(APIView):
    """GET /api/products/ — Trả danh sách sản phẩm, hỗ trợ lọc theo query string ?q=..."""

    permission_classes = [AllowAny]

    def get(self, request):
        queryset = Product.objects.annotate(comment_count=Count("comments"))
        query = (request.query_params.get("q") or "").strip()
        if query:
            queryset = queryset.filter(name__icontains=query)
        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProductDetailAPIView(APIView):
    """GET /api/products/<pk>/ — Trả chi tiết sản phẩm kèm danh sách bình luận."""

    permission_classes = [AllowAny]

    def get(self, request, pk: int):
        product = get_object_or_404(
            Product.objects.annotate(comment_count=Count("comments")),
            pk=pk,
        )
        comments = product.comments.all()
        return Response(
            {
                "product": ProductSerializer(product).data,
                "comments": CommentSerializer(comments, many=True).data,
            },
            status=status.HTTP_200_OK,
        )


class ProductCommentCreateAPIView(APIView):
    """POST /api/products/<pk>/comments/ — Tạo bình luận mới (yêu cầu đăng nhập)."""

    permission_classes = [IsAccountAuthenticated]

    def post(self, request, pk: int):
        product = get_object_or_404(Product, pk=pk)
        serializer = CommentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        comment = serializer.save(
            product=product,
            account_id=request.user.pk,
            author_name=request.user.display_name[:80],
        )
        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED,
        )


class CommentDetailAPIView(APIView):
    """DELETE /api/comments/<pk>/ — Xóa bình luận của chính người dùng đang đăng nhập."""

    permission_classes = [IsAccountAuthenticated]

    def delete(self, request, pk: int):
        comment = Comment.objects.filter(pk=pk).first()
        if comment is None:
            return Response(
                {"error": "Không tìm thấy bình luận."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if comment.account_id != request.user.pk:
            return Response(
                {"error": "Bạn chỉ có thể xóa bình luận của chính mình."},
                status=status.HTTP_403_FORBIDDEN,
            )
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
