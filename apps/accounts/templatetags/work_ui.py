from django import template

register = template.Library()


@register.filter
def initials(name):
    """Hai chữ cái đầu của hai từ cuối trong họ tên, ví dụ Nguyễn Minh Anh → MA."""
    words = str(name or "").split()
    return "".join(word[0] for word in words[-2:]).upper() or "?"
