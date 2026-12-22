@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Lab2 Linux 网络服务: SSH + Apache
echo ============================================
docker compose up -d
timeout /t 8 /nobreak >nul
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
echo.
echo SSH: ssh root@localhost -p 2222  (密码: Skills39)
echo Web: http://localhost:8082
echo DNS/NFS 服务见 实战课程.html 与文档学习
pause
