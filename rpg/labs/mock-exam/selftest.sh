#!/bin/bash
# 在服务器上自检模拟环境（先完成部署）
cd "$(dirname "$0")"

echo "== 1) 进程 =="
pgrep -af server.py || echo "server.py 未运行"

echo "== 2) 健康检查 =="
curl -s -o /dev/null -w "/health -> %{http_code}\n" http://localhost:8080/health || true

echo "== 3) 数据库 =="
python3 - <<'PY'
import sqlite3
con = sqlite3.connect("test.db")
try:
    rows = con.execute("select count(*) from RdsKillsTest").fetchone()[0]
    print(f"RdsKillsTest 表存在，共 {rows} 行")
except Exception as e:
    print("数据库检查失败：", e)
PY

echo "== 4) 日志 =="
tail -3 logs/server.log 2>/dev/null || echo "暂无日志"

echo "== 5) 并发 30（应出现 200 与 503）=="
tmp=$(mktemp)
for i in $(seq 1 30); do
  curl -s -o /dev/null -w "%{http_code}\n" "http://localhost:8080/?id=t$i" >> "$tmp" &
done
wait
sort "$tmp" | uniq -c
rm -f "$tmp"

echo "== 6) 数据库加速（同一 id 两次耗时）=="
for n in 1 2; do
  curl -s -o /dev/null -w "第 $n 次 ?id=cache1 耗时 %{time_total}s\n" "http://localhost:8080/?id=cache1"
done
