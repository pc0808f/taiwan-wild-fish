#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QR Code 生成模組
"""
import qrcode
from io import BytesIO
from PIL import Image


def generate_qr_code(url: str, size: int = 150) -> Image.Image:
    """
    生成 QR Code 圖片

    Args:
        url: 要編碼的 URL
        size: QR Code 大小（像素）

    Returns:
        PIL Image 物件
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )

    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # 調整大小
    img = img.resize((size, size), Image.Resampling.LANCZOS)

    return img


def generate_qr_code_base64(url: str, size: int = 150) -> str:
    """
    生成 QR Code 並轉為 Base64 字串

    Args:
        url: 要編碼的 URL
        size: QR Code 大小（像素）

    Returns:
        Base64 編碼的字串
    """
    import base64

    img = generate_qr_code(url, size)

    # 轉為 Base64
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()

    return f"data:image/png;base64,{img_str}"


if __name__ == '__main__':
    # 測試
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("🔲 測試 QR Code 生成...")

    test_url = "https://notion.so/fish?id=001"
    qr_img = generate_qr_code(test_url, 150)

    print(f"✓ QR Code 生成成功：{qr_img.size}")
    print(f"✓ URL: {test_url}")

    # 儲存測試
    qr_img.save("test_qr.png")
    print("✓ 已儲存為 test_qr.png")
