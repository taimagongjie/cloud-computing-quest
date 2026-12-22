@echo off
chcp 65001 >nul
cd /d "%~dp0lab1-web"
echo ============================================
echo  Lab1 Web 栈: nginx + MySQL + Redis + phpMyAdmin
echo ============================================
echo.
echo [1/3] 启动容器...
docker compose up -d
echo.
echo [2/3] 等待服务就绪...
timeout /t 8 /nobreak >nul
echo.
echo [3/3] 验证服务...
curl --noproxy "*" -s -o nul -w "nginx  http://localhost:8080  -> HTTP %%{http_code}\n" http://localhost:8080
curl --noproxy "*" -s -o nul -w "PMA    http://localhost:8081  -> HTTP %%{http_code}\n" http://localhost:8081
echo.
echo 数据库: MySQL localhost:3306  wsc/Skills39  库 wscdb
echo 缓存:   Redis  localhost:6379
echo.
echo 停止实验室请运行: 停止Lab1.bat
pause
