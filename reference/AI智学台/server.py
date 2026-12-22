# -*- coding: utf-8 -*-
"""
本地 AI 智学台 —— 服务端（纯 Python 标准库，无需安装任何依赖）

它做三件事：
  1. 把 index.html 和 data/*.js 这些静态文件发给浏览器
  2. /api/run   在真实环境里执行命令（WSL / Docker / MySQL / LocalStack）
  3. /api/ask   把问题转给本机 Ollama 大模型回答

启动：  D:\\python310\\python.exe server.py
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_DIR = os.path.join(BASE_DIR, "env")
PORT = int(os.environ.get("STUDY_PORT", "8765"))
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.environ.get("STUDY_MODEL", "qwen2.5:7b")

WSL_DISTRO = "Ubuntu"
BASH_WIN = r"C:\Program Files\Git\bin\bash.exe"
MYSQL_CONTAINER = "lc-mysql"
MYSQL_ARGS = ["mysql", "-uroot", "-proot123", "-D", "lab", "-t",
              "--default-character-set=utf8mb4"]
LOCALSTACK = "http://localhost:4566"

# Docker / AWS 命令在 Git bash 里跑，工作目录固定在这里，
# 免得学习者敲的 `echo hi > up.txt` 把文件丢进应用目录。
WORK_DIR = os.path.join(BASE_DIR, "work")
os.makedirs(WORK_DIR, exist_ok=True)

RUN_TIMEOUT = 30
ASK_TIMEOUT = 180

# ---------------------------------------------------------------- 安全拦截
# 目标是拦住「会把学习环境或本机搞坏」的命令，正常练习命令一律放行。
DENY = [
    (r"rm\s+(-[a-zA-Z]+\s+)*-?[rR]?[fF]?\s*/(\s|$|\*)", "禁止递归删除根目录"),
    (r"rm\s+-rf\s+~", "禁止删除整个家目录"),
    (r"\bmkfs(\.|\s|$)", "禁止格式化磁盘"),
    (r"\bdd\b[^|]*of=/dev/", "禁止直接写磁盘设备"),
    (r">\s*/dev/sd[a-z]", "禁止写磁盘设备"),
    (r"\b(shutdown|reboot|poweroff|halt)\b", "禁止关机或重启机器"),
    (r"\binit\s+0\b", "禁止关机"),
    (r":\(\)\s*\{.*\}\s*;", "禁止 fork 炸弹"),
    (r"chmod\s+-R\s+777\s+/(\s|$)", "禁止全盘 777"),
    (r"docker\s+system\s+prune", "会清空本机 Docker 缓存，已拦截"),
    (r"docker\s+(volume|network|image|container)\s+prune", "会清空本机 Docker 资源，已拦截"),
    (r"docker\s+(rm|rmi)\s+(-f\s+)?\$\(docker\s+(ps|images)", "会删掉本机全部容器或镜像，已拦截"),
    (r"docker\s+(rm|stop|kill)\s+(-f\s+)?(ai-ollama|lc-mysql|lc-localstack)\b",
     "这是学习环境自身，不能删也不能停"),
    (r"drop\s+database\s+(mysql|sys|information_schema|performance_schema)", "禁止删除系统库"),
    (r"(delete\s+from|truncate)\s+mysql\.", "禁止改系统库"),
    (r"docker\s+exec\s+lc-mysql[^|]*rm\s+-rf\s+/", "禁止在数据库容器里删根目录"),
]


def check_safety(cmd):
    low = cmd.lower()
    for pat, msg in DENY:
        if re.search(pat, low):
            return msg
    return None


# ---------------------------------------------------------------- 命令执行
def _dec(b):
    """把子进程输出解码成文本。WSL 默认吐 UTF-16LE，要能识别出来。"""
    if not b:
        return ""
    if b"\x00" in b[:40]:
        try:
            return b.decode("utf-16-le", "replace")
        except Exception:
            pass
    return b.decode("utf-8", "replace")


def _run(args, stdin_text=None, timeout=RUN_TIMEOUT, env=None, cwd=None):
    # 注意：必须走字节流。Windows 上 text=True 会把 \n 翻译成 \r\n，
    # bash 会把 \r 当成命令的一部分（sort -rn\r 直接报错）。
    data = stdin_text.encode("utf-8") if stdin_text else None
    t0 = time.time()
    try:
        p = subprocess.run(
            args,
            input=data,
            capture_output=True,
            timeout=timeout,
            env=env,
            cwd=cwd,
        )
        return {
            "code": p.returncode,
            "out": _dec(p.stdout),
            "err": _dec(p.stderr),
            "ms": int((time.time() - t0) * 1000),
            "timeout": False,
        }
    except subprocess.TimeoutExpired:
        return {"code": -1, "out": "", "err": "命令超时（超过 %d 秒）" % timeout,
                "ms": int((time.time() - t0) * 1000), "timeout": True}
    except FileNotFoundError as e:
        return {"code": -1, "out": "", "err": "找不到可执行程序：%s" % e,
                "ms": int((time.time() - t0) * 1000), "timeout": False}
    except Exception as e:  # noqa
        return {"code": -1, "out": "", "err": "执行出错：%r" % e,
                "ms": int((time.time() - t0) * 1000), "timeout": False}


def _clean_wsl_noise(err):
    """WSL 每次启动都会打印一行代理提示，过滤掉，否则刷屏。"""
    keep = []
    for l in (err or "").replace("\x00", "").splitlines():
        s = l.strip()
        if s.startswith("wsl:") or ("localhost" in s and "WSL" in s):
            continue
        keep.append(l)
    return "\n".join(keep).strip()


def _wsl_env():
    env = dict(os.environ)
    env["WSL_UTF8"] = "1"     # 让 WSL 用 UTF-8 输出，避免 UTF-16LE 乱码
    return env


def run_linux(cmd):
    script = "cd ~/lab 2>/dev/null || cd ~\n" + cmd + "\n"
    r = _run(["wsl", "-d", WSL_DISTRO, "-e", "bash", "-s"],
             stdin_text=script, env=_wsl_env())
    r["err"] = _clean_wsl_noise(r["err"])
    r["shown"] = cmd
    return r


def _bash_env():
    env = dict(os.environ)
    env["MSYS_NO_PATHCONV"] = "1"      # 关键：否则 /data 会被转成 Windows 路径
    env["MSYS2_ARG_CONV_EXCL"] = "*"
    env["AWS_ACCESS_KEY_ID"] = "test"
    env["AWS_SECRET_ACCESS_KEY"] = "test"
    env["AWS_DEFAULT_REGION"] = "us-east-1"
    env["AWS_PAGER"] = ""
    return env


def _norm_crlf(s):
    """Windows 原生程序（aws.exe 等）输出是 CRLF，统一成 LF 免得显示多出空行。"""
    return (s or "").replace("\r\n", "\n").replace("\r", "\n")


def run_docker(cmd):
    r = _run([BASH_WIN, "-c", cmd], env=_bash_env(), cwd=WORK_DIR)
    r["out"] = _norm_crlf(r["out"])
    r["err"] = _norm_crlf(r["err"])
    r["shown"] = cmd
    return r


# 只在「aws 作为命令词出现」的位置注入 endpoint：
# 行首、&& || ; | ( ` 之后。一条命令里可能有好几个 aws
# （例如 $(aws sqs get-queue-url ...) 这种命令替换），都要指向 LocalStack。
_AWS_WORD = re.compile(r"(?:^|(?<=[;&|(`\n]))[ \t]*aws(?=\s)", re.M)


def _inject_endpoint(cmd):
    if "--endpoint-url" in cmd:
        return cmd
    return _AWS_WORD.sub(lambda m: m.group(0) + " --endpoint-url=" + LOCALSTACK, cmd)


# LocalStack 返回的资源 URL 用的是 xxx.localhost.localstack.cloud 这个域名，
# 它要靠外网 DNS 解析成 127.0.0.1。断网就解析不了，A09/A10 这类「拿到 URL 再用」
# 的关卡会直接失败。这里包一层 aws 函数，把域名改写成 localhost，全程不碰网络。
# stderr 不进管道，退出码用 PIPESTATUS 取回，行为和直接跑 aws 一致。
_AWS_WRAP = (
    "aws() { command aws \"$@\" | "
    "sed -e 's#http://[a-zA-Z0-9._-]*\\.localhost\\.localstack\\.cloud#http://localhost#g'; "
    "return ${PIPESTATUS[0]}; }\n"
)


def run_aws(cmd):
    c = cmd.strip()
    real = _AWS_WRAP + _inject_endpoint(c)
    r = _run([BASH_WIN, "-c", real], env=_bash_env(), cwd=WORK_DIR)
    r["out"] = _norm_crlf(r["out"])
    r["err"] = _norm_crlf(r["err"])
    r["shown"] = c
    r["note"] = "本地模拟（LocalStack），命令本身与真实 AWS 完全一致"
    return r


def run_sql(cmd):
    sql = cmd.strip()
    if sql.lower().startswith("mysql"):
        sql = re.sub(r"^mysql\b", "", sql, flags=re.I).strip()
    r = _run(["docker", "exec", "-i", MYSQL_CONTAINER] + MYSQL_ARGS, stdin_text=sql + "\n")
    r["err"] = "\n".join(l for l in (r["err"] or "").splitlines()
                         if "Using a password" not in l).strip()
    r["shown"] = cmd
    return r


def run_sql_raw(sql):
    """不带 -D lab 执行，用于重建整库（此时 lab 可能还不存在）。"""
    r = _run(["docker", "exec", "-i", MYSQL_CONTAINER,
              "mysql", "-uroot", "-proot123", "-t",
              "--default-character-set=utf8mb4"], stdin_text=sql + "\n")
    r["err"] = "\n".join(l for l in (r["err"] or "").splitlines()
                         if "Using a password" not in l).strip()
    return r


RUNNERS = {"linux": run_linux, "docker": run_docker, "sql": run_sql, "aws": run_aws}


# ---------------------------------------------------------------- 本地大模型
SYSTEM_PROMPT = """你是「云计算竞赛教练」，只教 Linux、Docker、AWS、SQL 四科。

回答规则：
1. 全程简体中文。零基础友好：第一次出现的术语，先用一句生活类比解释，再讲专业说法。
2. 固定结构：这是什么 → 命令或写法（放在 ``` 代码块里）→ 怎么验证自己做对了。
3. 命令必须准确，参数不许编造；不确定就直说「这个我不确定，建议查官方文档」。
4. 控制在 350 字以内，不要客套话，不要长篇大论。
5. 用户贴出报错时，先说报错在说什么，再给出定位步骤和修复命令。"""


def ollama_models():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=4) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        return [m.get("name", "") for m in data.get("models", []) if m.get("name")]
    except Exception:
        return []


def pick_model(wanted):
    models = ollama_models()
    if not models:
        return None
    if wanted and wanted in models:
        return wanted
    if DEFAULT_MODEL in models:
        return DEFAULT_MODEL
    for m in models:
        if m.startswith("qwen"):
            return m
    return models[0]


def ask_ai(prompt, model=None, system=None, temperature=0.3, max_tokens=900):
    m = pick_model(model)
    if not m:
        return {"ok": False, "error": "本机没有可用模型，请先执行：docker exec ai-ollama ollama pull qwen2.5:7b"}
    payload = {
        "model": m,
        "stream": False,
        "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 4096},
        "messages": [
            {"role": "system", "content": system or SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        OLLAMA + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=ASK_TIMEOUT) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        msg = data.get("message", {}).get("content", "") or ""
        return {"ok": True, "model": m, "text": msg.strip(),
                "ms": int((time.time() - t0) * 1000)}
    except urllib.error.URLError as e:
        return {"ok": False, "error": "连不上本机模型服务（%s）。确认 ai-ollama 容器在运行。" % e}
    except Exception as e:  # noqa
        return {"ok": False, "error": "模型调用失败：%r" % e}


# ---------------------------------------------------------------- 环境重置
def read_env_file(name):
    p = os.path.join(ENV_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def ensure_seeds():
    """启动时检查三个练习环境是否还在，不在就自动补种。

    LocalStack 社区版不持久化，容器一重启资源就全没了；WSL 的 ~/lab 和
    MySQL 数据一般还在，但被学习者删光了就补一次。这样「双击 bat 就能练」。
    """
    out = {}

    r = _run(["wsl", "-d", WSL_DISTRO, "-e", "bash", "-lc", "ls -d ~/lab/logs 2>/dev/null"],
             env=_wsl_env(), timeout=20)
    if r["code"] == 0 and "lab/logs" in (r["out"] or ""):
        out["linux"] = "已有"
    else:
        sh = read_env_file("seed_linux.sh")
        if sh:
            r2 = _run(["wsl", "-d", WSL_DISTRO, "-e", "bash", "-s"],
                      stdin_text=sh, env=_wsl_env(), timeout=60)
            out["linux"] = "已补种" if r2["code"] == 0 else "补种失败"
        else:
            out["linux"] = "缺少 seed_linux.sh"

    r = _run(["docker", "exec", "-i", MYSQL_CONTAINER] + MYSQL_ARGS,
             stdin_text="SELECT COUNT(*) FROM students;\n", timeout=20)
    if r["code"] == 0 and (r["out"] or "").strip():
        out["sql"] = "已有"
    else:
        sql = read_env_file("seed_mysql.sql")
        if sql:
            r2 = run_sql_raw(sql)
            out["sql"] = "已补种" if r2["code"] == 0 else "补种失败"
        else:
            out["sql"] = "缺少 seed_mysql.sql"

    r = _run([BASH_WIN, "-c", "aws --endpoint-url=%s s3 ls" % LOCALSTACK],
             env=_bash_env(), cwd=WORK_DIR, timeout=25)
    if r["code"] != 0:
        out["aws"] = "LocalStack 没起来，跳过"
    elif "lab-bucket" in (r["out"] or ""):
        out["aws"] = "已有"
    else:
        sh = read_env_file("seed_aws.sh")
        if sh:
            r2 = _run([BASH_WIN, "-c", sh], env=_bash_env(), cwd=WORK_DIR, timeout=180)
            out["aws"] = "已补种" if r2["code"] == 0 else "补种失败 " + (r2["err"] or "")[:120]
        else:
            out["aws"] = "缺少 seed_aws.sh"
    return out


def reset_env(target):
    logs = []
    if target in ("mysql", "all"):
        sql = read_env_file("seed_mysql.sql")
        if sql:
            r = run_sql_raw(sql)
            logs.append("MySQL 练习库：%s" % ("已重建" if r["code"] == 0 else "失败 " + r["err"][:200]))
    if target in ("linux", "all"):
        sh = read_env_file("seed_linux.sh")
        if sh:
            r = _run(["wsl", "-d", WSL_DISTRO, "-e", "bash", "-s"],
                     stdin_text=sh, env=_wsl_env(), timeout=60)
            logs.append("Linux 练习目录：%s" % ("已重建" if r["code"] == 0
                                              else "失败 " + _clean_wsl_noise(r["err"])[:200]))
    if target in ("aws", "all"):
        sh = read_env_file("seed_aws.sh")
        if sh:
            r = _run([BASH_WIN, "-c", sh], env=_bash_env(), cwd=WORK_DIR)
            logs.append("AWS 模拟资源：%s" % ("已重建" if r["code"] == 0 else "失败 " + r["err"][:200]))
    if not logs:
        return {"ok": False, "error": "没有可重置的目标"}
    return {"ok": True, "logs": logs}


# ---------------------------------------------------------------- 健康检查
def health():
    models = ollama_models()
    h = {"ai": bool(models), "models": models, "model": pick_model(None), "envs": {}}

    r = _run(["wsl", "-d", WSL_DISTRO, "-e", "bash", "-lc", "echo ok"],
             timeout=15, env=_wsl_env())
    h["envs"]["linux"] = {"ok": "ok" in (r["out"] or ""), "where": "WSL2 Ubuntu"}

    r = _run(["docker", "version", "--format", "{{.Server.Version}}"], timeout=15)
    h["envs"]["docker"] = {"ok": r["code"] == 0 and bool(r["out"].strip()),
                           "where": "Docker Desktop " + (r["out"].strip() or "?")}

    # MySQL 和 LocalStack 容器刚启动时还没就绪，重试几次再判定，
    # 否则一键启动脚本刚跑起来会误报「不可用」。
    sql_ok = False
    for _ in range(6):
        r = _run(["docker", "exec", "-i", MYSQL_CONTAINER] + MYSQL_ARGS,
                 stdin_text="SELECT 1;\n", timeout=20)
        if r["code"] == 0:
            sql_ok = True
            break
        time.sleep(2)
    h["envs"]["sql"] = {"ok": sql_ok, "where": "MySQL 8.0 容器 lc-mysql / 库 lab"}

    aws_ok = False
    for _ in range(4):
        r = _run([BASH_WIN, "-c", "aws --endpoint-url=%s sts get-caller-identity" % LOCALSTACK],
                 env=_bash_env(), cwd=WORK_DIR, timeout=20)
        if r["code"] == 0:
            aws_ok = True
            break
        time.sleep(2)
    h["envs"]["aws"] = {"ok": aws_ok, "where": "LocalStack 本地模拟 AWS"}
    return h


# 练习会用到的镜像。全部预先缓存好，断网也能跑。
OFFLINE_IMAGES = ["nginx:alpine", "ubuntu:latest", "mysql:8.0", "redis:alpine",
                  "localstack/localstack:3.8", "ollama/ollama:0.5.7"]
OFFLINE_CONTAINERS = ["ai-ollama", "lc-mysql", "lc-localstack"]


def offline_check():
    """离线自检：这套环境拔掉网线还能不能用。"""
    items = []

    ok = (os.path.exists(os.path.join(BASE_DIR, "index.html"))
          and os.path.isdir(os.path.join(BASE_DIR, "data")))
    items.append({"name": "网页与题库", "ok": ok,
                  "detail": "index.html 和 data/*.js 都在本机，页面没有任何 CDN 或外链"})

    models = ollama_models()
    items.append({"name": "AI 教练模型", "ok": bool(models),
                  "detail": ("、".join(models) + "，已下载在本机，不联网不花钱") if models
                            else "没找到模型，AI 教练用不了"})

    r = _run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"], timeout=20)
    have = set((r["out"] or "").split())
    miss = [x for x in OFFLINE_IMAGES if x not in have]
    items.append({"name": "Docker 镜像", "ok": not miss,
                  "detail": "练习要用的镜像全部已缓存，不用联网拉" if not miss
                            else "缺 " + "、".join(miss) + "（联网时跑 docker pull 补上）"})

    r = _run(["docker", "ps", "--format", "{{.Names}}"], timeout=20)
    running = set((r["out"] or "").split())
    lack = [c for c in OFFLINE_CONTAINERS if c not in running]
    items.append({"name": "三个练习容器", "ok": not lack,
                  "detail": "ai-ollama / lc-mysql / lc-localstack 都在跑" if not lack
                            else "没起来：" + "、".join(lack) + "（双击启动脚本会拉起来）"})

    return {"ok": all(i["ok"] for i in items), "items": items}


# ---------------------------------------------------------------- HTTP
MIME = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
        ".sql": "text/plain; charset=utf-8", ".sh": "text/plain; charset=utf-8",
        ".ico": "image/x-icon", ".png": "image/png", ".svg": "image/svg+xml"}


class Handler(BaseHTTPRequestHandler):
    server_version = "StudyDeck/1.0"

    def log_message(self, fmt, *args):  # 静音访问日志
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_OPTIONS(self):
        self._send(204, b"")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/health":
            return self._send(200, health())
        if path == "/api/offline":
            return self._send(200, offline_check())
        if path in ("/", "/index.html"):
            path = "index.html"
        else:
            path = path.lstrip("/")
        full = os.path.normpath(os.path.join(BASE_DIR, path))
        if not full.startswith(BASE_DIR) or not os.path.isfile(full):
            return self._send(404, {"ok": False, "error": "not found: " + path})
        ext = os.path.splitext(full)[1].lower()
        with open(full, "rb") as f:
            data = f.read()
        return self._send(200, data, MIME.get(ext, "application/octet-stream"))

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n).decode("utf-8", "replace") if n else "{}"
            body = json.loads(raw or "{}")
        except Exception:
            return self._send(400, {"ok": False, "error": "请求体不是合法 JSON"})

        if path == "/api/run":
            env = body.get("env", "linux")
            cmd = (body.get("cmd") or "").strip()
            if not cmd:
                return self._send(400, {"ok": False, "error": "命令为空"})
            if env not in RUNNERS:
                return self._send(400, {"ok": False, "error": "未知环境：" + env})
            msg = check_safety(cmd)
            if msg:
                return self._send(200, {"ok": False, "blocked": True, "error": msg,
                                        "shown": cmd, "env": env})
            r = RUNNERS[env](cmd)
            r["ok"] = True
            r["env"] = env
            return self._send(200, r)

        if path == "/api/ask":
            prompt = (body.get("prompt") or "").strip()
            if not prompt:
                return self._send(400, {"ok": False, "error": "问题为空"})
            r = ask_ai(prompt, model=body.get("model"), system=body.get("system"),
                       temperature=float(body.get("temperature", 0.3)),
                       max_tokens=int(body.get("max_tokens", 900)))
            return self._send(200, r)

        if path == "/api/reset":
            return self._send(200, reset_env(body.get("target", "all")))

        return self._send(404, {"ok": False, "error": "unknown api: " + path})


def main():
    print("=" * 56)
    print("  本地 AI 智学台  ·  Linux / Docker / AWS / SQL")
    print("=" * 56)
    print("  服务地址 : http://127.0.0.1:%d" % PORT)
    print("  模型服务 : %s" % OLLAMA)
    print("  按 Ctrl+C 停止")
    print("=" * 56)
    try:
        print("  正在准备练习环境…")
        for k, v in ensure_seeds().items():
            print("  %-8s : %s" % (k, v))
    except Exception as e:  # noqa
        print("  准备练习环境失败：%r" % e)
    try:
        h = health()
        print("  AI 模型  : %s" % (h["model"] or "未就绪（去「AI 教练」页看提示）"))
        for k, v in h["envs"].items():
            print("  %-8s : %s  %s" % (k, "OK " if v["ok"] else "不可用", v["where"]))
    except Exception as e:  # noqa
        print("  健康检查失败：%r" % e)
    print("=" * 56)

    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    if "--no-browser" not in sys.argv:
        try:
            webbrowser.open("http://127.0.0.1:%d" % PORT)
        except Exception:
            pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
