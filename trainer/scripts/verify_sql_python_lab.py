from __future__ import annotations
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8766"
REPORT = ROOT / "runtime" / "data" / "sql-python-lab-acceptance.json"


def call(path, data=None, timeout=600):
    payload = json.dumps(data or {}).encode()
    request = urllib.request.Request(BASE + path, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def run_lab(name, reset_path, check_path, solve_path):
    reset = call(reset_path)
    if not reset.get("ok"):
        raise SystemExit(f"{name} 重置失败：{reset.get('error')}")
    before = call(check_path)
    solved = call(solve_path, timeout=900)
    after = solved["result"]
    for item in after["results"]:
        print(("PASS " if item["pass"] else "FAIL ") + item["id"] + " — " + item["title"], flush=True)
    print(f"{name}: BEFORE={before['score']} AFTER={after['score']} MAX={after['max']}", flush=True)
    return {"before_score": before["score"], "after_score": after["score"], "max": after["max"], "all_pass": after["score"] == after["max"], "results": after["results"]}


def main():
    py_dir = ROOT / "python_lab"
    for script in py_dir.glob("[0-9][0-9]_*.py"):
        script.unlink()
    report = {
        "sql": run_lab("SQL", "/api/sql/reset", "/api/sql/check", "/api/sql/solve"),
        "python": run_lab("PYTHON", "/api/python/reset", "/api/python/check", "/api/python/solve"),
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not (report["sql"]["all_pass"] and report["python"]["all_pass"]):
        raise SystemExit("SQL_PYTHON_LAB_ACCEPTANCE_FAILED")
    print("SQL_PYTHON_LAB_ACCEPTANCE_ALL_PASS", flush=True)


if __name__ == "__main__":
    main()