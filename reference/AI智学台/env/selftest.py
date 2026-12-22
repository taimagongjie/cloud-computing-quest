# -*- coding: utf-8 -*-
"""自测脚本：验证服务端的四个执行通道、安全拦截和健康检查。"""
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\Desktop\云计算_备赛资料大全\AI智学台")
import server as S  # noqa


def show(title, r):
    print("\n===== %s =====" % title)
    print("exit=%s  %sms" % (r.get("code"), r.get("ms")))
    if r.get("out"):
        print("--- stdout ---")
        print(r["out"].rstrip()[:900])
    if r.get("err"):
        print("--- stderr ---")
        print(r["err"].rstrip()[:500])


print("########## 1. 重置三个环境 ##########")
print(json.dumps(S.reset_env("all"), ensure_ascii=False, indent=2))

print("\n########## 2. 健康检查 ##########")
h = S.health()
print(json.dumps(h, ensure_ascii=False, indent=2))

print("\n########## 3. 四科各跑一条 ##########")
show("linux", S.run_linux("ls ~/lab && grep -c ERROR logs/app.log && awk '{print $1}' logs/access.log | sort | uniq -c | sort -rn"))
show("docker", S.run_docker("docker ps --format '{{.Names}} | {{.Status}}' | head -4"))
show("sql", S.run_sql("SELECT COUNT(*) AS 学生数 FROM students; SELECT city, COUNT(*) AS n FROM students GROUP BY city ORDER BY n DESC;"))
show("aws", S.run_aws("aws s3 ls"))

print("\n########## 4. 安全拦截 ##########")
for c in ["rm -rf /", "docker system prune -a", "docker rm -f ai-ollama",
          "DROP DATABASE mysql;", "reboot", "ls -l"]:
    print("%-32s -> %s" % (c, S.check_safety(c) or "放行"))

print("\n########## 5. 中文与编码 ##########")
show("sql 中文别名", S.run_sql("SELECT name AS 姓名, city AS 城市 FROM students LIMIT 3;"))
show("linux 中文", S.run_linux("echo 中文测试 && cat text/notes.txt | head -3"))
