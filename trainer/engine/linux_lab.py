from __future__ import annotations
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCKER = "docker" if os.name == "nt" else "docker.exe"
TARGET = "gameday-ec2-a1"
LAB_DIR = "/opt/lab"


def run(args, timeout=120):
    try:
        p = subprocess.run([DOCKER, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except Exception as exc:
        return 1, str(exc)


def sh(command, timeout=60):
    return run(["exec", TARGET, "sh", "-c", command], timeout=timeout)


def out(command, timeout=60):
    return sh(command, timeout)[1]


def exists(path):
    return sh(f"test -e {path}")[0] == 0


def content(path):
    return out(f"cat {path} 2>/dev/null")


def container_ready():
    code, output = run(["inspect", "-f", "{{.State.Running}}", TARGET], timeout=30)
    return code == 0 and "true" in output.lower()


def reset():
    if not container_ready():
        return {"ok": False, "error": f"{TARGET} 未运行，请先在赛场点“高可用演示”"}
    sh(f"rm -rf {LAB_DIR} {LAB_DIR}.tar; mkdir -p {LAB_DIR}; echo old > {LAB_DIR}/old.txt; id -u labuser >/dev/null 2>&1 || useradd -m labuser")
    return {"ok": True, "target": TARGET, "lab_dir": LAB_DIR}


def solve_mkdir():
    sh(f"mkdir -p {LAB_DIR}")


def solve_write():
    sh(f"echo linux-ok > {LAB_DIR}/hello.txt")


def solve_append():
    sh(f"echo second-line >> {LAB_DIR}/hello.txt")


def solve_copy():
    sh(f"cp {LAB_DIR}/hello.txt {LAB_DIR}/hello.bak")


def solve_chmod():
    sh(f"chmod 600 {LAB_DIR}/hello.txt")


def solve_link():
    sh(f"ln -sf {LAB_DIR}/hello.txt {LAB_DIR}/hello.link")


def solve_user():
    sh("id -u labuser >/dev/null 2>&1 || useradd -m labuser")


def solve_service():
    sh(f"systemctl is-active gameday > {LAB_DIR}/service.txt")


def solve_restart():
    sh("systemctl restart gameday")
    time.sleep(3)


def solve_health():
    sh(f"curl -s http://127.0.0.1/health > {LAB_DIR}/health.json")


def solve_cache():
    sh("curl -s 'http://127.0.0.1/?key=linux-lab' > /dev/null")
    sh(f"curl -s 'http://127.0.0.1/?key=linux-lab' > {LAB_DIR}/cache.txt")


def solve_grep():
    sh(f"grep -c '\"status\":503' /var/log/efs/access.jsonl > {LAB_DIR}/count503.txt 2>/dev/null || echo 0 > {LAB_DIR}/count503.txt")


def solve_find():
    sh(f"find /var/log -name '*.jsonl' > {LAB_DIR}/find.txt")


def solve_df():
    sh(f"df -h > {LAB_DIR}/df.txt")


def solve_findmnt():
    sh(f"findmnt /var/log/efs > {LAB_DIR}/mount.txt")


def solve_mysql():
    sh(f"mysql -h gameday-rds -ugameday -pGameDay@2026 test -N -e 'select count(*) from RdsKillsTest' > {LAB_DIR}/mysql.txt 2>/dev/null")


def solve_journal():
    sh(f"journalctl -u gameday -n 20 --no-pager > {LAB_DIR}/journal.txt")


def solve_ip():
    sh(f"ip -4 addr show eth0 | grep -o 'inet [0-9.]*' | awk '{{print $2}}' > {LAB_DIR}/ip.txt")


def solve_ps():
    sh(f"ps -ef > {LAB_DIR}/ps.txt")


def solve_free():
    sh(f"free -m > {LAB_DIR}/free.txt")


def solve_tail():
    sh(f"tail -n 3 /var/log/efs/access.jsonl > {LAB_DIR}/tail.txt")


def solve_tar():
    sh(f"tar -cf {LAB_DIR}.tar {LAB_DIR}")


def solve_cleanup():
    sh(f"rm -f {LAB_DIR}/old.txt")


TASKS = [
    {"id": "mkdir", "title": "创建目录", "points": 5, "cmd": f"mkdir -p {LAB_DIR}", "hint": "mkdir -p 目录名", "solve": solve_mkdir,
     "check": lambda: exists(LAB_DIR)},
    {"id": "write", "title": "写入文件", "points": 5, "cmd": f"echo linux-ok > {LAB_DIR}/hello.txt", "hint": "echo 内容 > 文件", "solve": solve_write,
     "check": lambda: content(f"{LAB_DIR}/hello.txt").strip().splitlines()[:1] == ["linux-ok"]},
    {"id": "append", "title": "追加一行", "points": 5, "cmd": f"echo second-line >> {LAB_DIR}/hello.txt", "hint": ">> 是追加，> 是覆盖", "solve": solve_append,
     "check": lambda: "second-line" in content(f"{LAB_DIR}/hello.txt")},
    {"id": "copy", "title": "复制文件", "points": 5, "cmd": f"cp {LAB_DIR}/hello.txt {LAB_DIR}/hello.bak", "hint": "cp 源 目标", "solve": solve_copy,
     "check": lambda: exists(f"{LAB_DIR}/hello.bak") and "linux-ok" in content(f"{LAB_DIR}/hello.bak")},
    {"id": "chmod", "title": "修改权限", "points": 5, "cmd": f"chmod 600 {LAB_DIR}/hello.txt", "hint": "chmod 权限 文件", "solve": solve_chmod,
     "check": lambda: "-rw-------" in out(f"ls -l {LAB_DIR}/hello.txt")},
    {"id": "link", "title": "创建软链接", "points": 5, "cmd": f"ln -sf {LAB_DIR}/hello.txt {LAB_DIR}/hello.link", "hint": "ln -s 源 链接名", "solve": solve_link,
     "check": lambda: "->" in out(f"ls -l {LAB_DIR}/hello.link")},
    {"id": "user", "title": "创建用户", "points": 5, "cmd": "useradd -m labuser", "hint": "useradd -m 用户名", "solve": solve_user,
     "check": lambda: sh("id -u labuser")[0] == 0},
    {"id": "service", "title": "查看服务状态并保存", "points": 5, "cmd": f"systemctl is-active gameday > {LAB_DIR}/service.txt", "hint": "systemctl is-active 服务名", "solve": solve_service,
     "check": lambda: "active" in content(f"{LAB_DIR}/service.txt")},
    {"id": "restart", "title": "重启服务并确认恢复", "points": 5, "cmd": "systemctl restart gameday", "hint": "重启后再用 is-active 确认", "solve": solve_restart,
     "check": lambda: "active" in out("systemctl is-active gameday")},
    {"id": "health", "title": "本机访问健康检查", "points": 5, "cmd": f"curl -s http://127.0.0.1/health > {LAB_DIR}/health.json", "hint": "curl -s 地址", "solve": solve_health,
     "check": lambda: '"status":"ok"' in content(f"{LAB_DIR}/health.json").replace(" ", "")},
    {"id": "cache", "title": "验证数据库缓存命中", "points": 5, "cmd": f"curl -s 'http://127.0.0.1/?key=linux-lab' > {LAB_DIR}/cache.txt", "hint": "同一个 key 访问两次，第二次才是 HIT", "solve": solve_cache,
     "check": lambda: "cache=HIT" in content(f"{LAB_DIR}/cache.txt")},
    {"id": "grep", "title": "统计 503 出现次数", "points": 5, "cmd": f"grep -c '\"status\":503' /var/log/efs/access.jsonl > {LAB_DIR}/count503.txt", "hint": "grep -c 统计匹配行数", "solve": solve_grep,
     "check": lambda: content(f"{LAB_DIR}/count503.txt").strip().isdigit()},
    {"id": "find", "title": "查找日志文件", "points": 5, "cmd": f"find /var/log -name '*.jsonl' > {LAB_DIR}/find.txt", "hint": "find 路径 -name 模式", "solve": solve_find,
     "check": lambda: "access.jsonl" in content(f"{LAB_DIR}/find.txt")},
    {"id": "df", "title": "查看磁盘占用", "points": 5, "cmd": f"df -h > {LAB_DIR}/df.txt", "hint": "df -h", "solve": solve_df,
     "check": lambda: "Filesystem" in content(f"{LAB_DIR}/df.txt")},
    {"id": "mount", "title": "确认 NFS 共享挂载", "points": 5, "cmd": f"findmnt /var/log/efs > {LAB_DIR}/mount.txt", "hint": "findmnt 挂载点", "solve": solve_findmnt,
     "check": lambda: "nfs" in content(f"{LAB_DIR}/mount.txt").lower()},
    {"id": "mysql", "title": "查询数据库行数", "points": 5, "cmd": f"mysql -h gameday-rds -ugameday -pGameDay@2026 test -N -e 'select count(*) from RdsKillsTest' > {LAB_DIR}/mysql.txt", "hint": "mysql -h 主机 -u 用户 -p密码 库 -e 语句", "solve": solve_mysql,
     "check": lambda: content(f"{LAB_DIR}/mysql.txt").strip().isdigit()},
    {"id": "journal", "title": "导出服务日志", "points": 5, "cmd": f"journalctl -u gameday -n 20 --no-pager > {LAB_DIR}/journal.txt", "hint": "journalctl -u 服务名", "solve": solve_journal,
     "check": lambda: "gameday" in content(f"{LAB_DIR}/journal.txt").lower()},
    {"id": "ip", "title": "提取本机 IP", "points": 5, "cmd": f"ip -4 addr show eth0 | grep -o 'inet [0-9.]*' | awk '{{print $2}}' > {LAB_DIR}/ip.txt", "hint": "ip a 看地址，grep+awk 提取", "solve": solve_ip,
     "check": lambda: content(f"{LAB_DIR}/ip.txt").strip().count(".") == 3},
    {"id": "ps", "title": "查看进程列表", "points": 5, "cmd": f"ps -ef > {LAB_DIR}/ps.txt", "hint": "ps -ef", "solve": solve_ps,
     "check": lambda: "Server" in content(f"{LAB_DIR}/ps.txt")},
    {"id": "free", "title": "查看内存", "points": 5, "cmd": f"free -m > {LAB_DIR}/free.txt", "hint": "free -m", "solve": solve_free,
     "check": lambda: "Mem" in content(f"{LAB_DIR}/free.txt")},
    {"id": "tail", "title": "查看日志末尾", "points": 5, "cmd": f"tail -n 3 /var/log/efs/access.jsonl > {LAB_DIR}/tail.txt", "hint": "tail -n 行数 文件", "solve": solve_tail,
     "check": lambda: len(content(f"{LAB_DIR}/tail.txt").strip().splitlines()) >= 1},
    {"id": "tar", "title": "打包目录", "points": 5, "cmd": f"tar -cf {LAB_DIR}.tar {LAB_DIR}", "hint": "tar -cf 包名 目录", "solve": solve_tar,
     "check": lambda: exists(f"{LAB_DIR}.tar")},
    {"id": "cleanup", "title": "删除指定临时文件", "points": 5, "cmd": f"rm -f {LAB_DIR}/old.txt", "hint": "rm -f 文件，只删指定文件，不要用 rm -rf *", "solve": solve_cleanup,
     "check": lambda: not exists(f"{LAB_DIR}/old.txt")},
]

POINTS_OVERRIDE = {"mysql": 8, "cache": 8}
for _task in TASKS:
    _task["points"] = POINTS_OVERRIDE.get(_task["id"], 4)


def task_list():
    return [{"id": t["id"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all():
    if not container_ready():
        return {"score": 0, "max": sum(t["points"] for t in TASKS), "error": f"{TARGET} 未运行，请先在赛场点“高可用演示”", "results": []}
    results = []
    total = 0
    for task in TASKS:
        try:
            ok = bool(task["check"]())
            detail = "通过" if ok else "未满足"
        except Exception as exc:
            ok, detail = False, f"检查异常：{exc}"
        earned = task["points"] if ok else 0
        total += earned
        results.append({"id": task["id"], "title": task["title"], "points": task["points"], "earned": earned, "pass": ok, "detail": detail})
    return {"score": total, "max": sum(t["points"] for t in TASKS), "results": results}


def solve_all():
    for task in TASKS:
        task["solve"]()
        time.sleep(0.3)


if __name__ == "__main__":
    print(json.dumps(check_all(), ensure_ascii=False, indent=2))
