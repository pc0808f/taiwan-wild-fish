@echo off
chcp 65001 >nul
title 台灣野生魚種卡片生成器

echo ============================================================
echo 🐟 台灣野生魚種卡片生成器 - Web UI 版
echo ============================================================
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 找不到 Python，請先安裝 Python 3.9 以上版本
    echo.
    pause
    exit /b 1
)

echo ✓ Python 已安裝
echo.

REM 檢查是否已安裝套件
if not exist backend\venv (
    echo 📦 首次執行，正在安裝依賴套件...
    echo.
    cd backend
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    cd ..
    echo.
    echo ✓ 依賴套件安裝完成
    echo.
)

echo 🚀 啟動伺服器...
echo.

REM 啟動 FastAPI 伺服器
cd backend
call venv\Scripts\activate.bat
start http://localhost:8000
python main.py

pause
