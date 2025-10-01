#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台灣野生魚種卡片生成器
使用 Pillow 完全程式化生成卡片
"""
import sys
import io
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import qrcode
from typing import Dict, Optional

# 強制 UTF-8 輸出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class CardGenerator:
    """卡片生成器"""

    # 卡片尺寸設定（300 DPI）
    CARD_SIZES = {
        'standard': (744, 1039),  # 63mm × 88mm
        'large': (1039, 1476)     # 88mm × 125mm
    }

    # 顏色配置
    COLORS = {
        'native': {
            'gradient_start': (33, 150, 243),   # #2196F3
            'gradient_end': (25, 118, 210),     # #1976D2
            'title_bg': (25, 118, 210),         # #1976D2
            'text': (255, 255, 255)             # White
        },
        'alien': {
            'gradient_start': (255, 152, 0),    # #FF9800
            'gradient_end': (245, 124, 0),      # #F57C00
            'title_bg': (245, 124, 0),          # #F57C00
            'text': (255, 255, 255)             # White
        }
    }

    def __init__(self, settings: Dict):
        """
        初始化卡片生成器

        Args:
            settings: 卡片設定
                - size: 'standard' | 'large'
                - dpi: 解析度（預設 300）
                - color_scheme: 'category' | 'blue' | 'custom'
                - qr_url: QR Code 連結模板
                - title_font_size: 標題字型大小
                - content_font_size: 內容字型大小
                - qr_size: QR Code 大小
        """
        self.settings = settings
        self.size = settings.get('size', 'standard')
        self.dpi = settings.get('dpi', 300)
        self.color_scheme = settings.get('color_scheme', 'category')

        # 卡片尺寸
        self.width, self.height = self.CARD_SIZES[self.size]

        # 載入字型
        self._load_fonts()

    def _load_fonts(self):
        """載入中文字型"""
        try:
            # Windows 微軟正黑體
            font_path = "C:/Windows/Fonts/msjh.ttc"
            font_bold_path = "C:/Windows/Fonts/msjhbd.ttc"

            # 標題字型（粗體）- 魚種名稱
            title_size = self.settings.get('title_font_size', 64)  # 48 → 64
            self.title_font = ImageFont.truetype(font_bold_path, title_size)

            # 大號字型（粗體）- 編號和分類
            self.large_font = ImageFont.truetype(font_bold_path, 36)  # 新增

            # 內容字型（一般）- 學名、別名
            content_size = self.settings.get('content_font_size', 36)  # 調整為 36 避免壓到 QR Code
            self.content_font = ImageFont.truetype(font_path, content_size)

            # 小字型 - QR Code 說明
            self.small_font = ImageFont.truetype(font_path, 24)  # 18 → 24

            # 頁尾字型（較大）
            self.footer_font = ImageFont.truetype(font_path, 32)  # 新增

        except Exception as e:
            print(f"⚠️  無法載入字型，使用預設字型: {e}")
            self.title_font = ImageFont.load_default()
            self.content_font = ImageFont.load_default()
            self.small_font = ImageFont.load_default()

    def _get_colors(self, category: str) -> Dict:
        """
        取得顏色配置

        Args:
            category: '原生種' | '外來種'

        Returns:
            顏色配置字典
        """
        if self.color_scheme == 'category':
            return self.COLORS['native'] if category == '原生種' else self.COLORS['alien']
        elif self.color_scheme == 'blue':
            return self.COLORS['native']
        else:
            # 自訂顏色（從 settings 讀取）
            return self.settings.get('custom_colors', self.COLORS['native'])

    def _draw_gradient_background(self, draw: ImageDraw, colors: Dict):
        """繪製漸層背景"""
        start_color = colors['gradient_start']
        end_color = colors['gradient_end']

        for y in range(self.height):
            # 計算漸層比例
            ratio = y / self.height
            r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
            g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
            b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)

            draw.line([(0, y), (self.width, y)], fill=(r, g, b))

    def _draw_rounded_rectangle(self, draw: ImageDraw, box: tuple, radius: int, fill: tuple):
        """繪製圓角矩形"""
        x1, y1, x2, y2 = box

        # 繪製中間矩形
        draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
        draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)

        # 繪製四個圓角
        draw.pieslice([x1, y1, x1 + radius * 2, y1 + radius * 2], 180, 270, fill=fill)
        draw.pieslice([x2 - radius * 2, y1, x2, y1 + radius * 2], 270, 360, fill=fill)
        draw.pieslice([x1, y2 - radius * 2, x1 + radius * 2, y2], 90, 180, fill=fill)
        draw.pieslice([x2 - radius * 2, y2 - radius * 2, x2, y2], 0, 90, fill=fill)

    def _paste_fish_photo(self, card: Image, photo_path: str, box: tuple):
        """
        貼上魚種照片（含圓角裁切）

        Args:
            card: 卡片圖像
            photo_path: 照片路徑
            box: 照片區域 (x1, y1, x2, y2)
        """
        if not photo_path or not Path(photo_path).exists():
            return

        x1, y1, x2, y2 = box
        box_width = x2 - x1
        box_height = y2 - y1

        # 載入照片
        photo = Image.open(photo_path)

        # 取得照片縮放比例（預設 100% = 1.0，值越大照片看起來越小，值越小照片看起來越大）
        # 50% = 照片放大 2倍（顯示中央 50% 區域）
        # 150% = 照片縮小到 66%（顯示更大範圍）
        photo_scale = self.settings.get('photo_scale', 100) / 100.0
        print(f"🔍 DEBUG: photo_scale = {photo_scale} (原始值: {self.settings.get('photo_scale', 100)})")

        # 計算縮放後的尺寸（photo_scale 越小，照片越大）
        # 反轉縮放邏輯：photo_scale = 50% 時，zoom = 2.0（放大兩倍）
        zoom_factor = 1.0 / photo_scale

        # 調整大小以填滿區域（套用縮放因子）
        img_ratio = photo.width / photo.height
        box_ratio = box_width / box_height

        if img_ratio > box_ratio:
            # 照片較寬，以高度為準
            new_height = int(box_height * zoom_factor)
            new_width = int(new_height * img_ratio)
        else:
            # 照片較高，以寬度為準
            new_width = int(box_width * zoom_factor)
            new_height = int(new_width / img_ratio)

        photo = photo.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 裁切照片中央部分以符合box大小
        if new_width > box_width or new_height > box_height:
            left = (new_width - box_width) // 2 if new_width > box_width else 0
            top = (new_height - box_height) // 2 if new_height > box_height else 0
            photo = photo.crop((left, top, left + box_width, top + box_height))

        # 如果照片比box小，需要居中
        if photo.width < box_width or photo.height < box_height:
            paste_x = x1 + (box_width - photo.width) // 2
            paste_y = y1 + (box_height - photo.height) // 2
        else:
            paste_x = x1
            paste_y = y1

        # 建立圓角遮罩（使用實際照片大小）
        mask = Image.new('L', (photo.width, photo.height), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([(0, 0), (photo.width, photo.height)], radius=20, fill=255)

        # 貼上照片
        card.paste(photo, (paste_x, paste_y), mask)

    def _wrap_text(self, text: str, font: ImageFont, max_width: int) -> list:
        """
        將文字自動換行以符合最大寬度（針對中文優化）

        Args:
            text: 要換行的文字
            font: 字型
            max_width: 最大寬度（像素）

        Returns:
            換行後的文字列表
        """
        # 檢查是否包含別名（有「、」頓號）
        if '、' in text:
            # 分離前綴（如「別名: 」）和實際內容
            if ': ' in text or '：' in text:
                prefix = text.split(':', 1)[0] + ': ' if ':' in text else text.split('：', 1)[0] + '：'
                content = text.split(':', 1)[1].strip() if ':' in text else text.split('：', 1)[1].strip()
            else:
                prefix = ""
                content = text

            # 按頓號分割別名
            items = [item.strip() for item in content.split('、')]
            lines = []
            current_line = prefix if prefix else ""

            temp_img = Image.new('RGB', (1, 1))
            temp_draw = ImageDraw.Draw(temp_img)

            for i, item in enumerate(items):
                separator = '、' if i < len(items) - 1 else ''
                test_line = current_line + item + separator

                bbox = temp_draw.textbbox((0, 0), test_line, font=font)
                text_width = bbox[2] - bbox[0]

                if text_width <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.rstrip('、'))
                    current_line = item + separator

            if current_line:
                lines.append(current_line.rstrip('、'))

            return lines if lines else [text]
        else:
            # 一般文字，按空格分割
            words = text.split()
            lines = []
            current_line = ""

            temp_img = Image.new('RGB', (1, 1))
            temp_draw = ImageDraw.Draw(temp_img)

            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                bbox = temp_draw.textbbox((0, 0), test_line, font=font)
                text_width = bbox[2] - bbox[0]

                if text_width <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word

            if current_line:
                lines.append(current_line)

            return lines if lines else [text]

    def _generate_qr_code(self, fish_id: str) -> Image:
        """
        生成 QR Code

        Args:
            fish_id: 魚種 ID

        Returns:
            QR Code 圖像
        """
        # 取得 QR Code 連結模板
        qr_url_template = self.settings.get('qr_url', 'https://notion.so/fish?id={fish_id}')
        qr_url = qr_url_template.replace('{fish_id}', fish_id)

        # 生成 QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=2,
        )
        qr.add_data(qr_url)
        qr.make(fit=True)

        qr_image = qr.make_image(fill_color="black", back_color="white")

        # 調整大小
        qr_size = self.settings.get('qr_size', 150)
        qr_image = qr_image.resize((qr_size, qr_size), Image.Resampling.LANCZOS)

        return qr_image

    def generate_card(self, fish_data: Dict, photo_path: Optional[str] = None) -> Image:
        """
        生成單張卡片

        Args:
            fish_data: 魚種資料
                - id: 魚種 ID
                - notion_number: Notion 編號
                - name_simple: 魚種名稱
                - category: 分類（原生種/外來種）
                - scientific_name: 學名
                - aliases: 別名
            photo_path: 照片路徑

        Returns:
            PIL Image 物件
        """
        # 建立空白卡片
        card = Image.new('RGB', (self.width, self.height), 'white')
        draw = ImageDraw.Draw(card)

        # 取得顏色配置
        colors = self._get_colors(fish_data['category'])

        # 1. 繪製漸層背景
        self._draw_gradient_background(draw, colors)

        # 2. 繪製標題區（頂部 100px）
        title_height = 100
        draw.rectangle([0, 0, self.width, title_height], fill=colors['title_bg'])

        # 繪製編號（左側）- 使用大字型
        notion_number = fish_data.get('notion_number', '?')
        number_text = f"No.{notion_number}"
        draw.text((30, 32), number_text, fill=colors['text'], font=self.large_font)

        # 繪製魚種名稱（水平和垂直都置中）
        fish_name = fish_data['name_simple']
        title_center_x = self.width // 2
        title_center_y = title_height // 2
        draw.text(
            (title_center_x, title_center_y),
            fish_name,
            fill=colors['text'],
            font=self.title_font,
            anchor='mm'  # middle-middle：水平和垂直都置中
        )

        # 繪製分類標籤（右側）- 使用大字型，精確置中
        category = fish_data['category']
        category_box_width = 130
        category_box_height = 44
        category_x = self.width - category_box_width - 30
        category_y = (title_height - category_box_height) // 2

        draw.rounded_rectangle(
            [(category_x, category_y), (category_x + category_box_width, category_y + category_box_height)],
            radius=20,
            fill=(255, 255, 255, 128)
        )

        # 使用 anchor='mm' 來實現完美置中
        center_x = category_x + category_box_width // 2
        center_y = category_y + category_box_height // 2

        draw.text(
            (center_x, center_y),
            category,
            fill=(0, 0, 0),
            font=self.large_font,
            anchor='mm'  # middle-middle：水平和垂直都置中
        )

        # 3. 繪製照片區（中間主要區域）
        photo_top = title_height + 30
        photo_bottom = self.height - 350
        photo_box = (40, photo_top, self.width - 40, photo_bottom)

        # 繪製白色背景
        self._draw_rounded_rectangle(draw, photo_box, 20, (255, 255, 255))

        # 貼上照片
        print(f"🔍 DEBUG generate_card: photo_path = {photo_path}")
        if photo_path:
            print(f"🔍 DEBUG: Calling _paste_fish_photo")
            self._paste_fish_photo(card, photo_path, photo_box)
        else:
            print(f"🔍 DEBUG: photo_path is None, skipping photo")

        # 4. 繪製資訊區（增加高度以容納換行文字）
        info_top = photo_bottom + 30
        info_height = 200  # 150 → 200

        # 5. 繪製 QR Code 區（縮小並移到右下角，避開文字）
        qr_image = self._generate_qr_code(fish_data['id'])

        # QR Code 放在資訊區右下角
        qr_x = self.width - qr_image.width - 30
        qr_y = info_top + 60  # 下移，避開文字
        card.paste(qr_image, (qr_x, qr_y))

        # QR Code 說明文字（放在 QR 下方）
        qr_text_y = qr_y + qr_image.height + 5
        draw.text(
            (qr_x + 10, qr_text_y),
            "掃描查看詳情",
            fill=colors['text'],
            font=self.small_font
        )

        # 文字區域的最大寬度（扣除 QR Code 區域和更多間距）
        text_max_width = qr_x - 70  # 60 → 70，增加間距

        # 學名（使用較大字型，自動換行，上移）
        scientific_name = fish_data.get('scientific_name', '')
        current_y = info_top + 5  # 10 → 5，稍微上移
        if scientific_name:
            lines = self._wrap_text(f"學名: {scientific_name}", self.content_font, text_max_width)
            for line in lines:
                draw.text(
                    (50, current_y),
                    line,
                    fill=colors['text'],
                    font=self.content_font
                )
                current_y += 40  # 45 → 40，減少行距

        # 別名（使用較大字型，自動換行）
        aliases = fish_data.get('aliases', '')
        if aliases:
            lines = self._wrap_text(f"別名: {aliases}", self.content_font, text_max_width)
            for line in lines:
                draw.text(
                    (50, current_y),
                    line,
                    fill=colors['text'],
                    font=self.content_font
                )
                current_y += 40  # 45 → 40，減少行距

        # 6. 繪製頁尾（白色半透明背景條 + 文字垂直置中）
        footer_y = self.height - 60
        footer_height = 50

        # 繪製白色半透明背景條
        overlay = Image.new('RGBA', (self.width, footer_height), (255, 255, 255, 128))
        card_rgba = card.convert('RGBA')
        card_rgba.paste(overlay, (0, footer_y), overlay)
        card = card_rgba.convert('RGB')
        draw = ImageDraw.Draw(card)

        # 繪製頁尾文字（移除 emoji，使用「攝影」，文字垂直置中）
        footer_text = "台灣野生魚  攝影：林思維"
        bbox = draw.textbbox((0, 0), footer_text, font=self.footer_font)
        text_height = bbox[3] - bbox[1]

        # 垂直置中
        text_y = footer_y + (footer_height - text_height) // 2 - bbox[1]

        draw.text(
            (50, text_y),
            footer_text,
            fill=(0, 0, 0),  # 黑色文字
            font=self.footer_font
        )

        return card

    def save_card(self, image: Image, output_path: str, format: str = 'PNG'):
        """
        儲存卡片

        Args:
            image: 卡片圖像
            output_path: 輸出路徑
            format: 格式 (PNG/JPG)
        """
        # 確保輸出目錄存在
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # 儲存
        if format.upper() == 'JPG':
            # JPG 不支援透明度，轉換為 RGB
            if image.mode == 'RGBA':
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                rgb_image.paste(image, mask=image.split()[3])
                rgb_image.save(output_path, 'JPEG', quality=95, dpi=(self.dpi, self.dpi))
            else:
                image.save(output_path, 'JPEG', quality=95, dpi=(self.dpi, self.dpi))
        else:
            image.save(output_path, 'PNG', dpi=(self.dpi, self.dpi))

        print(f"✓ 卡片已儲存: {output_path}")


# 測試代碼
if __name__ == '__main__':
    # 測試生成單張卡片
    settings = {
        'size': 'standard',
        'dpi': 300,
        'color_scheme': 'category',
        'qr_url': 'https://notion.so/fish?id={fish_id}',
        'title_font_size': 64,
        'content_font_size': 36,  # 學名別名字型大小（避免壓到 QR Code）
        'qr_size': 150
    }

    fish_data = {
        'id': '0001',
        'notion_number': 1,
        'name_simple': '七星鱧',
        'category': '原生種',
        'scientific_name': 'Channa asiatica',
        'aliases': '月鱧、姑呆、台灣鱧'
    }

    generator = CardGenerator(settings)
    card = generator.generate_card(fish_data)
    generator.save_card(card, 'test_card.png')
    print("✓ 測試卡片生成完成")
