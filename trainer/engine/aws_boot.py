from __future__ import annotations
"""本地 AWS API（moto，us-east-1）自愈：端点没起来时自动拉起并重新初始化赛场架构。

要点
- 判活统一走 AWS CLI（`aws sts get-caller-identity`）。在 WSL 里 `aws.exe` 是 Windows 进程，
  能访问 Windows 侧的 127.0.0.1:5001；用 WSL 自己的 socket/HTTP 去探测会误判成「没起来」。
- moto 是内存态服务，进程重启后资源会清空，所以拉起后要重跑一次 aws_seed.py，
  把赛场预置的 gameday-* 架构恢复出来（种子脚本幂等，已存在则跳过）。
"""
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "runtime" / "data"
LOGS = ROOT / "runtime" / "logs"
MOTO_PY_FILE = DATA / "moto_python.txt"
SEED_SCRIPT = ROOT / "engine" / "aws_seed.py"
HOST, PORT = "127.0.0.1", 5001
AWS = "aws" if os.name == "nt" else "aws.exe"
ENDPOINT = f"http://{HOST}:{PORT}"

_LOCK = threading.Lock()
_LAST = {"ts": 0.0}
_LAST_SEED = {"ts": 0.0}


def _aws_env():
    env = os.environ.copy()
    env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1",
                "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
    return env


def api_ready(timeout: float = 15.0) -> bool:
    """用 AWS CLI 探测本地 us-east-1 API 是否可用（跨 WSL / Windows 边界都准确）。"""
    try:
        proc = subprocess.run([AWS, "--endpoint-url", ENDPOINT, "--region", "us-east-1", "sts", "get-caller-identity",
                               "--query", "Account", "--output", "text"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=_aws_env())
        return proc.returncode == 0
    except Exception:  # noqa: BLE001
        return False


def _win_path(path) -> str:
    text = str(path)
    if text.startswith("/mnt/") and len(text) > 6:
        return text[5].upper() + ":" + text[6:].replace("/", "\\")
    return text


def _log(text: str) -> None:
    try:
        LOGS.mkdir(parents=True, exist_ok=True)
        with open(LOGS / "aws_boot.log", "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")
    except Exception:  # noqa: BLE001
        pass


def _candidates():
    out = []
    try:
        if MOTO_PY_FILE.exists():
            out.append(MOTO_PY_FILE.read_text(encoding="utf-8").strip())
    except Exception:  # noqa: BLE001
        pass
    if os.name == "nt":
        out.append(r"D:\Desktop\我的文件\01_云计算\云计算_备赛资料大全\awslab\.venv\Scripts\python.exe")
    else:
        out.append("/mnt/d/Desktop/我的文件/01_云计算/云计算_备赛资料大全/awslab/.venv/Scripts/python.exe")
    return [c for c in out if c and os.path.exists(c)]


def _reseed() -> bool:
    for attempt in (1, 2):
        try:
            proc = subprocess.run([sys.executable, str(SEED_SCRIPT)], capture_output=True, text=True, timeout=300)
        except Exception as exc:  # noqa: BLE001
            _log(f"seed attempt {attempt} exception: {exc}")
            time.sleep(3)
            continue
        _log(f"seed attempt {attempt} rc={proc.returncode} out={(proc.stdout or '').strip()[-200:]} err={(proc.stderr or '').strip()[-200:]}")
        if proc.returncode == 0:
            _LAST_SEED["ts"] = time.time()
            return True
        time.sleep(3)
    return False


def reseed() -> bool:
    """手动重新初始化赛场架构（幂等，只补缺失的 gameday-* 资源）。"""
    with _LOCK:
        _LAST_SEED["ts"] = 0.0
    return _reseed()


def ensure_baseline(cooldown: float = 30.0) -> bool:
    """API 起来了但赛场架构不见了（例如 moto 重启）时，重新跑一次种子脚本。"""
    now = time.time()
    with _LOCK:
        if now - _LAST_SEED["ts"] < cooldown:
            return False
        _LAST_SEED["ts"] = now
    _log("baseline missing -> reseed")
    return _reseed()


def ensure_moto(cooldown: float = 20.0, reseed: bool = True) -> bool:
    """端点没响应时尝试拉起一次 moto；成功后重跑种子脚本恢复赛场架构。"""
    now = time.time()
    with _LOCK:
        if now - _LAST["ts"] < cooldown:
            return api_ready(timeout=8)
        _LAST["ts"] = now
    if api_ready():
        return True
    for exe in _candidates():
        for attempt in (1, 2):
            try:
                LOGS.mkdir(parents=True, exist_ok=True)
                log_fh = open(LOGS / "moto.log", "a", encoding="utf-8", errors="replace")
                kwargs = {"stdout": log_fh, "stderr": subprocess.STDOUT}
                if os.name != "nt":
                    kwargs["start_new_session"] = True
                subprocess.Popen([exe, "-m", "moto.server", "-H", HOST, "-p", str(PORT)], **kwargs)
            except Exception as exc:  # noqa: BLE001
                _log(f"spawn attempt {attempt} failed {exe}: {exc}")
                continue
            _log(f"spawned moto attempt {attempt} via {exe}")
            for _ in range(30):
                time.sleep(1)
                if api_ready(timeout=10):
                    if reseed and not _reseed():
                        _log("reseed failed")
                    return True
            _log(f"moto attempt {attempt} did not become ready in time")
            time.sleep(3)
    return False
