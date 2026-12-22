#!/usr/bin/env python3
"""比赛模拟 Server（与官方样题同款行为）

- 最多同时处理 max_concurrency(默认5) 个 HTTP 请求，正常返回 200
- 超过的进入排队队列；队列积压超过 max_queue 时返回 503
- 带 ?id=xxx 的请求会查数据库：命中则快速返回（额外得分），未命中则慢速处理并写入
- 所有请求写入日志文件（模拟 EFS 集中日志）
"""
import configparser
import datetime
import http.server
import os
import sqlite3
import sys
import threading
import time

BASE = os.path.dirname(os.path.abspath(__file__))
cfg = configparser.ConfigParser()
cfg.read(os.path.join(BASE, "server.conf"), encoding="utf-8")

PORT = int(cfg.get("server", "port", fallback="8080"))
MAX_CONC = int(cfg.get("server", "max_concurrency", fallback="5"))
MAX_QUEUE = int(cfg.get("server", "max_queue", fallback="10"))
WORK = float(cfg.get("server", "work_seconds", fallback="0.8"))
DB = cfg.get("server", "db", fallback=os.path.join(BASE, "test.db"))
LOG = cfg.get("server", "log", fallback=os.path.join(BASE, "logs", "server.log"))

# 启动前检查数据库（比赛里 Server 依赖 RDS，没初始化就起不来）
if not os.path.exists(DB):
    print(f"[FATAL] 数据库不存在：{DB}")
    print("   请先初始化数据库，例如：python3 init_db.py")
    sys.exit(1)
try:
    con = sqlite3.connect(DB, timeout=5)
    con.execute("SELECT id, value FROM RdsKillsTest LIMIT 1")
    con.close()
except sqlite3.Error as e:
    print(f"[FATAL] 数据库表 RdsKillsTest 不可用：{e}")
    print("   请确认已执行：create table RdsKillsTest(id varchar(255), value varchar(255));")
    sys.exit(1)

cond = threading.Condition()
active = 0
queued = 0


def log(line: str) -> None:
    os.makedirs(os.path.dirname(LOG) or ".", exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} {line}\n")


def acquire() -> bool:
    global active, queued
    with cond:
        if active < MAX_CONC:
            active += 1
            return True
        if queued >= MAX_QUEUE:
            return False
        queued += 1
        while active >= MAX_CONC:
            cond.wait()
        queued -= 1
        active += 1
        return True


def release() -> None:
    global active
    with cond:
        active -= 1
        cond.notify_all()


def db_lookup(id_: str):
    con = sqlite3.connect(DB, timeout=5)
    try:
        row = con.execute("SELECT value FROM RdsKillsTest WHERE id=?", (id_,)).fetchone()
        if row:
            return row[0]
        con.execute("INSERT INTO RdsKillsTest(id, value) VALUES(?, ?)", (id_, "v-" + id_))
        con.commit()
        return None
    finally:
        con.close()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body):
        data = (body + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/health"):
            self._send(200, "ok")
            return
        if not acquire():
            self._send(503, "503 queue full")
            log(f"503 {self.path}")
            return
        try:
            id_ = None
            if "?" in self.path:
                for kv in self.path.split("?", 1)[1].split("&"):
                    if kv.startswith("id="):
                        id_ = kv[3:]
            hit = db_lookup(id_) if id_ else None
            time.sleep(WORK * (0.1 if hit else 1.0))
            self._send(200, f"200 id={id_} hit={'Y' if hit else 'N'}")
            log(f"200 hit={'Y' if hit else 'N'} {self.path}")
        finally:
            release()


class Srv(http.server.ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128


if __name__ == "__main__":
    log(f"server start port={PORT} max_conc={MAX_CONC} max_queue={MAX_QUEUE} db={DB}")
    print(f"Server listening on 0.0.0.0:{PORT} (5 concurrent, queue {MAX_QUEUE})")
    Srv(("0.0.0.0", PORT), Handler).serve_forever()
