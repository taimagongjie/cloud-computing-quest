from __future__ import annotations
import io
import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import aws_lab

ROOT = Path(__file__).resolve().parent.parent
DOCKER = "docker" if os.name == "nt" else "docker.exe"
TARGET = "gameday-ec2-a1"
DL_DIR = "/opt/dl"
WORK = "/opt/dlwork"
PORT = 8088
BUCKET = "dl-bucket-gameday-2026"
HOST_DIR = ROOT / "download_lab"


def run(args, timeout=90):
    try:
        p = subprocess.run([DOCKER, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except Exception as exc:
        return 1, str(exc)


def sh(command, timeout=60):
    return run(["exec", TARGET, "sh", "-c", command], timeout=timeout)


def out(command):
    return sh(command)[1]


def content(path):
    return out(f"cat {path} 2>/dev/null")


def exists(path):
    return sh(f"test -e {path}")[0] == 0


def container_ready():
    code, output = run(["inspect", "-f", "{{.State.Running}}", TARGET], timeout=20)
    return code == 0 and "true" in output.lower()


def ensure_http():
    code, _ = sh("pgrep -f '[h]ttp.server 8088' >/dev/null")
    if code != 0:
        sh(f"cd {DL_DIR} && nohup python3 -m http.server {PORT} --bind 127.0.0.1 >/tmp/dl_httpd.log 2>&1 & sleep 1")


def _tar_bytes(members):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, data in members:
            info = tarfile.TarInfo(name=name)
            payload = data.encode("utf-8")
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return buffer.getvalue()


def seed_host():
    seed = HOST_DIR / "seed"
    if HOST_DIR.exists():
        for child in HOST_DIR.iterdir():
            if child.name != "upload.tar.gz":
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
    seed.mkdir(parents=True, exist_ok=True)
    (seed / "hello.txt").write_text("hello download\n", encoding="utf-8")
    (seed / "app.tar.gz").write_bytes(_tar_bytes([("app/readme.txt", "welcome to download lab\n"), ("app/config.txt", "mode=lab\n")]))
    (HOST_DIR / "upload.tar.gz").write_bytes(_tar_bytes([("hello.txt", "upload from download lab\n")]))


def seed_bucket():
    if BUCKET not in aws_lab.buckets():
        aws_lab.aws("s3", "mb", f"s3://{BUCKET}")
    aws_lab.aws("s3", "rm", f"s3://{BUCKET}/upload.tar.gz")
    aws_lab.aws("s3", "cp", aws_lab.win_path(HOST_DIR / "seed" / "hello.txt"), f"s3://{BUCKET}/hello.txt")
    aws_lab.aws("s3", "cp", aws_lab.win_path(HOST_DIR / "seed" / "app.tar.gz"), f"s3://{BUCKET}/app.tar.gz")


def reset():
    if not container_ready():
        return {"ok": False, "error": f"{TARGET} 未运行，请先在赛场点“高可用演示”"}
    seed_host()
    sh("pkill -f '[h]ttp.server 8088' >/dev/null 2>&1; rm -rf /opt/dl /opt/dlwork; mkdir -p /opt/dl/app /opt/dlwork")
    if not exists(DL_DIR):
        return {"ok": False, "error": "无法在服务器里创建 /opt/dl，请确认 gameday-ec2-a1 容器正常"}
    sh(f"printf 'hello download\\n' > {DL_DIR}/hello.txt; printf 'welcome to download lab\\n' > {DL_DIR}/app/readme.txt; printf 'mode=lab\\n' > {DL_DIR}/app/config.txt; tar -czf {DL_DIR}/app.tar.gz -C {DL_DIR} app")
    ensure_http()
    try:
        seed_bucket()
    except Exception as exc:
        return {"ok": False, "error": f"S3 初始化失败：{exc}"}
    return {"ok": True, "url": f"http://127.0.0.1:{PORT}", "work": WORK, "bucket": BUCKET}


def solve_curl_o():
    sh(f"curl -s http://127.0.0.1:{PORT}/hello.txt -o {WORK}/hello.txt")


def solve_curl_O():
    sh(f"cd {WORK} && curl -s -O http://127.0.0.1:{PORT}/app.tar.gz")


def solve_untar():
    sh(f"tar -xzf {WORK}/app.tar.gz -C {WORK}")


def solve_sha():
    sh(f"sha256sum {WORK}/app.tar.gz > {WORK}/sha256.txt")


def solve_status():
    sh(f"curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:{PORT}/hello.txt > {WORK}/status.txt")


def solve_pack():
    sh(f"tar -czf {WORK}/upload.tar.gz -C {WORK} hello.txt app")


def solve_s3down():
    aws_lab.aws("s3", "cp", f"s3://{BUCKET}/hello.txt", aws_lab.win_path(HOST_DIR / "downloaded.txt"))


def solve_s3sync():
    aws_lab.aws("s3", "sync", f"s3://{BUCKET}", aws_lab.win_path(HOST_DIR / "s3backup"))


def solve_presign():
    code, output = aws_lab.aws("s3", "presign", f"s3://{BUCKET}/app.tar.gz", "--expires-in", "600")
    (HOST_DIR / "presign.txt").write_text(output.strip() + "\n", encoding="utf-8")


def solve_s3up():
    aws_lab.aws("s3", "cp", aws_lab.win_path(HOST_DIR / "upload.tar.gz"), f"s3://{BUCKET}/upload.tar.gz")


def _check_sha():
    actual = out(f"sha256sum {WORK}/app.tar.gz 2>/dev/null").split()
    saved = content(f"{WORK}/sha256.txt").split()
    return bool(actual) and bool(saved) and actual[0] == saved[0] and len(saved[0]) == 64


def _check_presign():
    path = HOST_DIR / "presign.txt"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="ignore")
    return "http" in text and "app.tar.gz" in text and "X-Amz-Expires=600" in text


def _objects():
    code, output = aws_lab.aws("s3api", "list-objects-v2", "--bucket", BUCKET, "--query", "Contents[].Key", "--output", "text")
    if code != 0:
        return []
    return output.split()


TASKS = [
    {"id": "curl_o", "group": "Linux 下载", "title": "curl 下载文件并改名保存", "points": 10,
     "cmd": f"curl -s http://127.0.0.1:{PORT}/hello.txt -o {WORK}/hello.txt",
     "hint": "-o 后面写你要保存的文件名；-s 是安静模式，不显示进度条", "solve": solve_curl_o,
     "check": lambda: content(f"{WORK}/hello.txt").strip() == "hello download"},
    {"id": "curl_O", "group": "Linux 下载", "title": "curl -O 用原文件名下载压缩包", "points": 10,
     "cmd": f"cd {WORK} && curl -s -O http://127.0.0.1:{PORT}/app.tar.gz",
     "hint": "-O 是大写字母 O：直接用网址最后那段名字保存成文件", "solve": solve_curl_O,
     "check": lambda: exists(f"{WORK}/app.tar.gz") and "app/readme.txt" in out(f"tar -tzf {WORK}/app.tar.gz")},
    {"id": "untar", "group": "Linux 下载", "title": "解压 tar.gz 压缩包", "points": 10,
     "cmd": f"tar -xzf {WORK}/app.tar.gz -C {WORK}",
     "hint": "-x 解压，-z 是 gzip，-f 指定文件，-C 指定解到哪个目录", "solve": solve_untar,
     "check": lambda: exists(f"{WORK}/app/readme.txt") and "welcome" in content(f"{WORK}/app/readme.txt")},
    {"id": "sha", "group": "Linux 下载", "title": "计算并保存 SHA256 校验值", "points": 10,
     "cmd": f"sha256sum {WORK}/app.tar.gz > {WORK}/sha256.txt",
     "hint": "sha256sum 算文件“指纹”；两个值一模一样，说明文件没下坏、也没被人改过", "solve": solve_sha,
     "check": _check_sha},
    {"id": "status", "group": "Linux 下载", "title": "只看 HTTP 状态码", "points": 10,
     "cmd": f"curl -s -o /dev/null -w \"%{{http_code}}\" http://127.0.0.1:{PORT}/hello.txt > {WORK}/status.txt",
     "hint": "-o /dev/null 把正文扔掉，-w 打印状态码；200 成功，404 地址错，503 服务忙或挂了", "solve": solve_status,
     "check": lambda: content(f"{WORK}/status.txt").strip() == "200"},
    {"id": "pack", "group": "Linux 下载", "title": "把东西打包成 tar.gz 备份", "points": 10,
     "cmd": f"tar -czf {WORK}/upload.tar.gz -C {WORK} hello.txt app",
     "hint": "-c 新建压缩包；-C 先切到该目录再打包，包里就不会带一长串路径", "solve": solve_pack,
     "check": lambda: exists(f"{WORK}/upload.tar.gz") and "hello.txt" in out(f"tar -tzf {WORK}/upload.tar.gz") and "app/readme.txt" in out(f"tar -tzf {WORK}/upload.tar.gz")},
    {"id": "s3down", "group": "AWS 下载", "title": "从 S3 下载文件到本地", "points": 10,
     "cmd": f"aws s3 cp s3://{BUCKET}/hello.txt download_lab\\downloaded.txt",
     "hint": "本地路径在前 = 上传；s3:// 在前 = 下载", "solve": solve_s3down,
     "check": lambda: (HOST_DIR / "downloaded.txt").exists() and "hello download" in (HOST_DIR / "downloaded.txt").read_text(encoding="utf-8", errors="ignore")},
    {"id": "s3sync", "group": "AWS 下载", "title": "把整个 S3 桶同步到本地目录", "points": 10,
     "cmd": f"aws s3 sync s3://{BUCKET} download_lab\\s3backup",
     "hint": "sync 是把两边“对齐”：桶里有、本地没有的就下载；已经有的不重复下", "solve": solve_s3sync,
     "check": lambda: (HOST_DIR / "s3backup" / "hello.txt").exists() and (HOST_DIR / "s3backup" / "app.tar.gz").exists() and (HOST_DIR / "s3backup" / "app.tar.gz").stat().st_size > 0},
    {"id": "s3presign", "group": "AWS 下载", "title": "生成临时下载链接（不用账号也能下）", "points": 10,
     "cmd": f"aws s3 presign s3://{BUCKET}/app.tar.gz --expires-in 600 > download_lab\\presign.txt",
     "hint": "预签名链接 10 分钟内有效；拿到链接的人不用登录 AWS 就能下载", "solve": solve_presign,
     "check": _check_presign},
    {"id": "s3up", "group": "AWS 上传", "title": "把打包文件上传回 S3", "points": 10,
     "cmd": f"aws s3 cp download_lab\\upload.tar.gz s3://{BUCKET}/upload.tar.gz",
     "hint": "上传和下载只差 s3:// 写在前面还是后面", "solve": solve_s3up,
     "check": lambda: "upload.tar.gz" in _objects()},
]


def task_list():
    return [{"id": t["id"], "group": t["group"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all():
    if not container_ready():
        return {"score": 0, "max": sum(t["points"] for t in TASKS), "error": f"{TARGET} 未运行，请先在赛场点“高可用演示”", "results": []}
    ensure_http()
    results = []
    total = 0
    for task in TASKS:
        try:
            ok = bool(task["check"]())
            detail = "通过" if ok else "还没满足这个检查"
        except Exception as exc:
            ok, detail = False, f"检查异常：{exc}"
        earned = task["points"] if ok else 0
        total += earned
        results.append({"id": task["id"], "group": task["group"], "title": task["title"], "points": task["points"], "earned": earned, "pass": ok, "detail": detail})
    return {"score": total, "max": sum(t["points"] for t in TASKS), "results": results}


def solve_all():
    ensure_http()
    for task in TASKS:
        task["solve"]()


if __name__ == "__main__":
    print(json.dumps(check_all(), ensure_ascii=False, indent=2))