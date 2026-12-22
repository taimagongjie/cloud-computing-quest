# -*- coding: utf-8 -*-
"""自测 2：验证本地大模型问答 + 重置后的干净状态。"""
import sys
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\Desktop\云计算_备赛资料大全\AI智学台")
import server as S  # noqa

print("########## 重置环境 ##########")
print(S.reset_env("all"))

print("\n########## Linux 目录是否干净 ##########")
r = S.run_linux("ls -b ~/lab && echo '--- 文件数 ---' && find ~/lab -type f | wc -l")
print("exit=%s\n%s" % (r["code"], r["out"]))

print("\n########## AWS 输出是否还有空行 ##########")
r = S.run_aws("aws s3 ls")
print(repr(r["out"]))

print("\n########## 本地大模型问答 ##########")
for q in ["用一句话解释什么是 Docker 镜像和容器的区别",
          "Linux 里怎么查看某个端口被谁占用了？给命令",
          "SQL 里 WHERE 和 HAVING 有什么区别？"]:
    t0 = time.time()
    a = S.ask_ai(q, max_tokens=400)
    print("\n问：%s" % q)
    if a.get("ok"):
        print("模型：%s  用时 %.1fs" % (a["model"], time.time() - t0))
        print(a["text"][:700])
    else:
        print("失败：%s" % a.get("error"))
