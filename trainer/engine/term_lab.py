from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_DIR = ROOT / "python_lab"


def _run(args, timeout=30, env=None, cwd=None):
    try:
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env, cwd=cwd)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return 124, f"命令超时（超过 {timeout} 秒没有结束）"
    except Exception as exc:
        return 1, str(exc)


def exec_command(shell, command, timeout=30):
    command = (command or "").strip()
    if not command:
        return {"ok": False, "output": "请输入命令后再回车。"}
    if len(command) > 2000:
        return {"ok": False, "output": "命令太长了，超过 2000 个字符。"}
    if shell == "linux":
        wrapped = f"cd /opt/lab 2>/dev/null; {command}"
        code, out = _run(["docker.exe", "exec", "gameday-ec2-a1", "sh", "-c", wrapped], timeout=timeout)
    elif shell == "docker":
        script = (
            'docker() { if command -v docker.exe >/dev/null 2>&1; then docker.exe "$@"; '
            'else "/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe" "$@"; fi; }; '
            f"{command}"
        )
        code, out = _run(["/bin/bash", "-c", script], timeout=timeout)
    elif shell == "sql":
        code, out = _run(["docker.exe", "exec", "gameday-rds", "mysql", "-ugameday", "-pGameDay@2026", "--default-character-set=utf8mb4", "-t", "sql_lab", "-e", command], timeout=timeout)
        out = "\n".join(line for line in out.splitlines() if "Using a password on the command line" not in line).strip()
    elif shell == "python":
        code, out = _run(["python3", "-c", command], timeout=20, cwd=str(PY_DIR))
    elif shell == "aws":
        env = os.environ.copy()
        env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1", "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
        script = (
            'aws() { if command -v aws.exe >/dev/null 2>&1; then aws.exe --endpoint-url http://127.0.0.1:5001 --region us-east-1 "$@"; '
            'else "/mnt/c/Program Files/Amazon/AWSCLIV2/aws.exe" --endpoint-url http://127.0.0.1:5001 --region us-east-1 "$@"; fi; }; '
            f"{command}"
        )
        code, out = _run(["/bin/bash", "-c", script], timeout=timeout, env=env)
    else:
        return {"ok": False, "output": f"未知环境：{shell}"}
    if len(out) > 8000:
        out = out[:8000] + "\n…（输出太长，已截断）"
    if not out:
        out = "（命令执行成功，没有输出）" if code == 0 else f"（退出码 {code}，没有输出）"
    return {"ok": code == 0, "code": code, "output": out}


if __name__ == "__main__":
    print(json.dumps({s: exec_command(s, c) for s, c in [("linux", "pwd; ls"), ("docker", "docker ps --format '{{.Names}}' | head -3"), ("sql", "SHOW TABLES;"), ("python", "print(1+1)"), ("aws", "aws ec2 describe-vpcs --query 'Vpcs[].VpcId' --output text")]}, ensure_ascii=False, indent=2))