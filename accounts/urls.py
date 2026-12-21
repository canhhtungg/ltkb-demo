from django.urls import path

from . import api_views, views

app_name = "accounts"

urlpatterns = [
    path("dang-nhap/", views.login_view, name="login"),
    path("dang-ky/", views.register_view, name="register"),
    path("dang-xuat/", views.logout_view, name="logout"),
    path("tai-khoan/", views.me_view, name="me"),
    path("api/register/", api_views.RegisterAPIView.as_view(), name="api_register"),
    path("api/login/", api_views.LoginAPIView.as_view(), name="api_login"),
    path("api/logout/", api_views.LogoutAPIView.as_view(), name="api_logout"),
    path("api/account/", api_views.AccountProfileAPIView.as_view(), name="api_account"),
]
