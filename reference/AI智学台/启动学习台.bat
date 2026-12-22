@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 本地 AI 智学台

echo ============================================================
echo   本地 AI 智学台   Linux / Docker / AWS / SQL
echo ============================================================
echo.

echo [1/3] 检查 Docker...
docker info >nul 2>nul
if errorlevel 1 (
  echo.
  echo   [错误] Docker 没启动。
  echo   请先打开 Docker Desktop，等左下角变成绿色，再双击本脚本。
  echo.
  pause
  exit /b 1
)

echo       启动练习容器...
docker start ai-ollama >nul 2>nul
docker start lc-mysql >nul 2>nul
docker start lc-localstack >nul 2>nul
echo       完成

echo [2/3] 找 Python...
set "PY="
if exist "D:\python310\python.exe" set "PY=D:\python310\python.exe"
if defined PY goto :found
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto :found
where python >nul 2>nul
if not errorlevel 1 set "PY=python"
if defined PY goto :found
echo.
echo   [错误] 找不到 Python，请先安装 Python 3.8 或更高版本。
echo.
pause
exit /b 1

:found
echo       使用 %PY%

echo [3/3] 启动服务，浏览器会自动打开...
echo       关掉这个窗口就等于关掉服务。
echo.
%PY% server.py %*

echo.
echo 服务已停止。
pause
