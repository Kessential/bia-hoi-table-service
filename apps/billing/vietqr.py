"""VietQR chuyển khoản nội bộ. Tạo ảnh ngay trên máy thu ngân."""

import re
from binascii import crc_hqx

from django.core.exceptions import ValidationError

from .vendor.qrencoder import QRCode, QRErrorCorrectLevel


def tlv(tag, value):
    return f"{tag}{len(value):02d}{value}"


def payload(bin_code, account, amount, reference):
    if (
        not re.fullmatch(r"[0-9]{6}", bin_code)
        or not re.fullmatch(r"[0-9]{1,19}", account)
        or not 0 < amount <= 999999999999
        or not re.fullmatch(r"[A-Za-z0-9 -]{1,40}", reference)
    ):
        raise ValidationError("Kiểm tra cấu hình nhận VietQR, nội dung và số tiền chuyển khoản.")
    beneficiary = tlv("00", bin_code) + tlv("01", account)
    merchant = tlv("00", "A000000727") + tlv("01", beneficiary) + tlv("02", "QRIBFTTA")
    data = (
        "000201010212"
        + tlv("38", merchant)
        + "5303704"
        + tlv("54", str(amount))
        + "5802VN"
        + tlv("62", tlv("08", reference))
        + "6304"
    )
    return data + f"{crc_hqx(data.encode('ascii'), 0xFFFF):04X}"


def svg(data):
    code = QRCode(None, QRErrorCorrectLevel.M)
    code.addData(data)
    code.make()
    size = code.moduleCount + 8
    squares = "".join(
        f"M{x + 4} {y + 4}h1v1h-1z"
        for y, row in enumerate(code.modules)
        for x, filled in enumerate(row)
        if filled
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="white"/><path d="{squares}"/></svg>'
    )
