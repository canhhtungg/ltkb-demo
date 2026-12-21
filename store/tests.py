from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import Account

from .models import Comment, Product


class StoreAPITest(TestCase):
    databases = {"default", "accounts"}

    def setUp(self) -> None:
        self.api = APIClient()
        self.product1 = Product.objects.create(
            name="Sản phẩm 1",
            price=1000000,
            description="Mô tả sản phẩm 1",
        )
        self.product2 = Product.objects.create(
            name="Sản phẩm 2",
            price=2000000,
            description="Mô tả sản phẩm 2",
        )
        self.account = Account(
            username="tester",
            full_name="Nguyễn Văn A",
            email="tester@example.com",
        )
        self.account.set_password("Tester@123")
        self.account.save()

    def _login(self) -> None:
        resp = self.api.post(
            reverse("accounts:api_login"),
            data={"username": "tester", "password": "Tester@123"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)

    def test_product_list_and_query_string_filter(self) -> None:
        resp = self.api.get(reverse("store:api_product_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 2)

        filtered = self.api.get(f"{reverse('store:api_product_list')}?q=Sản phẩm 1")
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(len(filtered.data), 1)
        self.assertEqual(filtered.data[0]["name"], "Sản phẩm 1")

    def test_product_detail_200_and_404(self) -> None:
        ok = self.api.get(
            reverse("store:api_product_detail", kwargs={"pk": self.product1.pk})
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data["product"]["name"], "Sản phẩm 1")

        missing = self.api.get(
            reverse("store:api_product_detail", kwargs={"pk": 9999})
        )
        self.assertEqual(missing.status_code, 404)

    def test_comment_create_requires_login_and_valid_content(self) -> None:
        url = reverse("store:api_comment_create", kwargs={"pk": self.product1.pk})

        unauth = self.api.post(url, data={"content": "Chưa đăng nhập"}, format="json")
        self.assertEqual(unauth.status_code, 401)
        self.assertEqual(Comment.objects.count(), 0)

        self._login()

        empty = self.api.post(url, data={"content": "   "}, format="json")
        self.assertEqual(empty.status_code, 400)

        created = self.api.post(url, data={"content": "Sản phẩm rất đẹp!"}, format="json")
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["account_id"], self.account.pk)
        self.assertEqual(created.data["author_name"], "Nguyễn Văn A")

    def test_delete_own_comment_and_reject_others(self) -> None:
        other = Account(username="otheruser", full_name="Người Khác")
        other.set_password("Other@123")
        other.save()

        my_comment = Comment.objects.create(
            product=self.product1,
            account_id=self.account.pk,
            author_name=self.account.display_name,
            content="Bình luận của tôi",
        )
        other_comment = Comment.objects.create(
            product=self.product1,
            account_id=other.pk,
            author_name=other.display_name,
            content="Bình luận của người khác",
        )

        # Chưa đăng nhập -> 401
        unauth = self.api.delete(
            reverse("store:api_comment_detail", kwargs={"pk": my_comment.pk})
        )
        self.assertEqual(unauth.status_code, 401)

        self._login()

        # Xóa bình luận người khác -> 403
        forbidden = self.api.delete(
            reverse("store:api_comment_detail", kwargs={"pk": other_comment.pk})
        )
        self.assertEqual(forbidden.status_code, 403)
        self.assertTrue(Comment.objects.filter(pk=other_comment.pk).exists())

        # Xóa bình luận không tồn tại -> 404
        missing = self.api.delete(
            reverse("store:api_comment_detail", kwargs={"pk": 9999})
        )
        self.assertEqual(missing.status_code, 404)

        # Xóa bình luận của chính mình -> 204
        ok = self.api.delete(
            reverse("store:api_comment_detail", kwargs={"pk": my_comment.pk})
        )
        self.assertEqual(ok.status_code, 204)
        self.assertFalse(Comment.objects.filter(pk=my_comment.pk).exists())
