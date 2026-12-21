from django import template

register = template.Library()


@register.filter
def vnd(value) -> str:
    """Định dạng số nguyên thành tiền VNĐ (ví dụ: 2490000 -> 2.490.000 ₫)."""
    try:
        amount = int(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{amount:,}".replace(",", ".") + " ₫"
