from __future__ import annotations
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "python_lab"

ACCESS_LOG = "\n".join([
    '{"time":"2026-12-21T08:00:01","path":"/health","status":200}',
    '{"time":"2026-12-21T08:00:05","path":"/","status":200}',
    '{"time":"2026-12-21T08:00:09","path":"/slow","status":503}',
    '{"time":"2026-12-21T08:00:13","path":"/health","status":200}',
    '{"time":"2026-12-21T08:00:17","path":"/missing","status":404}',
    '{"time":"2026-12-21T08:00:21","path":"/slow","status":503}',
]) + "\n"

SERVERS_JSON = json.dumps({"servers": [
    {"name": "web-a", "az": "us-east-1a", "status": "running"},
    {"name": "web-b", "az": "us-east-1b", "status": "running"},
    {"name": "db-1", "az": "us-east-1a", "status": "running"},
    {"name": "efs-1", "az": "us-east-1b", "status": "degraded"},
]}, ensure_ascii=False, indent=2) + "\n"


def reset():
    LAB.mkdir(parents=True, exist_ok=True)
    (LAB / "access.jsonl").write_text(ACCESS_LOG, encoding="utf-8")
    (LAB / "servers.json").write_text(SERVERS_JSON, encoding="utf-8")
    return {"ok": True, "lab_dir": str(LAB)}


def _python_exe():
    """优先用 Windows 的 python：在 WSL 里跑 python3 连不上 Windows 的 127.0.0.1（本地 AWS API）。"""
    if os.name == "nt":
        return "python"
    try:
        note = ROOT / "runtime" / "data" / "moto_python.txt"
        path = note.read_text(encoding="utf-8").strip()
        if len(path) > 2 and path[1] == ":":
            return "/mnt/" + path[0].lower() + path[2:].replace("\\", "/")
    except Exception:  # noqa: BLE001
        pass
    try:
        import aws_boot  # 复用本地 AWS API 用的那个 python（一定装了 boto3）
        for exe in aws_boot._candidates():
            if exe and "python" in str(exe).lower():
                return exe
    except Exception:  # noqa: BLE001
        pass
    return "python3"


def run_script(filename, args=None, timeout=25):
    path = LAB / filename
    if not path.exists():
        return False, f"文件不存在：{filename}"
    try:
        env = os.environ.copy()
        env.update({"AWS_ENDPOINT_URL": "http://127.0.0.1:5001", "AWS_ACCESS_KEY_ID": "test",
                    "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1",
                    # 从 WSL 启动 Windows python 时，只有列在 WSLENV 里的变量才会传过去
                    "WSLENV": "AWS_ENDPOINT_URL:AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION"})
        p = subprocess.run([_python_exe(), filename, *(args or [])], cwd=str(LAB), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return False, "运行超时（超过 25 秒）"
    except Exception as exc:
        return False, f"无法运行：{exc}"
    if p.returncode != 0:
        err = (p.stderr or "").strip().splitlines()
        return False, "运行报错：" + (err[-1] if err else "未知错误")
    return True, (p.stdout or "").strip()


def check_output(filename, expected, args=None):
    ok, output = run_script(filename, args)
    if not ok:
        return False, output
    if output == expected:
        return True, "输出正确"
    return False, f"输出是 {output[:120]!r}，期望 {expected[:120]!r}"


TASKS = [
    {"id": "hello", "file": "01_hello.py", "title": "打印一句话", "points": 10,
     "goal": "写脚本 01_hello.py，运行后只输出一行：hello cloud",
     "hint": 'print("hello cloud")', "expected": "hello cloud", "args": None},
    {"id": "vars", "file": "02_vars.py", "title": "变量与 f-string", "points": 10,
     "goal": "定义变量 name = \"cloud\"、year = 2026，用 f-string 输出：cloud 2026",
     "hint": 'name = "cloud"\nyear = 2026\nprint(f"{name} {year}")', "expected": "cloud 2026", "args": None},
    {"id": "loop", "file": "03_loop.py", "title": "for 循环累加", "points": 10,
     "goal": "用 for 循环把 1 到 10 加起来，输出总和",
     "hint": "total = 0\nfor i in range(1, 11):\n    total += i\nprint(total)", "expected": "55", "args": None},
    {"id": "func", "file": "04_func.py", "title": "定义函数", "points": 10,
     "goal": "定义函数 add(a, b) 返回两数之和，输出 add(3, 4) 的结果",
     "hint": "def add(a, b):\n    return a + b\nprint(add(3, 4))", "expected": "7", "args": None},
    {"id": "list", "file": "05_list.py", "title": "列表三连：最大、最小、平均", "points": 10,
     "goal": "nums = [3, 1, 4, 1, 5, 9, 2, 6]，分三行输出：最大值、最小值、平均值（保留两位小数）",
     "hint": 'nums = [3, 1, 4, 1, 5, 9, 2, 6]\nprint(max(nums))\nprint(min(nums))\nprint(f"{sum(nums)/len(nums):.2f}")', "expected": "9\n1\n3.88", "args": None},
    {"id": "dict", "file": "06_dict.py", "title": "字典统计字母次数", "points": 10,
     "goal": "统计字符串 \"abracadabra\" 中每个字母出现的次数，输出字母 a 的次数",
     "hint": 'counts = {}\nfor ch in "abracadabra":\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts["a"])', "expected": "5", "args": None},
    {"id": "file", "file": "07_file.py", "title": "读文件统计 503", "points": 10,
     "goal": "读取同目录下的 access.jsonl，统计 status 为 503 的行数并输出",
     "hint": 'count = 0\nfor line in open("access.jsonl", encoding="utf-8"):\n    if \'"status":503\' in line:\n        count += 1\nprint(count)', "expected": "2", "args": None},
    {"id": "json", "file": "08_json.py", "title": "读 JSON 统计 running", "points": 10,
     "goal": "读取同目录下的 servers.json，输出 status 为 running 的服务器数量",
     "hint": 'import json\ndata = json.load(open("servers.json", encoding="utf-8"))\nprint(sum(1 for s in data["servers"] if s["status"] == "running"))', "expected": "3", "args": None},
    {"id": "health", "file": "09_health.py", "title": "调用健康检查接口", "points": 10,
     "goal": "用 urllib 请求 http://127.0.0.1:18101/health，解析返回的 JSON，输出其中 status 字段的值",
     "hint": 'import json, urllib.request\nwith urllib.request.urlopen("http://127.0.0.1:18101/health", timeout=5) as r:\n    print(json.load(r)["status"])', "expected": "ok", "args": None},
    {"id": "args", "file": "10_args.py", "title": "接收命令行参数", "points": 10,
     "goal": "用 sys.argv[1] 接收名字，输出：Hello, 名字（判分时会运行 python3 10_args.py cloud，应输出 Hello, cloud）",
     "hint": 'import sys\nprint(f"Hello, {sys.argv[1]}")', "expected": "Hello, cloud", "args": ["cloud"]},
    {"id": "boto3_bucket", "file": "11_boto3_bucket.py", "title": "boto3 创建 S3 桶", "points": 10,
     "goal": "用 boto3 在 us-east-1 创建名为 gameday-python-lab 的 S3 桶（已存在就跳过），然后列出所有桶，如果这个桶在列表里就输出桶名，否则输出 missing",
     "hint": 'import os, boto3\ns3 = boto3.client("s3", region_name="us-east-1",\n                  endpoint_url=os.environ.get("AWS_ENDPOINT_URL", "http://127.0.0.1:5001"),\n                  aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),\n                  aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"))\ntry:\n    s3.create_bucket(Bucket="gameday-python-lab")\nexcept Exception:\n    pass\nnames = [b["Name"] for b in s3.list_buckets()["Buckets"]]\nprint("gameday-python-lab" if "gameday-python-lab" in names else "missing")',
     "expected": "gameday-python-lab", "args": None},
    {"id": "boto3_object", "file": "12_boto3_object.py", "title": "boto3 上传并读回对象", "points": 10,
     "goal": "先完成第 11 题。往桶 gameday-python-lab 上传对象 hello.txt（内容 cloud），再读回来输出它的内容",
     "hint": 'import os, boto3\ns3 = boto3.client("s3", region_name="us-east-1",\n                  endpoint_url=os.environ.get("AWS_ENDPOINT_URL", "http://127.0.0.1:5001"),\n                  aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),\n                  aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"))\ns3.put_object(Bucket="gameday-python-lab", Key="hello.txt", Body=b"cloud")\nbody = s3.get_object(Bucket="gameday-python-lab", Key="hello.txt")["Body"].read().decode()\nprint(body)',
     "expected": "cloud", "args": None},
    {"id": "boto3_list", "file": "13_boto3_list.py", "title": "boto3 列出桶内对象", "points": 10,
     "goal": "先完成第 12 题。列出桶 gameday-python-lab 里的对象，输出对象数量（只放 hello.txt 就是 1）",
     "hint": 'import os, boto3\ns3 = boto3.client("s3", region_name="us-east-1",\n                  endpoint_url=os.environ.get("AWS_ENDPOINT_URL", "http://127.0.0.1:5001"),\n                  aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),\n                  aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"))\nresp = s3.list_objects_v2(Bucket="gameday-python-lab")\nprint(resp.get("KeyCount", 0))',
     "expected": "1", "args": None},
    {"id": "log_stats", "file": "14_log_stats.py", "title": "日志按状态码汇总", "points": 10,
     "goal": "读取 access.jsonl，按状态码统计次数，按状态码从小到大输出，格式：200:3 404:1 503:2（用空格分隔）",
     "hint": 'import json\nfrom collections import Counter\nc = Counter()\nfor line in open("access.jsonl", encoding="utf-8"):\n    c[json.loads(line)["status"]] += 1\nprint(" ".join(f"{k}:{c[k]}" for k in sorted(c)))',
     "expected": "200:3 404:1 503:2", "args": None},
    {"id": "retry", "file": "15_retry.py", "title": "健康检查带重试", "points": 10,
     "goal": "写函数 get_code(url)：请求失败就重试 3 次；成功返回 HTTP 状态码，3 次都失败返回字符串 DOWN。然后输出两行：第一行是 http://127.0.0.1:18101/health 的结果，第二行是 http://127.0.0.1:1/health 的结果",
     "hint": 'import urllib.request\n\ndef get_code(url, retries=3):\n    for _ in range(retries):\n        try:\n            with urllib.request.urlopen(url, timeout=3) as r:\n                return r.status\n        except Exception:\n            continue\n    return "DOWN"\n\nprint(get_code("http://127.0.0.1:18101/health"))\nprint(get_code("http://127.0.0.1:1/health"))',
     "expected": "200\nDOWN", "args": None},
]


def task_list():
    return [{"id": t["id"], "file": t["file"], "title": t["title"], "points": t["points"], "goal": t["goal"], "hint": t["hint"], "args": t.get("args")} for t in TASKS]


def check_all():
    LAB.mkdir(parents=True, exist_ok=True)
    results = []
    total = 0
    for task in TASKS:
        ok, detail = check_output(task["file"], task["expected"], task.get("args"))
        earned = task["points"] if ok else 0
        total += earned
        results.append({"id": task["id"], "file": task["file"], "title": task["title"], "points": task["points"], "earned": earned, "pass": ok, "detail": detail})
    return {"score": total, "max": sum(t["points"] for t in TASKS), "results": results}


def solve_all():
    for task in TASKS:
        (LAB / task["file"]).write_text(task["hint"] + "\n", encoding="utf-8")

def _safe_file(filename):
    if not re.fullmatch(r"\d{2}_[A-Za-z0-9_]+\.py", filename or ""):
        return None
    if not any(t["file"] == filename for t in TASKS):
        return None
    return LAB / filename


def read_file(filename):
    path = _safe_file(filename)
    if path is None:
        return {"ok": False, "error": "文件名不在本课程允许范围内"}
    if path.exists():
        content = path.read_text(encoding="utf-8", errors="replace")
    else:
        content = "# " + filename + "\n# 在这里写代码，然后点「保存并运行」\n\n"
    return {"ok": True, "file": filename, "content": content}


def save_file(filename, content, run=True):
    path = _safe_file(filename)
    if path is None:
        return {"ok": False, "error": "文件名不在本课程允许范围内"}
    if len(content) > 100000:
        return {"ok": False, "error": "代码太长（最多 100KB）"}
    LAB.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".py.tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)
    if not run:
        return {"ok": True, "saved": True}
    task = next(t for t in TASKS if t["file"] == filename)
    ok, output = run_script(filename, task.get("args"), timeout=35)
    return {"ok": ok, "saved": True, "output": output, "file": filename}
