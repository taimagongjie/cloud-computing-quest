@echo off
chcp 65001 >nul
cd /d "%~dp0lab1-web"
echo 停止并删除 Lab1 容器与数据卷...
docker compose down -v
echo 完成。
pause
