#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置檔案
"""
import os
from pathlib import Path

# 專案根目錄
BASE_DIR = Path(__file__).parent.parent.parent

# 資料目錄
DATA_DIR = BASE_DIR

# 輸出目錄
OUTPUT_DIR = Path(__file__).parent.parent / "output"
CARDS_OUTPUT_DIR = OUTPUT_DIR / "cards"
PDF_OUTPUT_DIR = OUTPUT_DIR / "pdf"

# 確保輸出目錄存在
CARDS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PDF_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 卡片設定
CARD_SIZES = {
    "standard": {
        "width_mm": 63,
        "height_mm": 88,
        "dpi": 300
    },
    "large": {
        "width_mm": 88,
        "height_mm": 125,
        "dpi": 300
    }
}

# 配色方案
COLOR_SCHEMES = {
    "native": {
        "gradient_start": "#4FC3F7",
        "gradient_end": "#0288D1",
        "text_color": "#FFFFFF"
    },
    "alien": {
        "gradient_start": "#FFB74D",
        "gradient_end": "#F57C00",
        "text_color": "#FFFFFF"
    },
    "blue": {
        "gradient_start": "#42A5F5",
        "gradient_end": "#1976D2",
        "text_color": "#FFFFFF"
    }
}

# 預設設定
DEFAULT_SETTINGS = {
    "size": "standard",
    "dpi": 300,
    "qr_url": "https://notion.so/fish?id={fish_id}",
    "color_scheme": "category",  # "category", "blue", "custom"
    "title_font_size": 64,  # 魚種名稱字型
    "content_font_size": 36,  # 學名別名字型
    "qr_size": 120,  # 150 → 120（縮小以避免遮擋文字）
    "photo_scale": 100,  # 照片縮放比例 (50-150%)
    "background_colors": None  # 使用 color_scheme 時為 None

}

# API 設定
API_HOST = "0.0.0.0"
API_PORT = 8000

# CORS 設定
CORS_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
