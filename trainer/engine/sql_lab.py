from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

DOCKER = "docker" if os.name == "nt" else "docker.exe"
RDS = "gameday-rds"
ROOT_PW = "GameDayRoot@2026"


def run(args, timeout=90):
    try:
        p = subprocess.run([DOCKER, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except Exception as exc:
        return 1, str(exc)


def sql(statement, db="sql_lab", timeout=90):
    return run(["exec", RDS, "mysql", "-uroot", f"-p{ROOT_PW}", "--default-character-set=utf8mb4", "-N", "-B", "-e", statement, db], timeout=timeout)


def rows(statement, db="sql_lab"):
    code, output = sql(statement, db)
    if code != 0:
        return []
    return [line.split("\t") for line in output.splitlines() if line and "Warning" not in line]


def scalar(statement, db="sql_lab"):
    result = rows(statement, db)
    return result[0][0] if result and result[0] else ""


def rds_ready():
    code, output = run(["inspect", "-f", "{{.State.Running}}", RDS], timeout=20)
    return code == 0 and "true" in output.lower()


SEED_SQL = """
DROP DATABASE IF EXISTS sql_lab;
CREATE DATABASE sql_lab CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
GRANT ALL PRIVILEGES ON sql_lab.* TO 'gameday'@'%' WITH GRANT OPTION;
GRANT CREATE USER ON *.* TO 'gameday'@'%';
DROP USER IF EXISTS 'monitor'@'%';
FLUSH PRIVILEGES;
USE sql_lab;
CREATE TABLE servers (id INT PRIMARY KEY, name VARCHAR(50), az VARCHAR(20), role VARCHAR(20), cpu INT, status VARCHAR(20));
INSERT INTO servers VALUES
 (1,'web-a','us-east-1a','web',4,'running'),
 (2,'web-b','us-east-1b','web',4,'running'),
 (3,'db-1','us-east-1a','db',8,'running'),
 (4,'efs-1','us-east-1b','storage',2,'degraded');
CREATE TABLE requests (id INT PRIMARY KEY, method VARCHAR(10), path VARCHAR(60), status INT, latency_ms INT);
INSERT INTO requests VALUES
 (1,'GET','/health',200,12),
 (2,'GET','/',200,35),
 (3,'POST','/api/items',201,80),
 (4,'GET','/slow',503,5000),
 (5,'GET','/missing',404,25),
 (6,'GET','/slow',503,4800),
 (7,'GET','/health',200,40),
 (8,'POST','/api/items',200,95);
CREATE TABLE incidents (id INT PRIMARY KEY, server_id INT, title VARCHAR(100));
INSERT INTO incidents VALUES
 (101,1,'high cpu'),
 (102,2,'disk full'),
 (103,4,'mount timeout');
CREATE TABLE scratch (id INT);
"""


def reset():
    if not rds_ready():
        return {"ok": False, "error": f"{RDS} 未运行，请先在赛场点“高可用演示”"}
    code, output = sql(SEED_SQL, db="test")
    if code != 0:
        return {"ok": False, "error": "初始化 SQL 练习库失败：" + output[-300:]}
    return {"ok": True, "database": "sql_lab", "user": "gameday", "password": "GameDay@2026", "host": "gameday-rds"}


def solve_create():
    sql("CREATE TABLE students (id INT PRIMARY KEY, name VARCHAR(50), score INT);")


def solve_insert():
    sql("INSERT INTO students VALUES (1,'alice',90),(2,'bob',80);")


def solve_select():
    sql("CREATE TABLE answer_select AS SELECT * FROM students WHERE score >= 85;")


def solve_update():
    sql("UPDATE students SET score = 95 WHERE name = 'bob';")


def solve_delete():
    sql("DELETE FROM requests WHERE id = 5;")


def solve_alter():
    sql("ALTER TABLE students ADD COLUMN grade VARCHAR(10);")


def solve_grade():
    sql("UPDATE students SET grade = 'A' WHERE score > 90;")


def solve_logs_table():
    sql("CREATE TABLE exam_logs (id INT AUTO_INCREMENT PRIMARY KEY, student_id INT, note VARCHAR(100));")


def solve_logs_insert():
    sql("INSERT INTO exam_logs (student_id, note) SELECT id, 'passed' FROM students WHERE score > 90;")


def solve_count():
    sql("CREATE TABLE answer_count AS SELECT COUNT(*) AS cnt FROM test.RdsKillsTest;")


def solve_group():
    sql("CREATE TABLE answer_group AS SELECT status, COUNT(*) AS cnt FROM requests GROUP BY status;")


def solve_join():
    sql("CREATE TABLE answer_join AS SELECT s.name AS server_name, i.title AS incident FROM servers s JOIN incidents i ON s.id = i.server_id;")


def solve_slow():
    sql("CREATE TABLE answer_slow AS SELECT id, method, latency_ms FROM requests ORDER BY latency_ms DESC LIMIT 3;")


def solve_user():
    sql("CREATE USER 'monitor'@'%' IDENTIFIED BY 'Monitor@2026';")


def solve_grant():
    sql("GRANT SELECT ON sql_lab.* TO 'monitor'@'%';")


def solve_index():
    sql("CREATE INDEX idx_requests_status ON requests(status);")


def solve_view():
    sql("CREATE VIEW v_503 AS SELECT id, method, latency_ms FROM requests WHERE status = 503;")


def solve_fix():
    sql("UPDATE servers SET status = 'running' WHERE status = 'degraded';")


def solve_like():
    sql("CREATE TABLE answer_like AS SELECT name FROM servers WHERE name LIKE 'web%';")


def solve_drop_scratch():
    sql("DROP TABLE scratch;")


def _names(table, column="name"):
    return sorted(r[0] for r in rows(f"SELECT {column} FROM {table}") if r)


TASKS = [
    {"id": "create", "title": "建表 students（id 主键、name、score）", "points": 5,
     "cmd": "CREATE TABLE students (id INT PRIMARY KEY, name VARCHAR(50), score INT);",
     "hint": "CREATE TABLE 表名 (列名 类型, ...); 主键写 PRIMARY KEY", "solve": solve_create,
     "check": lambda: scalar("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='sql_lab' AND table_name='students'") == "1" and scalar("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='sql_lab' AND table_name='students' AND column_name IN ('id','name','score')") == "3"},
    {"id": "insert", "title": "插入两行数据", "points": 5,
     "cmd": "INSERT INTO students VALUES (1,'alice',90),(2,'bob',80);",
     "hint": "INSERT INTO 表 VALUES (值1,值2,...),(值1,值2,...);", "solve": solve_insert,
     "check": lambda: _names("students") == ["alice", "bob"] and scalar("SELECT COUNT(*) FROM students") == "2"},
    {"id": "select", "title": "条件查询并保存结果表", "points": 5,
     "cmd": "CREATE TABLE answer_select AS SELECT * FROM students WHERE score >= 85;",
     "hint": "CREATE TABLE 新表 AS SELECT ... WHERE 条件; 把查询结果存下来才算数", "solve": solve_select,
     "check": lambda: rows("SELECT name, score FROM answer_select ORDER BY score DESC") == [["alice", "90"]]},
    {"id": "update", "title": "把 bob 的分数改成 95", "points": 5,
     "cmd": "UPDATE students SET score = 95 WHERE name = 'bob';",
     "hint": "UPDATE 表 SET 列=值 WHERE 条件; 忘写 WHERE 会改掉全表", "solve": solve_update,
     "check": lambda: scalar("SELECT score FROM students WHERE name='bob'") == "95"},
    {"id": "delete", "title": "删除 requests 里 id=5 的那条记录", "points": 5,
     "cmd": "DELETE FROM requests WHERE id = 5;",
     "hint": "DELETE FROM 表 WHERE 条件; 同样不能忘 WHERE", "solve": solve_delete,
     "check": lambda: scalar("SELECT COUNT(*) FROM requests WHERE id=5") == "0" and scalar("SELECT COUNT(*) FROM requests") == "7"},
    {"id": "alter", "title": "给表增加一列 grade", "points": 5,
     "cmd": "ALTER TABLE students ADD COLUMN grade VARCHAR(10);",
     "hint": "ALTER TABLE 表 ADD COLUMN 列名 类型;", "solve": solve_alter,
     "check": lambda: scalar("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='sql_lab' AND table_name='students' AND column_name='grade'") == "1"},
    {"id": "grade", "title": "把高于 90 分的学生标记为 A", "points": 5,
     "cmd": "UPDATE students SET grade = 'A' WHERE score > 90;",
     "hint": "字符串用单引号，条件写 score > 90（不包含 90）", "solve": solve_grade,
     "check": lambda: rows("SELECT name FROM students WHERE grade='A'") == [["bob"]]},
    {"id": "logtable", "title": "建 exam_logs 表（自增主键）", "points": 5,
     "cmd": "CREATE TABLE exam_logs (id INT AUTO_INCREMENT PRIMARY KEY, student_id INT, note VARCHAR(100));",
     "hint": "AUTO_INCREMENT 写在主键列上，让 id 自动加 1", "solve": solve_logs_table,
     "check": lambda: scalar("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='sql_lab' AND table_name='exam_logs' AND column_name IN ('id','student_id','note')") == "3" and scalar("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='sql_lab' AND table_name='exam_logs' AND extra LIKE '%auto_increment%'") == "1"},
    {"id": "loginsert", "title": "用查询结果批量插入日志", "points": 5,
     "cmd": "INSERT INTO exam_logs (student_id, note) SELECT id, 'passed' FROM students WHERE score > 90;",
     "hint": "INSERT INTO ... (列) SELECT 列, 常量 FROM ...;", "solve": solve_logs_insert,
     "check": lambda: rows("SELECT student_id, note FROM exam_logs") == [["2", "passed"]]},
    {"id": "count", "title": "跨库统计比赛表 RdsKillsTest 行数", "points": 5,
     "cmd": "CREATE TABLE answer_count AS SELECT COUNT(*) AS cnt FROM test.RdsKillsTest;",
     "hint": "跨库写 库名.表名；COUNT(*) 统计行数", "solve": solve_count,
     "check": lambda: scalar("SELECT cnt FROM answer_count").isdigit() and int(scalar("SELECT cnt FROM answer_count")) >= 1},
    {"id": "group", "title": "按状态分组统计请求数", "points": 5,
     "cmd": "CREATE TABLE answer_group AS SELECT status, COUNT(*) AS cnt FROM requests GROUP BY status;",
     "hint": "SELECT 分组列, COUNT(*) AS 别名 FROM 表 GROUP BY 分组列;", "solve": solve_group,
     "check": lambda: scalar("SELECT cnt FROM answer_group WHERE status=503") == "2"},
    {"id": "join", "title": "两表关联：服务器对应的故障", "points": 5,
     "cmd": "CREATE TABLE answer_join AS SELECT s.name AS server_name, i.title AS incident FROM servers s JOIN incidents i ON s.id = i.server_id;",
     "hint": "JOIN 表 ON 条件；给表起短名 s、i 更好写", "solve": solve_join,
     "check": lambda: scalar("SELECT COUNT(*) FROM answer_join") == "3" and "efs-1" in _names("answer_join", "server_name")},
    {"id": "slow", "title": "找出最慢的 3 条请求", "points": 5,
     "cmd": "CREATE TABLE answer_slow AS SELECT id, method, latency_ms FROM requests ORDER BY latency_ms DESC LIMIT 3;",
     "hint": "ORDER BY 列 DESC 降序，LIMIT 3 取前 3 行", "solve": solve_slow,
     "check": lambda: sorted(r[0] for r in rows("SELECT id FROM answer_slow")) == ["4", "6", "8"]},
    {"id": "user", "title": "创建只读监控账号 monitor", "points": 5,
     "cmd": "CREATE USER 'monitor'@'%' IDENTIFIED BY 'Monitor@2026';",
     "hint": "CREATE USER '用户名'@'%' IDENTIFIED BY '密码';", "solve": solve_user,
     "check": lambda: scalar("SELECT COUNT(*) FROM mysql.user WHERE user='monitor' AND host='%'", "mysql") == "1"},
    {"id": "grant", "title": "只给 monitor 查 sql_lab 的权限", "points": 5,
     "cmd": "GRANT SELECT ON sql_lab.* TO 'monitor'@'%';",
     "hint": "GRANT SELECT ON 库名.* TO '用户'@'%'; 只给 SELECT，别给 ALL", "solve": solve_grant,
     "check": lambda: any("SELECT ON `sql_lab`.*" in " ".join(r) for r in rows("SHOW GRANTS FOR 'monitor'@'%'", "mysql"))},
    {"id": "index", "title": "给 requests.status 建索引", "points": 5,
     "cmd": "CREATE INDEX idx_requests_status ON requests(status);",
     "hint": "CREATE INDEX 索引名 ON 表(列名);", "solve": solve_index,
     "check": lambda: scalar("SELECT COUNT(DISTINCT index_name) FROM information_schema.statistics WHERE table_schema='sql_lab' AND table_name='requests' AND index_name='idx_requests_status'") == "1"},
    {"id": "view", "title": "建视图 v_503 只看 503 请求", "points": 5,
     "cmd": "CREATE VIEW v_503 AS SELECT id, method, latency_ms FROM requests WHERE status = 503;",
     "hint": "CREATE VIEW 视图名 AS SELECT ...;", "solve": solve_view,
     "check": lambda: scalar("SELECT COUNT(*) FROM information_schema.views WHERE table_schema='sql_lab' AND table_name='v_503' AND view_definition LIKE '%503%'") == "1"},
    {"id": "fix", "title": "把 degraded 的服务器改回 running", "points": 5,
     "cmd": "UPDATE servers SET status = 'running' WHERE status = 'degraded';",
     "hint": "条件写在 WHERE status = 'degraded'", "solve": solve_fix,
     "check": lambda: scalar("SELECT COUNT(*) FROM servers WHERE status<>'running'") == "0" and scalar("SELECT COUNT(*) FROM servers") == "4"},
    {"id": "like", "title": "模糊查询：所有 web 开头的服务器", "points": 5,
     "cmd": "CREATE TABLE answer_like AS SELECT name FROM servers WHERE name LIKE 'web%';",
     "hint": "% 代表任意字符，'web%' 就是 web 开头", "solve": solve_like,
     "check": lambda: _names("answer_like") == ["web-a", "web-b"]},
    {"id": "drop", "title": "删除临时表 scratch", "points": 5,
     "cmd": "DROP TABLE scratch;",
     "hint": "DROP TABLE 表名; 删表前一定看清表名", "solve": solve_drop_scratch,
     "check": lambda: scalar("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='sql_lab' AND table_name='scratch'") == "0"},
]


def task_list():
    return [{"id": t["id"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all():
    if not rds_ready():
        return {"score": 0, "max": sum(t["points"] for t in TASKS), "error": f"{RDS} 未运行，请先在赛场点“高可用演示”", "results": []}
    results = []
    total = 0
    for task in TASKS:
        try:
            ok = bool(task["check"]())
            detail = "通过" if ok else "表里还不对，对照命令再执行一次"
        except Exception as exc:
            ok, detail = False, f"检查异常：{exc}"
        earned = task["points"] if ok else 0
        total += earned
        results.append({"id": task["id"], "title": task["title"], "points": task["points"], "earned": earned, "pass": ok, "detail": detail})
    return {"score": total, "max": sum(t["points"] for t in TASKS), "results": results}


def solve_all():
    for task in TASKS:
        task["solve"]()


if __name__ == "__main__":
    print(json.dumps(check_all(), ensure_ascii=False, indent=2))