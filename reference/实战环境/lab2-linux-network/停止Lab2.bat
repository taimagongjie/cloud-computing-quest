@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 停止并删除 Lab2 容器...
docker compose down -v
echo 完成。
pause
