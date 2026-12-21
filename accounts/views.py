import json

from django.contrib import messages
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from store.models import Comment

from .auth import get_current_account, get_safe_next_url, login_account, logout_account
from .forms import LoginForm, RegisterForm, UpdateAccountForm
from .models import Account


def _is_json_request(request: HttpRequest) -> bool:
    """Nhận diện yêu cầu JSON dựa trên Content-Type hoặc header Accept."""
    content_type = (request.content_type or "").lower()
    accept = (request.headers.get("Accept") or "").lower()
    return content_type == "application/json" or "application/json" in accept


def _serialize_account(account: Account) -> dict:
    """Chuyển thông tin tài khoản sang dict JSON an toàn (không trả mật khẩu)."""
    return {
        "id": account.pk,
        "username": account.username,
        "full_name": account.full_name,
        "display_name": account.display_name,
        "email": account.email,
        "is_active": account.is_active,
    }


def _parse_json_body(request: HttpRequest):
    """Đọc và phân tích raw body JSON từ request."""
    try:
        raw = request.body.decode("utf-8") if request.body else "{}"
        data = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, JsonResponse(
            {"error": "Dữ liệu JSON không hợp lệ."},
            status=400,
        )
    if not isinstance(data, dict):
        return None, JsonResponse(
            {"error": "Body JSON phải là một đối tượng (object)."},
            status=400,
        )
    return data, None


@csrf_exempt
def login_view(request: HttpRequest) -> HttpResponse:
    """Đăng nhập tài khoản — hỗ trợ đồng thời giao diện HTML và JSON API."""
    if request.method == "POST" and _is_json_request(request):
        data, error_response = _parse_json_body(request)
        if error_response is not None:
            return error_response

        username = str(data.get("username", "")).strip().lower()
        password = data.get("password")
        if not username or not isinstance(password, str) or not password:
            return JsonResponse(
                {"error": "Vui lòng cung cấp đầy đủ 'username' và 'password'."},
                status=400,
            )

        account = Account.objects.filter(username__iexact=username).first()
        if account is None or not account.check_password(password):
            return JsonResponse(
                {"error": "Tên đăng nhập hoặc mật khẩu không chính xác."},
                status=401,
            )
        if not account.is_active:
            return JsonResponse(
                {"error": "Tài khoản này đang bị tạm khóa."},
                status=403,
            )

        login_account(request, account)
        return JsonResponse(
            {
                "message": "Đăng nhập thành công.",
                "account": _serialize_account(account),
            },
            status=200,
        )

    fallback_url = reverse("store:index")
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    safe_next = get_safe_next_url(request, next_url, fallback_url)

    if get_current_account(request) is not None:
        return redirect(safe_next)

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            account = Account.objects.filter(username__iexact=username).first()

            if account is None or not account.check_password(password):
                form.add_error(None, "Tên đăng nhập hoặc mật khẩu không chính xác.")
            elif not account.is_active:
                form.add_error(None, "Tài khoản này đang bị tạm khóa.")
            else:
                login_account(request, account)
                messages.success(
                    request,
                    f"Đăng nhập thành công! Xin chào, {account.display_name}.",
                )
                return redirect(safe_next)
    else:
        form = LoginForm()

    return render(
        request,
        "accounts/login.html",
        {
            "form": form,
            "next": next_url if next_url and safe_next == next_url else "",
        },
    )


@csrf_exempt
def register_view(request: HttpRequest) -> HttpResponse:
    """Đăng ký tài khoản mới vào accounts.sqlite3 — hỗ trợ cả HTML và JSON."""
    if request.method == "POST" and _is_json_request(request):
        data, error_response = _parse_json_body(request)
        if error_response is not None:
            return error_response

        form_data = {
            "username": data.get("username", ""),
            "full_name": data.get("full_name", ""),
            "email": data.get("email", "") or "",
            "password": data.get("password", ""),
            "password_confirm": data.get("password_confirm", data.get("password", "")),
        }
        form = RegisterForm(form_data)
        if not form.is_valid():
            return JsonResponse({"errors": form.errors}, status=400)

        account = form.save()
        login_account(request, account)
        return JsonResponse(
            {
                "message": "Đăng ký tài khoản thành công.",
                "account": _serialize_account(account),
            },
            status=201,
        )

    fallback_url = reverse("store:index")
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    safe_next = get_safe_next_url(request, next_url, fallback_url)

    if get_current_account(request) is not None:
        return redirect(safe_next)

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            account = form.save()
            login_account(request, account)
            messages.success(
                request,
                f"Tạo tài khoản thành công! Chào mừng {account.display_name}.",
            )
            return redirect(safe_next)
        messages.error(request, "Vui lòng kiểm tra lại thông tin đăng ký.")
    else:
        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form,
            "next": next_url if next_url and safe_next == next_url else "",
        },
    )


@csrf_exempt
@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    """Đăng xuất tài khoản hiện tại — hỗ trợ cả HTML redirect và JSON."""
    logout_account(request)
    if _is_json_request(request):
        return JsonResponse({"message": "Đã đăng xuất thành công."}, status=200)
    messages.success(request, "Bạn đã đăng xuất thành công.")
    return redirect("store:index")


def _update_account_data(account: Account, form_data: dict) -> JsonResponse:
    """Luồng cập nhật dùng chung cho PUT và PATCH sau khi đã chuẩn bị dữ liệu."""
    form = UpdateAccountForm(form_data, instance=account)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    account = form.save()
    Comment.objects.filter(account_id=account.pk).update(
        author_name=account.display_name[:80]
    )
    return JsonResponse(
        {
            "message": "Cập nhật thông tin tài khoản thành công.",
            "account": _serialize_account(account),
        },
        status=200,
    )


@csrf_exempt
@require_http_methods(["GET", "POST", "PUT", "PATCH"])
def me_view(request: HttpRequest) -> HttpResponse:
    """Xem và cập nhật tên tài khoản đang đăng nhập — hỗ trợ cả HTML và JSON."""
    account = get_current_account(request)
    is_html_browser = (
        request.method == "GET"
        and "text/html" in (request.headers.get("Accept") or "").lower()
    ) or (request.method == "POST" and not _is_json_request(request))

    if account is None:
        if is_html_browser:
            messages.warning(request, "Bạn cần đăng nhập để thay đổi thông tin tài khoản.")
            return redirect(f"{reverse('accounts:login')}?next={reverse('accounts:me')}")
        return JsonResponse({"error": "Chưa đăng nhập."}, status=401)

    # Nhánh API JSON: tách rõ GET, PUT (cập nhật toàn bộ) và PATCH (cập nhật một phần)
    if not is_html_browser:
        if request.method == "GET":
            return JsonResponse({"account": _serialize_account(account)}, status=200)

        data, error_response = _parse_json_body(request)
        if error_response is not None:
            return error_response

        if request.method == "PUT":
            # PUT: cập nhật toàn bộ tài nguyên (yêu cầu gửi đủ các trường)
            if "username" not in data or "full_name" not in data:
                return JsonResponse(
                    {"error": "PUT yêu cầu cung cấp đầy đủ 'username' và 'full_name'."},
                    status=400,
                )
            form_data = {
                "username": data["username"],
                "full_name": data["full_name"],
            }
            return _update_account_data(account, form_data)

        if request.method == "PATCH":
            # PATCH: cập nhật một phần (trường không gửi sẽ giữ nguyên giá trị cũ)
            form_data = {
                "username": data.get("username", account.username),
                "full_name": data.get("full_name", account.full_name),
            }
            return _update_account_data(account, form_data)

        # POST dạng JSON: xử lý tương tự PATCH
        form_data = {
            "username": data.get("username", account.username),
            "full_name": data.get("full_name", account.full_name),
        }
        return _update_account_data(account, form_data)

    # Nhánh giao diện Web HTML
    if request.method == "POST":
        form = UpdateAccountForm(request.POST, instance=account)
        if form.is_valid():
            account = form.save()
            Comment.objects.filter(account_id=account.pk).update(
                author_name=account.display_name[:80]
            )
            messages.success(request, "Đã cập nhật tên người dùng thành công.")
            return redirect("accounts:me")
        messages.error(request, "Vui lòng kiểm tra lại thông tin nhập vào.")
    else:
        form = UpdateAccountForm(instance=account)

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "account": account,
        },
    )
