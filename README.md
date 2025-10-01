# 台灣野生魚種釣魚蒐集卡專案

這是一個為國小生設計的教學專案，透過釣魚遊戲和蒐集卡片的方式，讓學生認識台灣的野生魚種。

## 專案特色

- 📚 收錄台灣原生魚種和外來種資料
- 🎴 自動生成精美的魚種蒐集卡片
- 🔄 即時預覽與調整功能
- 📱 內建 QR Code 連結詳細介紹
- 🎨 支援自訂配色與版面設定
- 🖼️ 彈性的照片縮放控制

## 專案結構

```
台灣原生魚/
├── card-generator-ui/          # 卡片生成器 Web 應用
│   ├── backend/                # Python FastAPI 後端
│   │   ├── main.py            # API 主程式
│   │   ├── card_generator.py  # 卡片生成核心邏輯
│   │   ├── config.py          # 設定檔
│   │   └── requirements.txt   # Python 套件依賴
│   ├── frontend/              # 前端介面
│   │   ├── index.html         # 主頁面
│   │   ├── css/               # 樣式檔
│   │   └── js/                # JavaScript 程式
│   └── output/                # 輸出資料夾（不納入版控）
└── [魚種資料夾]/              # 各魚種資料
    ├── 說明.txt              # 魚種介紹
    └── 照片.jpg              # 魚種照片
```

## 安裝與執行

### 環境需求

- Python 3.8+
- 現代瀏覽器（Chrome、Firefox、Edge 等）

### 安裝步驟

1. 複製專案：
```bash
git clone https://github.com/your-username/台灣原生魚.git
cd 台灣原生魚/card-generator-ui/backend
```

2. 建立虛擬環境（建議）：
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. 安裝依賴套件：
```bash
pip install -r requirements.txt
```

4. 啟動後端伺服器：
```bash
python main.py
```

5. 開啟瀏覽器訪問：
```
http://localhost:8000
```

## 使用說明

1. **選擇魚種**：從左側清單選擇要生成卡片的魚種
2. **調整設定**：
   - 照片縮放：調整魚種照片大小（50%-150%）
   - 配色方案：選擇原生種/外來種/自訂配色
   - 字型大小：調整標題與內文字型
   - QR Code：設定連結網址
3. **預覽卡片**：中間區域即時顯示卡片效果
4. **批次生成**：右側勾選多個魚種後批次產生卡片

## 魚種資料格式

每個魚種資料夾包含：

**說明.txt**
```
#魚種名稱-科別
學名（拉丁文）
別名、習性、分布、特徵等說明
```

**照片檔**
- 格式：JPG
- 版權：台灣野生魚 攝影林思維（除非特別註明）

## 技術架構

### 後端
- **FastAPI**：現代化的 Python Web 框架
- **Pillow**：圖像處理
- **pydantic**：資料驗證
- **qrcode**：QR Code 生成

### 前端
- 原生 HTML/CSS/JavaScript
- 響應式設計
- Canvas API 用於卡片預覽

## 開發說明

### 修改配色方案

編輯 `backend/config.py` 中的 `COLOR_SCHEMES`：

```python
COLOR_SCHEMES = {
    "native": {
        "gradient_start": "#4FC3F7",
        "gradient_end": "#0288D1",
        "text_color": "#FFFFFF"
    }
}
```

### 調整卡片尺寸

修改 `CARD_SIZES` 設定：

```python
CARD_SIZES = {
    "standard": {
        "width_mm": 63,
        "height_mm": 88,
        "dpi": 300
    }
}
```

## 授權

本專案為教育用途開發。

魚種照片版權：台灣野生魚 攝影林思維（除非特別註明）

## 貢獻

歡迎提交 Issue 或 Pull Request 來改善專案！

## 聯絡資訊

如有任何問題或建議，歡迎透過 GitHub Issues 聯繫。
