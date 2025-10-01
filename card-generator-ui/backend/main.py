#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台灣野生魚種卡片生成器 - FastAPI 後端
"""
import sys
import io
from pathlib import Path
from typing import List, Dict, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# 設定 UTF-8 編碼（不重新包裝 sys.stdout）
# Windows console 會自動處理 UTF-8

# 導入模組
from config import API_HOST, API_PORT, CORS_ORIGINS, DEFAULT_SETTINGS
from data_parser import get_all_fishes, get_fish_by_id
from card_generator import CardGenerator
import base64
from io import BytesIO

# 建立 FastAPI 應用
app = FastAPI(
    title="台灣野生魚種卡片生成器 API",
    description="Web UI 版卡片生成系統",
    version="1.0.0"
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 開發階段允許所有來源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 掛載靜態檔案
frontend_path = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

# 輸出目錄設定
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "cards"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ===== 資料模型 =====

class CardSettings(BaseModel):
    """卡片設定"""
    size: str = "standard"
    dpi: int = 300
    qr_url: str = "https://notion.so/fish?id={fish_id}"
    color_scheme: str = "category"
    title_font_size: int = 64
    content_font_size: int = 36
    qr_size: int = 150
    photo_scale: int = 100  # 照片縮放比例 (50-150%)
    background_colors: Optional[List[str]] = None


class GenerateRequest(BaseModel):
    """卡片生成請求"""
    fish_ids: List[str]
    settings: CardSettings
    output_format: str = "jpg"


# ===== API 端點 =====

@app.get("/")
async def root():
    """首頁"""
    return FileResponse(str(frontend_path / "index.html"))


@app.get("/api/health")
async def health_check():
    """健康檢查"""
    return {"status": "ok", "message": "台灣野生魚種卡片生成器運作中"}


@app.get("/api/fishes")
async def get_fishes():
    """取得所有魚種列表"""
    try:
        fishes = get_all_fishes()

        # 轉換為前端需要的格式
        result = []
        for fish in fishes:
            result.append({
                "id": fish['id'],
                "notion_number": fish.get('notion_number'),  # 新增 Notion 編號
                "name": fish['name'],
                "name_simple": fish['name_simple'],
                "category": fish['category'],
                "scientific_name": fish['scientific_name'],
                "has_photo": fish['has_photo'],
                "photo_count": fish.get('photo_count', 0),  # 新增照片數量
                "photos": fish.get('photos', []),  # 新增照片列表
                "thumbnail": f"/api/photo/{fish['id']}" if fish['has_photo'] else None
            })

        # 返回包含 data 的格式（前端期望）- 使用 JSONResponse 明確返回
        return JSONResponse(content={
            "success": True,
            "total": len(result),
            "data": result
        })

    except Exception as e:
        print(f"❌ 取得魚種列表失敗: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/fishes/{fish_id}")
async def get_fish_detail(fish_id: str):
    """取得特定魚種詳細資料"""
    try:
        fish = get_fish_by_id(fish_id)

        if not fish:
            raise HTTPException(status_code=404, detail="找不到此魚種")

        return {
            "success": True,
            "data": fish
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/photo/{fish_id}")
async def get_photo(fish_id: str, index: Optional[int] = 0):
    """取得魚種照片（支援多照片）"""
    try:
        fish = get_fish_by_id(fish_id)

        if not fish:
            raise HTTPException(status_code=404, detail="找不到此魚種")

        if not fish['has_photo'] or not fish['photos']:
            raise HTTPException(status_code=404, detail="此魚種沒有照片")

        # 確保索引在範圍內
        if index >= len(fish['photos']) or index < 0:
            index = 0

        photo = fish['photos'][index]
        photo_path = Path(photo['path'])

        if not photo_path.exists():
            raise HTTPException(status_code=404, detail="照片檔案不存在")

        return FileResponse(str(photo_path))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/settings")
async def get_settings():
    """取得預設設定"""
    # 動態讀取設定以確保最新值
    import importlib
    import config as cfg
    importlib.reload(cfg)
    return {
        "success": True,
        "data": cfg.DEFAULT_SETTINGS
    }


class PreviewRequest(BaseModel):
    """預覽請求"""
    fish_id: str
    settings: CardSettings
    photo_index: int = 0


@app.post("/api/preview")
async def generate_preview(request: PreviewRequest):
    """生成卡片預覽（返回 Base64）"""
    try:
        fish_id = request.fish_id
        settings = request.settings
        photo_index = request.photo_index

        # 取得魚種資料
        fish = get_fish_by_id(fish_id)

        if not fish:
            raise HTTPException(status_code=404, detail="找不到此魚種")

        # 建立卡片生成器
        generator_settings = {
            'size': settings.size,
            'dpi': settings.dpi,
            'color_scheme': settings.color_scheme,
            'qr_url': settings.qr_url,
            'title_font_size': settings.title_font_size,
            'content_font_size': settings.content_font_size,
            'qr_size': settings.qr_size,
            'photo_scale': settings.photo_scale
        }

        generator = CardGenerator(generator_settings)

        # 準備卡片資料
        fish_data = {
            'id': fish['id'],
            'notion_number': fish.get('notion_number', '?'),
            'name_simple': fish['name_simple'],
            'category': fish['category'],
            'scientific_name': fish.get('scientific_name', ''),
            'aliases': fish.get('aliases', '')
        }

        # 取得照片路徑
        photo_path = None
        if fish['has_photo'] and fish.get('photos'):
            if photo_index < len(fish['photos']):
                photo_path = fish['photos'][photo_index]['path']
            else:
                photo_path = fish['photos'][0]['path']

        # 生成卡片
        card_image = generator.generate_card(fish_data, photo_path)

        # 轉換為 Base64
        buffered = BytesIO()
        card_image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()

        return {
            "success": True,
            "preview_image": f"data:image/png;base64,{img_base64}"
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ 生成預覽失敗: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate")
async def generate_cards(request: GenerateRequest):
    """批次生成卡片"""
    try:
        fish_ids = request.fish_ids
        settings = request.settings
        output_format = request.output_format.upper()

        if not fish_ids:
            raise HTTPException(status_code=400, detail="請至少選擇一個魚種")

        # 建立卡片生成器
        generator_settings = {
            'size': settings.size,
            'dpi': settings.dpi,
            'color_scheme': settings.color_scheme,
            'qr_url': settings.qr_url,
            'title_font_size': settings.title_font_size,
            'content_font_size': settings.content_font_size,
            'qr_size': settings.qr_size,
            'photo_scale': settings.photo_scale
        }

        generator = CardGenerator(generator_settings)

        generated_files = []
        failed_files = []

        # 批次生成卡片
        for fish_id in fish_ids:
            try:
                # 取得魚種資料
                fish = get_fish_by_id(fish_id)

                if not fish:
                    failed_files.append({
                        'fish_id': fish_id,
                        'error': '找不到此魚種'
                    })
                    continue

                # 準備卡片資料
                fish_data = {
                    'id': fish['id'],
                    'notion_number': fish.get('notion_number', '?'),
                    'name_simple': fish['name_simple'],
                    'category': fish['category'],
                    'scientific_name': fish.get('scientific_name', ''),
                    'aliases': fish.get('aliases', '')
                }

                # 取得照片路徑（使用第一張照片）
                photo_path = None
                if fish['has_photo'] and fish.get('photos'):
                    photo_path = fish['photos'][0]['path']

                # 生成卡片
                card_image = generator.generate_card(fish_data, photo_path)

                # 儲存卡片
                filename = f"{fish['name_simple']}_card.{output_format.lower()}"
                output_path = OUTPUT_DIR / filename
                generator.save_card(card_image, str(output_path), output_format)

                generated_files.append({
                    'fish_id': fish_id,
                    'filename': filename,
                    'download_url': f"/api/download/{filename}"
                })

            except Exception as e:
                print(f"❌ 生成卡片失敗 ({fish_id}): {e}")
                failed_files.append({
                    'fish_id': fish_id,
                    'error': str(e)
                })

        return {
            "success": True,
            "message": f"成功生成 {len(generated_files)} 張卡片",
            "total": len(fish_ids),
            "success_count": len(generated_files),
            "failed_count": len(failed_files),
            "generated_files": generated_files,
            "failed_files": failed_files
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ 批次生成失敗: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    """下載生成的卡片檔案"""
    try:
        file_path = OUTPUT_DIR / filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="檔案不存在")

        return FileResponse(
            str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/open-output-folder")
async def open_output_folder():
    """開啟輸出資料夾"""
    try:
        import subprocess
        import platform

        # 確保資料夾存在
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        # 根據作業系統開啟資料夾
        system = platform.system()

        if system == 'Windows':
            subprocess.run(['explorer', str(OUTPUT_DIR)])
        elif system == 'Darwin':  # macOS
            subprocess.run(['open', str(OUTPUT_DIR)])
        else:  # Linux
            subprocess.run(['xdg-open', str(OUTPUT_DIR)])

        return {
            "success": True,
            "message": "已開啟輸出資料夾",
            "path": str(OUTPUT_DIR)
        }

    except Exception as e:
        print(f"❌ 開啟資料夾失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===== 啟動設定 =====

if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("🐟 台灣野生魚種卡片生成器 - Web UI 版")
    print("=" * 60)
    print()
    print(f"📡 API 伺服器啟動中...")
    print(f"🌐 網址：http://{API_HOST}:{API_PORT}")
    print(f"📚 API 文件：http://{API_HOST}:{API_PORT}/docs")
    print()
    print("按 Ctrl+C 停止伺服器")
    print("=" * 60)
    print()

    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,  # 開發模式自動重載
        log_level="info"
    )
