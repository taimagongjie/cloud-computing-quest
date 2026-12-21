from __future__ import annotations
import json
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


def run_script(filename, args=None, timeout=25):
    path = LAB / filename
    if not path.exists():
        return False, f"文件不存在：{filename}"
    try:
        p = subprocess.run(["python3", filename, *(args or [])], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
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
]


def task_list():
    return [{"id": t["id"], "file": t["file"], "title": t["title"], "points": t["points"], "goal": t["goal"], "hint": t["hint"]} for t in TASKS]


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