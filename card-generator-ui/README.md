# 🐟 台灣野生魚種卡片生成器 - Web UI 版

網頁版卡片生成系統，提供圖形介面輕鬆生成台灣野生魚種蒐集卡片。

## 功能特色

✅ **直覺的網頁介面**
- 魚種清單瀏覽與搜尋
- 即時預覽卡片效果
- 多選批次生成

✅ **完整的自訂選項**
- 卡片尺寸（標準/大卡）
- 配色方案（依分類/統一/自訂）
- 字型大小調整
- QR Code 設定

✅ **高品質輸出**
- 300 DPI 印刷品質
- JPG/PNG 格式
- A4 列印 PDF（計畫中）

## 系統需求

- Windows 10/11
- Python 3.9 以上
- 現代瀏覽器（Chrome, Edge, Firefox）

## 快速開始

### 方法 1：一鍵啟動（建議）

1. 雙擊 `安裝依賴.bat` 安裝所需套件（首次執行）
2. 雙擊 `啟動.bat` 啟動系統
3. 瀏覽器會自動開啟 http://localhost:8000

### 方法 2：手動安裝

```bash
# 1. 進入後端目錄
cd backend

# 2. 建立虛擬環境
python -m venv venv

# 3. 啟動虛擬環境
venv\Scripts\activate

# 4. 安裝依賴套件
pip install -r requirements.txt

# 5. 啟動伺服器
python main.py
```

## 使用說明

### 1. 選擇魚種

- 在左側清單中勾選想要生成的魚種
- 使用搜尋框快速找到特定魚種
- 使用篩選器顯示原生種或外來種
- 使用「全選」「清除」「反選」快速選擇

### 2. 調整設定

切換到右側設定面板：

**基本設定**
- QR Code 連結：可使用 `{fish_id}` 變數
- 卡片尺寸：標準 (63x88mm) 或大卡 (88x125mm)
- 解析度：建議 300 DPI

**樣式設定**
- 標題大小：24-48pt
- 內容大小：10-20pt
- QR Code 大小：100-200px

### 3. 預覽確認

- 中間區域會顯示當前選中魚種的卡片預覽
- 使用 ← → 按鈕切換不同魚種
- 使用縮放按鈕調整預覽大小

### 4. 生成卡片

- 點擊「生成選中的卡片」批次生成所有選中的魚種
- 點擊「儲存此張」只生成當前預覽的卡片
- 生成完成後點擊「開啟輸出資料夾」查看結果

## 輸出檔案

生成的卡片儲存在：
```
card-generator-ui/
└── output/
    ├── cards/          # 卡片圖檔（JPG/PNG）
    └── pdf/            # 列印 PDF（計畫中）
```

## 專案結構

```
card-generator-ui/
├── backend/              # Python 後端
│   ├── main.py          # FastAPI 主程式
│   ├── config.py        # 設定檔
│   ├── data_parser.py   # 資料解析
│   ├── qr_generator.py  # QR Code 生成
│   └── requirements.txt # Python 套件
│
├── frontend/            # 前端網頁
│   ├── index.html       # 主頁面
│   ├── css/
│   │   └── style.css    # 樣式
│   └── js/
│       ├── app.js       # 主要邏輯
│       └── api.js       # API 呼叫
│
├── output/              # 輸出目錄
├── 啟動.bat             # 啟動腳本
├── 安裝依賴.bat          # 安裝腳本
└── README.md           # 說明文件
```

## API 文件

啟動後可訪問：
- 主頁：http://localhost:8000
- API 文件：http://localhost:8000/docs

## 目前狀態

✅ **已完成**
- 專案架構
- 資料解析
- 網頁介面
- 魚種瀏覽
- 即時預覽（基本版）
- API 架構

⏳ **開發中**
- 卡片生成核心邏輯
- 完整預覽功能
- 照片上傳/替換
- PDF 列印輸出

## 技術架構

**後端**
- FastAPI 0.104+
- Python 3.9+
- Pillow（圖片處理）
- qrcode（QR Code）
- reportlab（PDF，計畫中）

**前端**
- HTML5 + CSS3
- Vanilla JavaScript
- Canvas API（預覽）

## 開發紀錄

- v0.1.0 (2025-10-01)
  - 初始版本
  - 基本架構完成
  - 魚種列表與預覽

## 授權

此工具為「台灣野生魚種教育計畫」專用工具。

## 聯絡方式

如有問題或建議，請聯絡專案負責人。
