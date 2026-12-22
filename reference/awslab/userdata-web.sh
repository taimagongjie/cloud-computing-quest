#!/bin/bash
# 任务 02 用的开机脚本（User-Data）：开机自动装 Web 服务并起首页
yum install -y httpd
systemctl enable --now httpd
echo "<h1>app-web-1 hello</h1>" > /var/www/html/index.html
