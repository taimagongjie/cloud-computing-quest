from __future__ import annotations
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8766"
REPORT = ROOT / "runtime" / "data" / "download-lab-acceptance.json"


def call(path, data=None, timeout=600):
    payload = json.dumps(data or {}).encode()
    request = urllib.request.Request(BASE + path, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def main():
    reset = call("/api/download/reset")
    if not reset.get("ok"):
        raise SystemExit(f"重置失败：{reset.get('error')}")
    before = call("/api/download/check")
    solved = call("/api/download/solve", timeout=900)
    after = solved["result"]
    report = {"before_score": before["score"], "after_score": after["score"], "max": after["max"], "all_pass": after["score"] == after["max"], "results": after["results"]}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in after["results"]:
        print(("PASS " if item["pass"] else "FAIL ") + item["id"] + " — " + item["title"], flush=True)
    print(f"DOWNLOAD: BEFORE={before['score']} AFTER={after['score']} MAX={after['max']}", flush=True)
    if not report["all_pass"]:
        raise SystemExit("DOWNLOAD_LAB_ACCEPTANCE_FAILED")
    print("DOWNLOAD_LAB_ACCEPTANCE_ALL_PASS", flush=True)


if __name__ == "__main__":
    main()