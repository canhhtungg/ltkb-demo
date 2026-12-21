from django.urls import path

from . import api_views, views

app_name = "store"

urlpatterns = [
    path("", views.product_list, name="index"),
    path("san-pham/<int:pk>/", views.product_detail, name="product_detail"),
    path("binh-luan/<int:pk>/", views.delete_comment, name="delete_comment"),
    path("api/products/", api_views.ProductListAPIView.as_view(), name="api_product_list"),
    path("api/products/<int:pk>/", api_views.ProductDetailAPIView.as_view(), name="api_product_detail"),
    path(
        "api/products/<int:pk>/comments/",
        api_views.ProductCommentCreateAPIView.as_view(),
        name="api_comment_create",
    ),
    path(
        "api/comments/<int:pk>/",
        api_views.CommentDetailAPIView.as_view(),
        name="api_comment_detail",
    ),
]
