from django import template

register = template.Library()

@register.filter(name='vnd')
def vnd(value):
    """
    Định dạng số thành tiền Việt Nam: 1500000 → 1.500.000đ
    """
    if value is None:
        return "0đ"
    try:
        # Chuyển về int để bỏ số lẻ (nếu có)
        value = int(value)
        # Định dạng có dấu chấm ngăn cách hàng nghìn
        formatted = '{:,}'.format(value).replace(',', '.')
        return f"{formatted}đ"
    except (ValueError, TypeError):
        return "0đ"