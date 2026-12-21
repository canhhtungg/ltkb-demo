from django.core.management.base import BaseCommand

from accounts.models import Account


class Command(BaseCommand):
    help = "Tạo tài khoản mẫu trong cơ sở dữ liệu accounts.sqlite3."

    def handle(self, *args, **options) -> None:
        demo_accounts = [
            {
                "username": "demo",
                "full_name": "Người dùng Demo",
                "email": "demo@techselect.local",
                "password": "Demo@12345",
            },
        ]

        created_count = 0
        for item in demo_accounts:
            if not Account.objects.filter(username__iexact=item["username"]).exists():
                account = Account(
                    username=item["username"],
                    full_name=item["full_name"],
                    email=item["email"],
                )
                account.set_password(item["password"])
                account.save()
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Hoàn tất nạp tài khoản mẫu vào accounts.sqlite3: +{created_count} tài khoản."
            )
        )
