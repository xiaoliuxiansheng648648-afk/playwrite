@echo off
chcp 65001 >nul
title 医保结算助手 - 打包工具

echo ========================================
echo   医保结算助手 - Windows EXE 打包脚本
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python！请先安装 Python 3.8+
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [√] Python 已就绪

:: 安装依赖
echo [1/4] 正在安装 Python 依赖...
pip install --upgrade pip -q
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [√] 依赖安装完成

:: 安装 Playwright 浏览器
echo [2/4] 正在安装 Playwright Chromium 浏览器...
python -m playwright install chromium
if %errorlevel% neq 0 (
    echo [错误] 浏览器安装失败
    pause
    exit /b 1
)
echo [√] 浏览器安装完成

:: 复制浏览器文件到项目目录
echo [3/4] 正在复制浏览器文件...

:: 查找 ms-playwright 缓存目录
for /f "tokens=*" %%i in ('python -c "import os; print(os.path.expanduser('~/.cache/ms-playwright'))" 2^>nul') do set PLAYWRIGHT_CACHE=%%i
if not exist "%PLAYWRIGHT_CACHE%" (
    set PLAYWRIGHT_CACHE=%USERPROFILE%\AppData\Local\ms-playwright
)

echo    缓存目录: %PLAYWRIGHT_CACHE%

if not exist "%PLAYWRIGHT_CACHE%" (
    echo [错误] 找不到 Playwright 浏览器缓存目录
    pause
    exit /b 1
)

:: 删除旧的 browsers 文件夹
if exist "browsers" rmdir /s /q "browsers"

:: 复制最新的 chromium 版本
set CHROMIUM_FOUND=0
for /d %%d in ("%PLAYWRIGHT_CACHE%\chromium-*") do (
    if !CHROMIUM_FOUND!==0 (
        echo    找到: %%~nxd
        xcopy "%%d\*" "browsers\%%~nxd\" /E /I /Y /Q >nul
        set CHROMIUM_FOUND=1
    )
)

if %CHROMIUM_FOUND%==0 (
    echo [错误] 未找到 Chromium 浏览器
    pause
    exit /b 1
)
echo [√] 浏览器文件已复制到 browsers\ 目录

:: 打包
echo [4/4] 正在打包 EXE（这个过程可能需要几分钟）...
pyinstaller 医保结算助手.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo   打包完成！
echo   输出目录：dist\医保结算助手\
echo   可执行文件：dist\医保结算助手\医保结算助手.exe
echo ========================================
echo.
pause
