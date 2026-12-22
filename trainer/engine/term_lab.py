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
    elif shell == "sqlcontest":
        code, probe = _run(["docker.exe", "inspect", "-f", "{{.State.Status}}", "contest-rds"], timeout=20)
        if code != 0 or probe.strip() != "running":
            return {"ok": False, "code": 1, "output": "还没有赛题数据库：请先在赛题任务书里创建 contest-db（RDS）"}
        try:
            import subprocess as _sp
            proc = _sp.run(["docker.exe", "exec", "-i", "-e", "MYSQL_PWD=GameDay@2026", "contest-rds", "mysql", "-ucontestadmin", "--default-character-set=utf8mb4", "-t"],
                           input=command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
            code, out = proc.returncode, ((proc.stdout or "") + (proc.stderr or "")).strip()
        except Exception as exc:
            code, out = 1, f"赛题 RDS 还没开通（先在赛题任务书里创建 contest-db）：{exc}"
        out = "\n".join(line for line in out.splitlines() if "Using a password on the command line" not in line).strip()
    elif shell == "contest":
        code, rows_raw = _run(["docker.exe", "ps", "--filter", "label=Project=contest", "--filter", "name=contest-ec2-",
                               "--format", "{{.Names}}\t{{.Label \"Name\"}}"], timeout=20)
        rows = [line.split("\t") for line in rows_raw.splitlines() if line.strip()]
        target = ""
        if command.startswith("@"):
            head, _, rest = command.partition(" ")
            want = head[1:].strip()
            for row in rows:
                name = row[0].strip()
                tag = row[1].strip() if len(row) > 1 else ""
                if want in (name, tag):
                    target, command = name, rest.strip()
                    break
            if not target:
                usable = "、".join((r[1].strip() if len(r) > 1 and r[1].strip() else r[0].strip()) for r in rows) or "（无）"
                return {"ok": False, "code": 1, "output": f"没有这台服务器；可用：{usable}"}
        elif rows:
            target = rows[0][0].strip()
        if not target:
            code, out = 1, "还没有赛题服务器：请先在赛题任务书里创建 contest-web-* 实例"
        else:
            code, out = _run(["docker.exe", "exec", target, "sh", "-c", f"cd /opt/gameday 2>/dev/null; {command}"], timeout=timeout)
    elif shell == "python":
        code, out = _run(["python3", "-c", command], timeout=20, cwd=str(PY_DIR))
    elif shell == "aws":
        env = os.environ.copy()
        env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1", "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
        script = (
            'aws() { local ep="--endpoint-url http://127.0.0.1:5001 --region us-east-1"; '
            'if command -v aws.exe >/dev/null 2>&1; then aws.exe $ep "$@"; return; fi; '
            'for p in /mnt/c/Users/*/AppData/Local/Programs/Amazon/AWSCLIV2/aws.exe "/mnt/c/Program Files/Amazon/AWSCLIV2/bin/aws.exe"; do '
            'if [ -x "$p" ]; then "$p" $ep "$@"; return; fi; done; '
            'echo "aws.exe not found: 请先安装 AWS CLI v2"; }; '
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