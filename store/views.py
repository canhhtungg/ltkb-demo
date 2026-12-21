from urllib.parse import urlencode

from django.contrib import messages
from django.db.models import Count
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from accounts.auth import get_current_account

from .forms import CommentForm
from .models import Comment, Product


def product_list(request: HttpRequest) -> HttpResponse:
    """Trang chủ hiển thị 2 sản phẩm."""
    products = Product.objects.annotate(comment_count=Count("comments"))[:2]
    return render(request, "store/index.html", {"products": products})


def product_detail(request: HttpRequest, pk: int) -> HttpResponse:
    """Trang chi tiết sản phẩm: hiển thị thông tin, danh sách bình luận và form gửi bình luận."""
    product = get_object_or_404(Product, pk=pk)
    account = get_current_account(request)

    if request.method == "POST":
        if account is None:
            messages.warning(request, "Bạn cần đăng nhập để gửi bình luận.")
            next_target = f"{product.get_absolute_url()}#comments"
            login_url = f"{reverse('accounts:login')}?{urlencode({'next': next_target})}"
            return redirect(login_url)

        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.product = product
            comment.account_id = account.pk
            comment.author_name = account.display_name[:80]
            comment.save()
            messages.success(request, "Đăng bình luận thành công! Cảm ơn bạn đã đóng góp ý kiến.")
            return redirect(f"{product.get_absolute_url()}#comments")
        messages.error(request, "Vui lòng kiểm tra lại thông tin bình luận.")
    else:
        form = CommentForm()

    comments = product.comments.all()
    return render(
        request,
        "store/detail.html",
        {
            "product": product,
            "comments": comments,
            "form": form,
        },
    )


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def delete_comment(request: HttpRequest, pk: int) -> HttpResponse:
    """Xóa bình luận của chính người dùng đang đăng nhập (hỗ trợ cả Form POST và DELETE)."""
    is_api = (
        request.method == "DELETE"
        or (request.content_type or "").lower() == "application/json"
        or "application/json" in (request.headers.get("Accept") or "").lower()
    )

    account = get_current_account(request)
    if account is None:
        if is_api:
            return JsonResponse({"error": "Bạn cần đăng nhập để xóa bình luận."}, status=401)
        messages.warning(request, "Bạn cần đăng nhập để xóa bình luận.")
        return redirect("accounts:login")

    comment = Comment.objects.filter(pk=pk).select_related("product").first()
    if comment is None:
        if is_api:
            return JsonResponse({"error": "Không tìm thấy bình luận."}, status=404)
        messages.error(request, "Không tìm thấy bình luận.")
        return redirect("store:index")

    product_url = f"{comment.product.get_absolute_url()}#comments"
    if comment.account_id != account.pk:
        if is_api:
            return JsonResponse({"error": "Bạn chỉ có thể xóa bình luận của chính mình."}, status=403)
        messages.error(request, "Bạn chỉ có thể xóa bình luận của chính mình.")
        return redirect(product_url)

    comment.delete()
    if is_api:
        return JsonResponse({"message": "Đã xóa bình luận thành công.", "id": pk}, status=200)

    messages.success(request, "Đã xóa bình luận.")
    return redirect(product_url)
