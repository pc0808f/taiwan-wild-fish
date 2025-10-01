@echo off
chcp 65001 >nul
title 安裝依賴套件

echo ============================================================
echo 📦 安裝台灣野生魚種卡片生成器依賴套件
echo ============================================================
echo.

REM 檢查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 找不到 Python，請先安裝 Python 3.9 以上版本
    echo.
    pause
    exit /b 1
)

echo ✓ Python 版本：
python --version
echo.

REM 建立虛擬環境
cd backend
echo 📦 建立虛擬環境...
python -m venv venv
echo.

REM 啟動虛擬環境並安裝套件
echo 📦 安裝套件...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
echo.

echo ============================================================
echo ✅ 安裝完成！
echo ============================================================
echo.
echo 執行「啟動.bat」來啟動系統
echo.

pause
