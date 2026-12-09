"""Gửi phiếu văn bản UTF-8 tới hàng đợi IPP do quản trị cấu hình."""
import struct
from http.client import HTTPConnection, HTTPSConnection
from urllib.parse import urlsplit
from uuid import uuid4

from django.core.exceptions import ValidationError


def attribute(tag, name, value):
    name = name.encode()
    value = value.encode()
    return bytes([tag]) + struct.pack(">H", len(name)) + name + struct.pack(">H", len(value)) + value


def print_slip(uri, title, content):
    target = urlsplit(uri)
    if target.scheme not in ("ipp", "ipps") or not target.hostname or target.username:
        raise ValidationError("Kiểm tra URI hàng đợi IPP của bếp.")
    request_id = uuid4().int % 2147483647 + 1
    # IPP/1.1 Print-Job, nhóm thuộc tính thao tác, tiếp theo là tài liệu.
    packet = struct.pack(">BBHI", 1, 1, 2, request_id) + b"\x01"
    packet += attribute(0x47, "attributes-charset", "utf-8")
    packet += attribute(0x48, "attributes-natural-language", "vi")
    packet += attribute(0x45, "printer-uri", uri)
    packet += attribute(0x42, "job-name", title)
    packet += attribute(0x49, "document-format", "text/plain")
    packet += b"\x03" + content.encode()
    transport = HTTPSConnection if target.scheme == "ipps" else HTTPConnection
    client = transport(target.hostname, target.port or 631, timeout=5)
    try:
        client.request("POST", target.path or "/", packet, {"Content-Type": "application/ipp"})
        response = client.getresponse()
        header = response.read(8)
        if response.status != 200 or len(header) != 8:
            raise ValidationError("Chưa xác nhận được phiếu. Kiểm tra hàng đợi in trước khi gửi lại.")
        _, _, status, echoed = struct.unpack(">BBHI", header)
        if status > 0xff or echoed != request_id:
            raise ValidationError("Hàng đợi chưa xác nhận phiếu. Kiểm tra máy in bếp.")
    finally:
        client.close()
