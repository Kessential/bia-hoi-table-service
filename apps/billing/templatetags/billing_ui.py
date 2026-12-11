from django import template

register = template.Library()


@register.filter
def vnd(amount):
    """Số tiền VND nguyên, dấu chấm ngăn cách hàng nghìn: 1033182 → 1.033.182, âm dùng dấu trừ."""
    if amount is None or amount == "":
        return ""
    value = int(amount)
    text = f"{abs(value):,}".replace(",", ".")
    return f"−{text}" if value < 0 else text
