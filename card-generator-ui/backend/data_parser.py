#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
魚種資料解析模組
"""
import os
import re
import csv
from pathlib import Path
from typing import List, Dict, Optional
from config import DATA_DIR

# Notion CSV 路徑
NOTION_CSV_PATH = DATA_DIR / 'notion_fish_data.csv'


def load_notion_numbers() -> Dict[str, int]:
    """從 Notion CSV 載入魚種編號對照表"""
    notion_numbers = {}

    if not NOTION_CSV_PATH.exists():
        return notion_numbers

    try:
        with open(NOTION_CSV_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # CSV 欄位：編號, 魚種名稱, 魚種簡稱...
                number = row.get('編號', '').strip()
                fish_name = row.get('魚種名稱', '').strip()

                if number and fish_name:
                    # 建立對照：魚種名稱 -> 編號
                    notion_numbers[fish_name] = int(number)
    except Exception as e:
        print(f"⚠️  讀取 Notion CSV 失敗: {e}")

    return notion_numbers


def get_all_fish_folders() -> List[str]:
    """取得所有魚種資料夾"""
    excluded_folders = {'.git', '.claude', '__pycache__', 'notion', 'card-generator-ui', 'output'}
    folders = []

    for item in os.listdir(DATA_DIR):
        path = DATA_DIR / item
        if path.is_dir() and item not in excluded_folders:
            # 檢查是否有說明.txt
            if (path / '說明.txt').exists():
                folders.append(item)

    return sorted(folders)


def parse_fish_data(folder_name: str, notion_numbers: Dict[str, int] = None) -> Optional[Dict]:
    """解析魚種資料"""
    folder_path = DATA_DIR / folder_name
    txt_file = folder_path / '說明.txt'

    if not txt_file.exists():
        return None

    # 讀取說明檔
    with open(txt_file, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = [line.strip() for line in content.split('\n') if line.strip()]

    # 解析基本資訊
    name = lines[0].replace('#', '').strip() if lines else folder_name
    scientific_name = lines[1] if len(lines) > 1 else ''

    # 判斷分類
    category = '外來種' if '外來種' in name else '原生種'

    # 解析別名
    aliases = ''
    for line in lines:
        if line.startswith('別名：') or line.startswith('別名:'):
            aliases = line.split('：', 1)[-1].split(':', 1)[-1].strip()
            break

    # 尋找所有照片
    photos = []
    for file in sorted(os.listdir(folder_path)):
        if file.lower().endswith(('.jpg', '.jpeg', '.png')):
            photos.append({
                'filename': file,
                'path': str(folder_path / file),
                'relative_path': f"{folder_name}/{file}"
            })

    has_photo = len(photos) > 0
    photo_path = photos[0]['path'] if has_photo else None

    # 生成魚種 ID（使用資料夾名稱的 hash 或序號）
    fish_id = str(abs(hash(folder_name)) % 10000).zfill(4)

    # 簡化名稱（移除科別）
    name_simple = name.split('-')[0] if '-' in name else name
    name_simple = name_simple.replace('（外來種）', '').strip()

    # 取得 Notion 編號
    notion_number = None
    if notion_numbers:
        # 嘗試用資料夾名稱、完整名稱、簡化名稱來查找
        notion_number = (
            notion_numbers.get(folder_name) or
            notion_numbers.get(name) or
            notion_numbers.get(name_simple)
        )

    return {
        'id': fish_id,
        'notion_number': notion_number,  # Notion 編號
        'name': name,
        'name_simple': name_simple,
        'folder': folder_name,
        'category': category,
        'scientific_name': scientific_name,
        'aliases': aliases,
        'has_photo': has_photo,
        'photo_path': photo_path,
        'photos': photos,  # 所有照片列表
        'photo_count': len(photos),  # 照片數量
        'description': content,
        'relative_photo_path': f"{folder_name}/{os.path.basename(photo_path)}" if photo_path else None
    }


def get_all_fishes() -> List[Dict]:
    """取得所有魚種資料"""
    # 載入 Notion 編號對照表
    notion_numbers = load_notion_numbers()

    folders = get_all_fish_folders()
    fishes = []

    for folder in folders:
        fish_data = parse_fish_data(folder, notion_numbers)
        if fish_data:
            fishes.append(fish_data)

    # 依照 Notion 編號排序（若有），否則依照分類和名稱
    fishes.sort(key=lambda x: (
        x['notion_number'] if x['notion_number'] is not None else 9999,
        x['category'],
        x['name']
    ))

    return fishes


def get_fish_by_id(fish_id: str) -> Optional[Dict]:
    """根據 ID 取得魚種資料"""
    fishes = get_all_fishes()
    for fish in fishes:
        if fish['id'] == fish_id:
            return fish
    return None


def get_fish_by_folder(folder_name: str) -> Optional[Dict]:
    """根據資料夾名稱取得魚種資料"""
    return parse_fish_data(folder_name)


if __name__ == '__main__':
    # 強制 UTF-8 輸出
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 測試
    print("🐟 測試魚種資料解析...")
    print()

    fishes = get_all_fishes()
    print(f"總共找到 {len(fishes)} 種魚")
    print()

    # 統計
    native = [f for f in fishes if f['category'] == '原生種']
    alien = [f for f in fishes if f['category'] == '外來種']
    has_photo = [f for f in fishes if f['has_photo']]

    print(f"原生種：{len(native)} 種")
    print(f"外來種：{len(alien)} 種")
    print(f"已有照片：{len(has_photo)} 種")
    print()

    # 顯示前 3 筆
    print("前 3 筆資料：")
    for fish in fishes[:3]:
        print(f"  - {fish['name']} ({fish['scientific_name']})")
        print(f"    ID: {fish['id']}, 分類: {fish['category']}, 照片: {'✓' if fish['has_photo'] else '✗'}")
    print()
