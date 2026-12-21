from __future__ import annotations
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "docker_lab"
STATE_DIR = ROOT / "runtime" / "docker-lab"
EVIDENCE = STATE_DIR / "evidence"
BIND_DIR = STATE_DIR / "bind"
DOCKER = "docker" if os.name == "nt" else "docker.exe"
PREFIX = "dl-"
CONTAINERS = ["dl-hello", "dl-web", "dl-env", "dl-restart", "dl-limit", "dl-volc", "dl-bind", "dl-net-a", "dl-net-b", "dl-bridge-a", "dl-bridge-b", "dl-health", "dl-temp"]
IMAGES = ["dl-alpine:v1", "dl-app:1.0", "dl-multi:1.0", "dl-commit:1.0", "dl-loaded:1.0"]


def run(args, timeout=180):
    try:
        p = subprocess.run([DOCKER, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except Exception as exc:
        return 1, str(exc)


def host_path(path):
    """Windows 版 docker.exe 只接受 Windows 路径；WSL 内需把 /mnt/x 转换成 X:\\。"""
    text = str(path)
    if os.name == "nt":
        return text
    if text.startswith("/mnt/") and len(text) > 6:
        drive = text[5].upper()
        return f"{drive}:\\" + text[7:].replace("/", "\\")
    return text


def inspect(kind, name):
    code, output = run(["inspect", "--type", kind, name], timeout=40)
    if code:
        return None
    try:
        return json.loads(output)[0]
    except Exception:
        return None


def container(name):
    return inspect("container", name)


def image(name):
    return inspect("image", name)


def running(name):
    data = container(name)
    return bool(data and data["State"]["Running"])


def exec_out(name, command, timeout=40):
    return run(["exec", name, "sh", "-c", command], timeout=timeout)


def evidence_text(name):
    path = EVIDENCE / name
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def write_evidence(name, text):
    prepare_dirs()
    (EVIDENCE / name).write_text(text, encoding="utf-8")


def prepare_dirs():
    for path in (STATE_DIR, EVIDENCE, BIND_DIR):
        path.mkdir(parents=True, exist_ok=True)


def compose_containers():
    code, output = run(["ps", "-a", "--filter", "label=com.docker.compose.project=dl", "--format", "{{.Names}}"], timeout=40)
    return [line for line in output.splitlines() if line.strip()] if code == 0 else []


def reset():
    prepare_dirs()
    for name in CONTAINERS:
        run(["rm", "-f", name], timeout=60)
    run(["compose", "-p", "dl", "-f", host_path(LAB / "compose.yaml"), "down", "--volumes", "--remove-orphans"], timeout=180)
    run(["network", "rm", "dl-net"], timeout=40)
    run(["volume", "rm", "dl-vol"], timeout=40)
    for tag in IMAGES:
        run(["image", "rm", "-f", tag], timeout=90)
    for path in EVIDENCE.glob("*"):
        path.unlink()
    tar = STATE_DIR / "dl-app.tar"
    if tar.exists():
        tar.unlink()
    run(["run", "--name", "dl-temp", "alpine:3.21", "true"], timeout=90)
    return {"ok": True, "fixture": "dl-temp", "bind_dir": str(BIND_DIR), "evidence_dir": str(EVIDENCE), "prefix": PREFIX}


def solve_tag():
    run(["tag", "alpine:3.21", "dl-alpine:v1"])


def solve_oneshot():
    run(["run", "--name", "dl-hello", "alpine:3.21", "echo", "hello-gameday"])


def solve_detach():
    run(["run", "-d", "--name", "dl-web", "-p", "127.0.0.1:18095:80", "nginx:alpine"])


def solve_exec():
    exec_out("dl-web", "echo ok > /tmp/dl-proof")


def solve_env():
    run(["run", "-d", "--name", "dl-env", "-e", "DL_ROLE=student", "alpine:3.21", "sleep", "600"])


def solve_restart():
    run(["run", "-d", "--name", "dl-restart", "--restart", "unless-stopped", "alpine:3.21", "sleep", "600"])


def solve_limit():
    run(["run", "-d", "--name", "dl-limit", "--memory", "128m", "--cpus", "0.5", "alpine:3.21", "sleep", "600"])


def solve_volume():
    run(["volume", "create", "dl-vol"])
    run(["run", "-d", "--name", "dl-volc", "-v", "dl-vol:/data", "alpine:3.21", "sleep", "600"])


def solve_bind():
    run(["run", "-d", "--name", "dl-bind", "-v", f"{host_path(BIND_DIR)}:/data", "alpine:3.21", "sleep", "600"])


def solve_network():
    run(["network", "create", "dl-net"])
    run(["run", "-d", "--name", "dl-net-b", "--network", "dl-net", "nginx:alpine"])
    run(["run", "-d", "--name", "dl-net-a", "--network", "dl-net", "alpine:3.21", "sleep", "600"])


def solve_bridge():
    run(["run", "-d", "--name", "dl-bridge-b", "nginx:alpine"])
    run(["run", "-d", "--name", "dl-bridge-a", "alpine:3.21", "sleep", "600"])


def solve_http():
    exec_out("dl-net-a", "wget -qO- http://dl-net-b > /tmp/http-proof && echo done")


def solve_health():
    run(["run", "-d", "--name", "dl-health", "--health-cmd", "test -f /etc/passwd", "--health-interval", "2s", "--health-retries", "2", "alpine:3.21", "sleep", "600"])


def solve_build():
    run(["build", "-t", "dl-app:1.0", host_path(LAB / "app")], timeout=300)


def solve_ignore():
    run(["run", "--rm", "dl-app:1.0", "ls", "/app"])


def solve_multi():
    run(["build", "-t", "dl-multi:1.0", host_path(LAB / "multi")], timeout=300)


def solve_commit():
    run(["commit", "dl-web", "dl-commit:1.0"])


def solve_saveload():
    tar = STATE_DIR / "dl-app.tar"
    run(["save", "dl-app:1.0", "-o", host_path(tar)], timeout=300)
    run(["load", "-i", host_path(tar)], timeout=300)
    run(["tag", "dl-app:1.0", "dl-loaded:1.0"])


def solve_compose():
    run(["compose", "-p", "dl", "-f", host_path(LAB / "compose.yaml"), "up", "-d"], timeout=300)


def solve_scale():
    run(["compose", "-p", "dl", "-f", host_path(LAB / "compose.yaml"), "up", "-d", "--scale", "web=3"], timeout=300)


def solve_inspectip():
    data = container("dl-web")
    if not data:
        return
    ips = [net.get("IPAddress", "") for net in data["NetworkSettings"]["Networks"].values()]
    write_evidence("dl-web-ip.txt", next((ip for ip in ips if ip), ""))


def solve_logs():
    code, output = run(["logs", "--tail", "5", "dl-web"], timeout=60)
    write_evidence("web-logs.txt", output if code == 0 else "")


def solve_stats():
    code, output = run(["stats", "--no-stream", "dl-web"], timeout=90)
    write_evidence("web-stats.txt", output if code == 0 else "")


def solve_df():
    code, output = run(["system", "df"], timeout=90)
    write_evidence("system-df.txt", output if code == 0 else "")


def solve_cleanup():
    run(["rm", "dl-temp"])


def check_multi():
    if not image("dl-multi:1.0"):
        return False
    code, output = run(["run", "--rm", "dl-multi:1.0"], timeout=90)
    stage_leak = run(["run", "--rm", "dl-multi:1.0", "sh", "-c", "test -f /stage1-only"], timeout=90)[0]
    return code == 0 and "multi-stage-ok" in output and stage_leak != 0


def check_ignore():
    code, output = run(["run", "--rm", "dl-app:1.0", "ls", "/app"], timeout=90)
    return code == 0 and "index.html" in output and "secret.txt" not in output


def check_http():
    code, output = exec_out("dl-net-a", "cat /tmp/http-proof 2>/dev/null | head -c 400")
    return code == 0 and "nginx" in output.lower()


def check_inspectip():
    data = container("dl-web")
    text = evidence_text("dl-web-ip.txt").strip()
    return bool(data and text and any(net.get("IPAddress") == text for net in data["NetworkSettings"]["Networks"].values()))


TASKS = [
    {"id": "tag", "title": "镜像打标签", "points": 4, "cmd": "docker tag alpine:3.21 dl-alpine:v1", "hint": "docker tag 源镜像 新名字:标签", "solve": solve_tag,
     "check": lambda: bool(image("dl-alpine:v1"))},
    {"id": "oneshot", "title": "一次性容器并查看输出", "points": 4, "cmd": "docker run --name dl-hello alpine:3.21 echo hello-gameday", "hint": "退出后用 docker logs 查看", "solve": solve_oneshot,
     "check": lambda: bool(container("dl-hello")) and "hello-gameday" in run(["logs", "dl-hello"], 60)[1]},
    {"id": "detach", "title": "后台运行并映射端口", "points": 4, "cmd": "docker run -d --name dl-web -p 127.0.0.1:18095:80 nginx:alpine", "hint": "-d 后台，-p 宿主机:容器", "solve": solve_detach,
     "check": lambda: running("dl-web") and "18095" in json.dumps((container("dl-web") or {}).get("NetworkSettings", {}).get("Ports", {}))},
    {"id": "exec", "title": "进入运行中容器执行命令", "points": 4, "cmd": "docker exec dl-web sh -c 'echo ok > /tmp/dl-proof'", "hint": "docker exec 容器 命令", "solve": solve_exec,
     "check": lambda: exec_out("dl-web", "cat /tmp/dl-proof")[1].strip() == "ok"},
    {"id": "env", "title": "注入环境变量", "points": 4, "cmd": "docker run -d --name dl-env -e DL_ROLE=student alpine:3.21 sleep 600", "hint": "-e KEY=VALUE", "solve": solve_env,
     "check": lambda: running("dl-env") and "DL_ROLE=student" in (container("dl-env") or {}).get("Config", {}).get("Env", [])},
    {"id": "restart", "title": "设置重启策略", "points": 4, "cmd": "docker run -d --name dl-restart --restart unless-stopped alpine:3.21 sleep 600", "hint": "--restart unless-stopped", "solve": solve_restart,
     "check": lambda: running("dl-restart") and (container("dl-restart") or {}).get("HostConfig", {}).get("RestartPolicy", {}).get("Name") == "unless-stopped"},
    {"id": "limit", "title": "限制内存与 CPU", "points": 4, "cmd": "docker run -d --name dl-limit --memory 128m --cpus 0.5 alpine:3.21 sleep 600", "hint": "--memory 128m --cpus 0.5", "solve": solve_limit,
     "check": lambda: running("dl-limit") and (container("dl-limit") or {}).get("HostConfig", {}).get("Memory") == 134217728 and (container("dl-limit") or {}).get("HostConfig", {}).get("NanoCpus") == 500000000},
    {"id": "volume", "title": "命名卷持久化", "points": 4, "cmd": "docker volume create dl-vol && docker run -d --name dl-volc -v dl-vol:/data alpine:3.21 sleep 600", "hint": "-v 卷名:容器路径", "solve": solve_volume,
     "check": lambda: bool(inspect("volume", "dl-vol")) and any(m.get("Name") == "dl-vol" and m.get("Destination") == "/data" for m in (container("dl-volc") or {}).get("Mounts", []))},
    {"id": "bind", "title": "绑定挂载宿主机目录", "points": 4, "cmd": f"docker run -d --name dl-bind -v {BIND_DIR}:/data alpine:3.21 sleep 600", "hint": "-v 宿主机绝对路径:容器路径", "solve": solve_bind,
     "check": lambda: running("dl-bind") and any(m.get("Type") == "bind" and m.get("Destination") == "/data" for m in (container("dl-bind") or {}).get("Mounts", []))},
    {"id": "network", "title": "自定义网络与容器名 DNS", "points": 4, "cmd": "docker network create dl-net && docker run -d --name dl-net-b --network dl-net nginx:alpine && docker run -d --name dl-net-a --network dl-net alpine:3.21 sleep 600", "hint": "自定义 bridge 提供容器名解析", "solve": solve_network,
     "check": lambda: bool(inspect("network", "dl-net")) and exec_out("dl-net-a", "getent hosts dl-net-b")[0] == 0},
    {"id": "bridge", "title": "验证默认桥接无容器名 DNS", "points": 4, "cmd": "docker run -d --name dl-bridge-b nginx:alpine && docker run -d --name dl-bridge-a alpine:3.21 sleep 600", "hint": "默认 bridge 只能用 IP", "solve": solve_bridge,
     "check": lambda: running("dl-bridge-a") and exec_out("dl-bridge-a", "getent hosts dl-bridge-b")[0] != 0},
    {"id": "http", "title": "跨容器 HTTP 访问", "points": 4, "cmd": "docker exec dl-net-a wget -qO- http://dl-net-b", "hint": "同一自定义网络可用服务名访问", "solve": solve_http, "check": check_http},
    {"id": "health", "title": "配置健康检查", "points": 4, "cmd": "docker run -d --name dl-health --health-cmd 'test -f /etc/passwd' --health-interval 2s --health-retries 2 alpine:3.21 sleep 600", "hint": "--health-cmd/--health-interval/--health-retries", "solve": solve_health,
     "check": lambda: (container("dl-health") or {}).get("State", {}).get("Health", {}).get("Status") == "healthy"},
    {"id": "build", "title": "构建单阶段镜像", "points": 4, "cmd": f"docker build -t dl-app:1.0 {LAB / 'app'}", "hint": "docker build -t 名字:标签 上下文", "solve": solve_build,
     "check": lambda: bool(image("dl-app:1.0"))},
    {"id": "ignore", "title": "验证 .dockerignore 生效", "points": 4, "cmd": "docker run --rm dl-app:1.0 ls /app", "hint": "secret.txt 不应进入镜像", "solve": solve_ignore, "check": check_ignore},
    {"id": "multi", "title": "多阶段构建精简镜像", "points": 4, "cmd": f"docker build -t dl-multi:1.0 {LAB / 'multi'}", "hint": "COPY --from=builder 只复制产物", "solve": solve_multi, "check": check_multi},
    {"id": "commit", "title": "容器提交为镜像", "points": 4, "cmd": "docker commit dl-web dl-commit:1.0", "hint": "docker commit 容器 新镜像", "solve": solve_commit,
     "check": lambda: bool(image("dl-commit:1.0"))},
    {"id": "saveload", "title": "导出与导入镜像", "points": 4, "cmd": f"docker save dl-app:1.0 -o {STATE_DIR / 'dl-app.tar'} && docker load -i {STATE_DIR / 'dl-app.tar'} && docker tag dl-app:1.0 dl-loaded:1.0", "hint": "save / load 成对使用", "solve": solve_saveload,
     "check": lambda: bool(image("dl-loaded:1.0"))},
    {"id": "compose", "title": "Compose 启动多服务", "points": 4, "cmd": f"docker compose -p dl -f {LAB / 'compose.yaml'} up -d", "hint": "docker compose -p 项目 up -d", "solve": solve_compose,
     "check": lambda: len(compose_containers()) >= 2},
    {"id": "scale", "title": "Compose 横向扩容", "points": 4, "cmd": f"docker compose -p dl -f {LAB / 'compose.yaml'} up -d --scale web=3", "hint": "--scale 服务=数量", "solve": solve_scale,
     "check": lambda: len([name for name in compose_containers() if "web" in name]) >= 3},
    {"id": "inspectip", "title": "inspect 提取容器 IP 存证", "points": 4, "cmd": "docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' dl-web > dl-web-ip.txt", "hint": "docker inspect -f 模板 容器", "solve": solve_inspectip, "check": check_inspectip},
    {"id": "logs", "title": "导出容器最近日志", "points": 4, "cmd": "docker logs --tail 5 dl-web > web-logs.txt", "hint": "docker logs --tail N 容器", "solve": solve_logs,
     "check": lambda: len(evidence_text("web-logs.txt").strip()) > 0},
    {"id": "stats", "title": "导出容器资源快照", "points": 4, "cmd": "docker stats --no-stream dl-web > web-stats.txt", "hint": "docker stats --no-stream 容器", "solve": solve_stats,
     "check": lambda: "dl-web" in evidence_text("web-stats.txt")},
    {"id": "df", "title": "导出 Docker 磁盘占用", "points": 4, "cmd": "docker system df > system-df.txt", "hint": "docker system df", "solve": solve_df,
     "check": lambda: "Images" in evidence_text("system-df.txt")},
    {"id": "cleanup", "title": "删除指定临时容器", "points": 4, "cmd": "docker rm dl-temp", "hint": "只删实验容器，不用全局 prune", "solve": solve_cleanup,
     "check": lambda: container("dl-temp") is None},
]


def task_list():
    return [{"id": t["id"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all():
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
    prepare_dirs()
    for task in TASKS:
        task["solve"]()
        time.sleep(0.5)
    for _ in range(30):
        health = (container("dl-health") or {}).get("State", {}).get("Health", {}).get("Status")
        if health == "healthy":
            break
        time.sleep(2)


if __name__ == "__main__":
    print(json.dumps(check_all(), ensure_ascii=False, indent=2))
