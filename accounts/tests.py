import gzip
import json

from django.db import connections
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from .auth import SESSION_KEY
from .models import Account


class AccountsAPITest(TestCase):
    databases = {"default", "accounts"}

    def setUp(self) -> None:
        self.api = APIClient()
        self.account = Account(
            username="minhson",
            full_name="Minh Sơn",
            email="minhson@example.com",
        )
        self.account.set_password("Secret@123")
        self.account.save()

    def test_account_table_lives_only_in_accounts_database(self) -> None:
        accounts_tables = connections["accounts"].introspection.table_names()
        default_tables = connections["default"].introspection.table_names()
        self.assertIn("accounts_account", accounts_tables)
        self.assertNotIn("accounts_account", default_tables)
        self.assertTrue(Account.objects.using("accounts").filter(username="minhson").exists())

    def test_register_hashes_password_and_returns_id(self) -> None:
        resp = self.api.post(
            reverse("accounts:api_register"),
            data={
                "username": "newuser",
                "full_name": "Người Mới",
                "email": "new@example.com",
                "password": "Password@123",
                "password_confirm": "Password@123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertIn("id", resp.data["account"])
        self.assertNotIn("password", resp.data["account"])

        created = Account.objects.get(username="newuser")
        self.assertNotEqual(created.password, "Password@123")
        self.assertTrue(created.check_password("Password@123"))
        self.assertEqual(self.api.session.get(SESSION_KEY), created.pk)

    def test_register_rejects_duplicate_username_and_mismatched_password(self) -> None:
        resp = self.api.post(
            reverse("accounts:api_register"),
            data={
                "username": "minhson",
                "password": "Password@123",
                "password_confirm": "Different@123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("username", resp.data)

    def test_login_success_wrong_password_and_inactive(self) -> None:
        wrong = self.api.post(
            reverse("accounts:api_login"),
            data={"username": "minhson", "password": "wrong"},
            format="json",
        )
        self.assertEqual(wrong.status_code, 401)

        ok = self.api.post(
            reverse("accounts:api_login"),
            data={"username": "minhson", "password": "Secret@123"},
            format="json",
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data["account"]["username"], "minhson")
        self.assertIn("sessionid", ok.cookies)

        self.account.is_active = False
        self.account.save(update_fields=["is_active"])
        inactive = self.api.post(
            reverse("accounts:api_login"),
            data={"username": "minhson", "password": "Secret@123"},
            format="json",
        )
        self.assertEqual(inactive.status_code, 403)

    def test_account_profile_get_put_patch_and_logout(self) -> None:
        self.assertEqual(self.api.get(reverse("accounts:api_account")).status_code, 401)

        login_resp = self.api.post(
            reverse("accounts:api_login"),
            data={"username": "minhson", "password": "Secret@123"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, 200)

        # GET /api/account/ -> 200
        me = self.api.get(reverse("accounts:api_account"))
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["account"]["username"], "minhson")

        # PUT thiếu trường -> 400
        bad_put = self.api.put(
            reverse("accounts:api_account"),
            data={"username": "minhson_put"},
            format="json",
        )
        self.assertEqual(bad_put.status_code, 400)

        # PUT đủ trường -> 200
        ok_put = self.api.put(
            reverse("accounts:api_account"),
            data={"username": "minhson_put", "full_name": "Sơn PUT"},
            format="json",
        )
        self.assertEqual(ok_put.status_code, 200)
        self.assertEqual(ok_put.data["account"]["username"], "minhson_put")
        self.assertEqual(ok_put.data["account"]["full_name"], "Sơn PUT")

        # PATCH chỉ gửi 1 trường -> 200, giữ nguyên full_name
        ok_patch = self.api.patch(
            reverse("accounts:api_account"),
            data={"username": "minhson_patch"},
            format="json",
        )
        self.assertEqual(ok_patch.status_code, 200)
        self.assertEqual(ok_patch.data["account"]["username"], "minhson_patch")
        self.assertEqual(ok_patch.data["account"]["full_name"], "Sơn PUT")

        # POST /api/logout/ -> 200, sau đó GET /api/account/ -> 401
        out = self.api.post(reverse("accounts:api_logout"))
        self.assertEqual(out.status_code, 200)
        self.assertEqual(self.api.get(reverse("accounts:api_account")).status_code, 401)


class GzipJsonRequestMiddlewareTest(TestCase):
    databases = {"default", "accounts"}

    def setUp(self) -> None:
        self.api = APIClient()
        self.account = Account(
            username="gzipuser",
            full_name="Gzip User",
            email="gzip@example.com",
        )
        self.account.set_password("Secret@123")
        self.account.save()

    def test_drf_endpoint_accepts_gzip_json_request(self) -> None:
        payload = gzip.compress(
            json.dumps({"username": "gzipuser", "password": "Secret@123"}).encode("utf-8")
        )
        resp = self.api.post(
            reverse("accounts:api_login"),
            data=payload,
            content_type="application/json",
            HTTP_CONTENT_ENCODING="gzip",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["account"]["username"], "gzipuser")

    def test_django_json_view_accepts_gzip_json_request(self) -> None:
        payload = gzip.compress(
            json.dumps({"username": "gzipuser", "password": "Secret@123"}).encode("utf-8")
        )
        resp = self.client.post(
            reverse("accounts:login"),
            data=payload,
            content_type="application/json",
            HTTP_CONTENT_ENCODING="gzip",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["account"]["username"], "gzipuser")

    def test_invalid_gzip_payload_returns_400(self) -> None:
        resp = self.api.post(
            reverse("accounts:api_login"),
            data=b"not-valid-gzip-bytes",
            content_type="application/json",
            HTTP_CONTENT_ENCODING="gzip",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.json())

    @override_settings(GZIP_JSON_MAX_DECOMPRESSED_BYTES=64)
    def test_oversized_gzip_payload_returns_413(self) -> None:
        large_json = json.dumps({"username": "gzipuser", "password": "A" * 500}).encode("utf-8")
        payload = gzip.compress(large_json)
        resp = self.api.post(
            reverse("accounts:api_login"),
            data=payload,
            content_type="application/json",
            HTTP_CONTENT_ENCODING="gzip",
        )
        self.assertEqual(resp.status_code, 413)
        self.assertIn("error", resp.json())
