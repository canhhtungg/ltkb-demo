from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from store.models import Comment, Product


def _create_headphone_image(path: Path) -> None:
    """Tạo ảnh minh họa sản phẩm 1 (Tai nghe) dạng PNG rõ nét, hoạt động offline."""
    width, height = 800, 600
    img = Image.new("RGB", (width, height), (238, 242, 255))
    draw = ImageDraw.Draw(img)

    # Nền chuyển sắc nhẹ dạng các vòng tròn mềm
    draw.ellipse((-120, -120, 480, 480), fill=(224, 231, 255))
    draw.ellipse((420, 200, 960, 740), fill=(199, 210, 254))

    # Bóng đổ dưới đế
    draw.ellipse((250, 465, 550, 515), fill=(199, 210, 254))

    # Vòm tai nghe (headband)
    draw.arc((215, 110, 585, 480), start=185, end=355, fill=(30, 41, 59), width=26)
    draw.arc((232, 127, 568, 463), start=190, end=350, fill=(79, 70, 229), width=10)

    # Khớp nối 2 bên
    draw.rounded_rectangle((208, 280, 242, 345), radius=10, fill=(51, 65, 85))
    draw.rounded_rectangle((558, 280, 592, 345), radius=10, fill=(51, 65, 85))

    # Chụp tai trái & phải
    draw.rounded_rectangle((175, 315, 265, 455), radius=36, fill=(15, 23, 42))
    draw.rounded_rectangle((245, 325, 285, 445), radius=20, fill=(71, 85, 105))
    draw.rounded_rectangle((535, 315, 625, 455), radius=36, fill=(15, 23, 42))
    draw.rounded_rectangle((515, 325, 555, 445), radius=20, fill=(71, 85, 105))

    # Điểm nhấn LED Indigo trên chụp tai
    draw.rounded_rectangle((193, 355, 210, 415), radius=8, fill=(99, 102, 241))
    draw.rounded_rectangle((590, 355, 607, 415), radius=8, fill=(99, 102, 241))

    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def _create_keyboard_image(path: Path) -> None:
    """Tạo ảnh minh họa sản phẩm 2 (Bàn phím cơ) dạng PNG rõ nét, hoạt động offline."""
    width, height = 800, 600
    img = Image.new("RGB", (width, height), (236, 253, 245))
    draw = ImageDraw.Draw(img)

    # Nền trang trí
    draw.ellipse((420, -140, 940, 380), fill=(209, 250, 229))
    draw.ellipse((-120, 260, 420, 760), fill=(167, 243, 208))

    # Bóng đổ bàn phím
    draw.rounded_rectangle((105, 195, 715, 445), radius=26, fill=(167, 243, 208))

    # Thân bàn phím nhôm tối màu
    draw.rounded_rectangle((95, 180, 705, 430), radius=24, fill=(15, 23, 42))
    draw.rounded_rectangle((110, 195, 690, 415), radius=16, fill=(30, 41, 59))

    # Các hàng phím (keycaps)
    rows = [
        [(122, 162, (16, 185, 129))] + [(170 + i * 44, 208 + i * 44, (248, 250, 252)) for i in range(11)] + [(654, 678, (148, 163, 184))],
        [(122, 180, (203, 213, 225))] + [(188 + i * 44, 226 + i * 44, (248, 250, 252)) for i in range(10)] + [(628, 678, (203, 213, 225))],
        [(122, 194, (203, 213, 225))] + [(202 + i * 44, 240 + i * 44, (248, 250, 252)) for i in range(9)] + [(598, 678, (16, 185, 129))],
        [(122, 214, (203, 213, 225))] + [(222 + i * 44, 260 + i * 44, (248, 250, 252)) for i in range(8)] + [(574, 678, (203, 213, 225))],
        [(122, 174, (203, 213, 225)), (182, 234, (203, 213, 225)), (242, 496, (248, 250, 252)), (504, 556, (203, 213, 225)), (564, 616, (203, 213, 225)), (624, 678, (203, 213, 225))],
    ]

    top = 208
    key_height = 34
    gap = 7
    for row in rows:
        for x1, x2, color in row:
            draw.rounded_rectangle((x1, top, x2, top + key_height), radius=6, fill=color)
        top += key_height + gap

    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


class Command(BaseCommand):
    help = "Nạp sẵn 2 sản phẩm mẫu (kèm ảnh minh họa) và một vài bình luận mẫu."

    def handle(self, *args, **options) -> None:
        media_dir = Path(settings.MEDIA_ROOT) / "products"
        headphone_path = media_dir / "headphone.png"
        keyboard_path = media_dir / "keyboard.png"

        if not headphone_path.exists():
            _create_headphone_image(headphone_path)
        if not keyboard_path.exists():
            _create_keyboard_image(keyboard_path)

        products_data = [
            {
                "name": "Tai nghe chống ồn Studio Pro",
                "price": 2490000,
                "description": (
                    "Tai nghe chụp tai không dây với công nghệ chống ồn chủ động (ANC), "
                    "đệm tai êm ái đeo lâu không đau và thời lượng pin lên đến 40 giờ. "
                    "Phù hợp để học tập, làm việc tập trung và thưởng thức âm nhạc chất lượng cao."
                ),
                "image": "products/headphone.png",
                "comments": [
                    ("Minh Anh", "Âm thanh rất trong, chống ồn tốt khi ngồi làm việc ở quán cà phê."),
                    ("Quốc Bảo", "Đeo khoảng 3-4 tiếng vẫn thấy thoải mái, pin dùng cả tuần mới cần sạc."),
                ],
            },
            {
                "name": "Bàn phím cơ không dây Tactile 75",
                "price": 1850000,
                "description": (
                    "Bàn phím cơ layout 75% nhỏ gọn, khung nhôm chắc chắn, hỗ trợ kết nối "
                    "Bluetooth 5.1 / 2.4GHz / USB-C. Switch tactile gõ đầm tay, hỗ trợ hot-swap "
                    "dễ dàng thay đổi switch theo sở thích cá nhân."
                ),
                "image": "products/keyboard.png",
                "comments": [
                    ("Hoàng Nam", "Cảm giác gõ rất êm và chắc tay, kết nối chuyển đổi giữa laptop và máy bàn nhanh."),
                ],
            },
        ]

        created_products = 0
        created_comments = 0

        for item in products_data:
            product, created = Product.objects.get_or_create(
                name=item["name"],
                defaults={
                    "price": item["price"],
                    "description": item["description"],
                    "image": item["image"],
                },
            )
            if created:
                created_products += 1
            elif not product.image:
                product.image = item["image"]
                product.save(update_fields=["image"])

            if not product.comments.exists():
                for author_name, content in item["comments"]:
                    Comment.objects.create(
                        product=product,
                        author_name=author_name,
                        content=content,
                    )
                    created_comments += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Hoàn tất nạp dữ liệu mẫu: +{created_products} sản phẩm, +{created_comments} bình luận."
            )
        )
