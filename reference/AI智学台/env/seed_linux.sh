#!/usr/bin/env bash
# ============================================================
#  Linux 练习目录 ~/lab —— 每次「重置环境」都会执行这个脚本
#  里面故意放了各种格式的文件，用来练 grep / awk / sed / tar / 权限
# ============================================================
set -e

# 先整个删掉重建，保证每次重置后状态完全一致
rm -rf ~/lab
mkdir -p ~/lab/{logs,data,text,scripts,big,backup}
cd ~/lab

# ---------- 1. 应用日志：练 grep / tail / wc ----------
cat > logs/app.log <<'EOF'
2026-12-01 09:00:01 INFO  服务启动完成，监听 8080
2026-12-01 09:00:05 INFO  数据库连接池初始化 size=10
2026-12-01 09:12:33 WARN  响应耗时 1520ms 超过阈值 1000ms
2026-12-01 09:15:02 ERROR 连接超时 target=10.0.1.25:3306
2026-12-01 09:15:03 ERROR 重试第 1 次失败
2026-12-01 09:15:05 ERROR 重试第 2 次失败
2026-12-01 09:15:08 INFO  重试第 3 次成功
2026-12-01 10:02:11 INFO  用户登录 user=admin ip=192.168.1.10
2026-12-01 10:02:47 WARN  磁盘使用率 85%
2026-12-01 10:30:00 INFO  定时任务开始 backup
2026-12-01 10:31:12 INFO  定时任务完成 backup 耗时 72s
2026-12-01 11:00:00 ERROR 内存不足，进程 OOM 被杀 pid=2317
2026-12-01 11:00:01 WARN  服务自动重启
2026-12-01 11:00:04 INFO  服务恢复完成
2026-12-01 13:20:19 INFO  用户登录 user=ops ip=192.168.1.23
2026-12-01 14:05:55 WARN  证书 30 天后过期
2026-12-01 15:44:02 ERROR 上传失败 file=report.xlsx size=52MB
2026-12-01 16:00:00 INFO  定时任务开始 clean
2026-12-01 16:00:09 INFO  定时任务完成 clean
EOF

# ---------- 2. 访问日志：练 awk 取列 / sort / uniq ----------
cat > logs/access.log <<'EOF'
192.168.1.10 - - [01/Dec/2026:09:00:01] "GET /index.html HTTP/1.1" 200 5120
192.168.1.23 - - [01/Dec/2026:09:00:02] "GET /api/user HTTP/1.1" 200 312
10.0.1.25 - - [01/Dec/2026:09:00:03] "POST /api/login HTTP/1.1" 302 0
192.168.1.10 - - [01/Dec/2026:09:00:04] "GET /static/app.js HTTP/1.1" 200 88412
192.168.1.23 - - [01/Dec/2026:09:00:05] "GET /api/order HTTP/1.1" 500 128
10.0.1.25 - - [01/Dec/2026:09:00:06] "GET /admin HTTP/1.1" 403 199
192.168.1.10 - - [01/Dec/2026:09:00:07] "GET /index.html HTTP/1.1" 200 5120
192.168.1.99 - - [01/Dec/2026:09:00:08] "GET /api/user HTTP/1.1" 200 312
192.168.1.23 - - [01/Dec/2026:09:00:09] "GET /api/order HTTP/1.1" 200 2048
192.168.1.99 - - [01/Dec/2026:09:00:10] "GET /static/app.js HTTP/1.1" 304 0
10.0.1.25 - - [01/Dec/2026:09:00:11] "POST /api/login HTTP/1.1" 200 512
192.168.1.10 - - [01/Dec/2026:09:00:12] "GET /api/user HTTP/1.1" 200 312
192.168.1.23 - - [01/Dec/2026:09:00:13] "GET /api/order HTTP/1.1" 500 128
192.168.1.99 - - [01/Dec/2026:09:00:14] "GET /index.html HTTP/1.1" 200 5120
EOF

# ---------- 3. 数据文件：练 cat / cut / sort / 管道 ----------
cat > data/users.csv <<'EOF'
id,name,city,age
1,zhangwei,weifang,20
2,lina,qingdao,22
3,wangqiang,jinan,19
4,liuyang,weifang,21
5,chenjing,yantai,23
6,zhaolei,qingdao,20
7,sunyue,jinan,22
8,zhoupeng,weifang,19
EOF

cat > data/orders.csv <<'EOF'
1001,weifang,ECS,2,paid
1002,qingdao,RDS,1,paid
1003,jinan,OSS,10,paid
1004,yantai,SLB,2,pending
1005,weifang,ECS,5,paid
1006,qingdao,ACK,1,cancelled
1007,jinan,AS,3,paid
EOF

# ---------- 4. 文本文件：练 sed / less / head / tail ----------
cat > text/notes.txt <<'EOF'
第一行：这是一份练习用的笔记
第二行：port=8080
第三行：port=8081
第四行：server_name=localhost
第五行：root=/var/www/html
第六行：port=8082
第七行：日志路径 /var/log/app.log
第八行：备份目录 /data/backup
EOF

# ---------- 5. 脚本：练 chmod / 执行 ----------
cat > scripts/hello.sh <<'EOF'
#!/usr/bin/env bash
echo "hello, linux"
echo "当前用户：$(whoami)"
echo "当前目录：$(pwd)"
EOF

cat > scripts/check.sh <<'EOF'
#!/usr/bin/env bash
# 检查磁盘和内存
echo "=== 磁盘 ==="
df -h /
echo "=== 内存 ==="
free -h
EOF

# 故意先不给执行权限，练 chmod +x
chmod 644 scripts/hello.sh scripts/check.sh

# ---------- 6. 大文件：练 find -size / du -sh ----------
dd if=/dev/zero of=big/data.bin bs=1M count=6 status=none
dd if=/dev/zero of=big/cache.bin bs=1M count=3 status=none

# ---------- 7. 权限各异的文件：练 ls -l / chmod ----------
echo "机密文件" > text/secret.txt
chmod 600 text/secret.txt
mkdir -p text/private
chmod 700 text/private

# ---------- 8. 软链接：练 ln -s ----------
ln -sfn /var/log ~/lab/logs/system-log-link

# ---------- 9. 一个已经打好的包：练 tar -tzf ----------
tar -czf backup/notes.tar.gz text/notes.txt 2>/dev/null || true

echo "Linux 练习目录已就绪：~/lab"
ls -l ~/lab
