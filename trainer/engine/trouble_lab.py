# -*- coding: utf-8 -*-
"""故障排除实训：真的把赛题环境弄坏，选手用真实命令排查并修复，再判分。

真实类故障（kind=real）：症状真实出现（服务挂、挂载掉、表没了、容量被改小、端口错），
    判分看真实运行状态（服务是否 active、健康检查是否 200、挂载是否在、表是否存在、真实台数）。
配置类故障（kind=aws）：只改 AWS 资源状态；本机真实负载均衡不模拟安全组拦截/健康检查路径，
    所以真实流量不受影响，判分只看 AWS 资源状态（页面里已标注）。
"""
from __future__ import annotations

import json
import random
import time
from pathlib import Path

import contest_lab as cl
import contest_real as cr

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "runtime" / "data" / "trouble.json"


def _load():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"injected": {}, "history": []}


def _save(state):
    try:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def _status(force=True):
    return cr.status(force=force)


def _web(st=None):
    st = st or _status()
    return [c for c in st["containers"] if (c.get("tag") or "").startswith("contest-web-")]


def _pick_web(st=None):
    web = [c for c in _web(st) if c["healthy"]]
    return web[0] if web else None


def _last_line(text):
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return lines[-1] if lines else ""


# ---------------- 故障 1：Web 服务被停掉 ----------------
def _inj_server_down(st):
    c = _pick_web(st)
    if not c:
        return None, "没有健康的赛题 Web 服务器可下手"
    cr._docker("exec", c["name"], "systemctl", "stop", "gameday", timeout=40)
    return {"container": c["name"], "tag": c["tag"], "http": c["http"]}, f"已在 {c['tag']} 上停掉 gameday 服务"


def _chk_server_down(meta):
    _, out = cr._docker("exec", meta["container"], "systemctl", "is-active", "gameday", timeout=25)
    active = _last_line(out)
    code, _ = cr._http_json(f"http://127.0.0.1:{meta['http']}/health", timeout=3)
    return (active == "active" and code == 200), f"gameday 服务={active}，健康检查={code}"


def _fix_server_down(meta):
    cr._docker("exec", meta["container"], "systemctl", "start", "gameday", timeout=40)
    return f"已在 {meta['tag']} 上启动 gameday 服务"


# ---------------- 故障 2：EFS 共享日志没挂载 ----------------
def _inj_efs(st):
    if st["efs"]["mounted"] < 2:
        return None, "EFS 还没挂到 2 台服务器上，先把架构搭完整"
    c = _pick_web(st)
    if not c:
        return None, "没有健康的赛题 Web 服务器可下手"
    cr._docker("exec", c["name"], "systemctl", "stop", "var-log-efs.mount", timeout=40)
    return {"container": c["name"], "tag": c["tag"]}, f"已在 {c['tag']} 上停掉 /var/log/efs 挂载"


def _chk_efs(meta):
    _, out = cr._docker("exec", meta["container"], "systemctl", "is-active", "var-log-efs.mount", timeout=25)
    active = _last_line(out)
    _, mnt = cr._docker("exec", meta["container"], "sh", "-c", "mount | grep -c ' /var/log/efs '", timeout=25)
    mounted = _last_line(mnt).startswith("1")
    return (active == "active" and mounted), f"挂载单元={active}，实际挂载={'是' if mounted else '否'}"


def _fix_efs(meta):
    cr._docker("exec", meta["container"], "systemctl", "start", "var-log-efs.mount", timeout=45)
    return f"已在 {meta['tag']} 上重新挂载 /var/log/efs"


# ---------------- 故障 3：数据库表被删 ----------------
def _inj_rds(st):
    if not st["rds"]["running"]:
        return None, "赛题 RDS 没起来"
    if not cr.rds_table_exists():
        return None, "test.RdsKillsTest 本来就不存在：先在「赛题 SQL」终端执行官方初始化 SQL"
    cr._mysql_root("DROP TABLE IF EXISTS test.RdsKillsTest;", timeout=30)
    return {}, "已删除 test.RdsKillsTest 表"


def _chk_rds(meta):
    ok = cr.rds_table_exists()
    return ok, "test.RdsKillsTest 已存在" if ok else "test.RdsKillsTest 还是没有"


def _fix_rds(meta):
    sql = ("CREATE DATABASE IF NOT EXISTS test;\nUSE test;\n"
           "CREATE TABLE IF NOT EXISTS RdsKillsTest(id varchar(255), value varchar(255));")
    res = cr.run_official_sql(sql)
    return "已重新建表 test.RdsKillsTest" if res.get("ok") else f"执行失败：{(res.get('output') or '')[:140]}"


# ---------------- 故障 4：自动伸缩期望容量被改小 ----------------
def _inj_asg(st):
    if not cl.by_name(cl.all_asgs(), "contest-asg", key="AutoScalingGroupName"):
        return None, "没有 contest-asg"
    code, out = cl.aws("autoscaling", "update-auto-scaling-group", "--auto-scaling-group-name", "contest-asg",
                       "--min-size", "1", "--desired-capacity", "1", timeout=30)
    if code != 0:
        return None, f"改期望容量失败：{out[:140]}"
    cr.sync()
    return {}, "已把 contest-asg 期望容量改成 1（真实服务器被缩到 1 台）"


def _chk_asg(meta):
    asg = cl.by_name(cl.all_asgs(), "contest-asg", key="AutoScalingGroupName") or {}
    desired = int(asg.get("DesiredCapacity", 0) or 0)
    running = len([c for c in _status()["containers"] if c["healthy"]])
    return (desired >= 2 and running >= 2), f"AWS 期望容量={desired}，真实健康服务器={running} 台"


def _fix_asg(meta):
    cl.aws("autoscaling", "update-auto-scaling-group", "--auto-scaling-group-name", "contest-asg",
           "--min-size", "2", "--desired-capacity", "2", timeout=30)
    cr.sync()
    return "已把期望容量改回 2，并同步真实服务器"


# ---------------- 故障 5：服务监听端口被改错 ----------------
def _inj_port(st):
    c = _pick_web(st)
    if not c:
        return None, "没有健康的赛题 Web 服务器可下手"
    code, out = cr._docker("exec", c["name"], "sh", "-c",
                           "sed -i 's/\"port\": 80/\"port\": 8080/' /opt/gameday/server.json && systemctl restart gameday",
                           timeout=45)
    if code != 0:
        return None, f"改端口失败：{out[:140]}"
    return {"container": c["name"], "tag": c["tag"], "http": c["http"]}, f"已把 {c['tag']} 的服务端口改成 8080"


def _chk_port(meta):
    _, out = cr._docker("exec", meta["container"], "sh", "-c", "grep -o '\"port\": [0-9]*' /opt/gameday/server.json", timeout=20)
    port_ok = "80" in _last_line(out).replace("8080", "")
    code, _ = cr._http_json(f"http://127.0.0.1:{meta['http']}/health", timeout=3)
    return (port_ok and code == 200), f"配置端口={_last_line(out)}，健康检查={code}"


def _fix_port(meta):
    cr._docker("exec", meta["container"], "sh", "-c",
               "sed -i 's/\"port\": 8080/\"port\": 80/' /opt/gameday/server.json && systemctl restart gameday", timeout=45)
    return f"已把 {meta['tag']} 的端口改回 80 并重启服务"


# ---------------- 故障 6：安全组没放行 ALB→EC2 的 80（配置类） ----------------
def _sg_ids():
    return cl.contest_sg("contest-ec2-sg"), cl.contest_sg("contest-alb-sg")


def _sg_allows_80(ec2_sg, alb_sg):
    for perm in (ec2_sg or {}).get("IpPermissions", []) or []:
        if perm.get("IpProtocol") != "tcp":
            continue
        low, high = int(perm.get("FromPort", 0) or 0), int(perm.get("ToPort", 65535) or 65535)
        if not (low <= 80 <= high):
            continue
        for pair in perm.get("UserIdGroupPairs", []) or []:
            if pair.get("GroupId") == (alb_sg or {}).get("GroupId"):
                return True
        for ip in perm.get("IpRanges", []) or []:
            if ip.get("CidrIp") == "0.0.0.0/0":
                return True
    return False


def _inj_sg(st):
    ec2_sg, alb_sg = _sg_ids()
    if not ec2_sg or not alb_sg:
        return None, "缺少 contest-ec2-sg / contest-alb-sg"
    if not _sg_allows_80(ec2_sg, alb_sg):
        return None, "contest-ec2-sg 本来就没放行 ALB 的 80，先把架构搭对"
    code, out = cl.aws("ec2", "revoke-security-group-ingress", "--group-id", ec2_sg["GroupId"],
                       "--protocol", "tcp", "--port", "80", "--source-group", alb_sg["GroupId"], timeout=30)
    if code != 0:
        return None, f"撤销规则失败：{out[:140]}"
    return {"group": ec2_sg["GroupId"], "source": alb_sg["GroupId"]}, "已撤销 contest-ec2-sg 上来自 ALB 的 80 端口规则"


def _chk_sg(meta):
    ec2_sg, alb_sg = _sg_ids()
    ok = _sg_allows_80(ec2_sg, alb_sg)
    return ok, "已放行 ALB→EC2 的 80" if ok else "contest-ec2-sg 还没放行来自 contest-alb-sg 的 80"


def _fix_sg(meta):
    ec2_sg, alb_sg = _sg_ids()
    if not ec2_sg or not alb_sg:
        return "安全组不存在"
    code, out = cl.aws("ec2", "authorize-security-group-ingress", "--group-id", ec2_sg["GroupId"],
                       "--protocol", "tcp", "--port", "80", "--source-group", alb_sg["GroupId"], timeout=30)
    return "已重新放行 ALB→EC2 的 80" if code == 0 else f"放行失败：{out[:140]}"


# ---------------- 故障 7：目标组健康检查路径错了（配置类） ----------------
def _tg():
    return cl.by_name(cl.all_tgs(), "contest-tg", key="TargetGroupName")


def _inj_tg(st):
    tg = _tg()
    if not tg:
        return None, "没有 contest-tg"
    code, out = cl.aws("elbv2", "modify-target-group", "--target-group-arn", tg["TargetGroupArn"],
                       "--health-check-path", "/wrong", timeout=30)
    if code != 0:
        return None, f"修改失败：{out[:140]}"
    return {"arn": tg["TargetGroupArn"]}, "已把 contest-tg 的健康检查路径改成 /wrong"


def _chk_tg(meta):
    tg = _tg() or {}
    path = tg.get("HealthCheckPath")
    return path == "/health", f"目标组健康检查路径={path}"


def _fix_tg(meta):
    tg = _tg()
    if not tg:
        return "contest-tg 不存在"
    cl.aws("elbv2", "modify-target-group", "--target-group-arn", tg["TargetGroupArn"],
           "--health-check-path", "/health", timeout=30)
    return "已把健康检查路径改回 /health"


FAULTS = {
    "server-down": {
        "title": "Web 服务被停掉", "kind": "real", "points": 10,
        "symptom": "有一台 Web 服务器健康检查不通，ALB 的健康后端少一台；面板「ALB 接入两个健康后端」不过。",
        "where": "赛题服务器终端（用 @contest-web-1 可指定某一台）",
        "diagnose": ["systemctl status gameday --no-pager", "journalctl -u gameday -n 30 --no-pager", "curl -s -o /dev/null -w '%{http_code}\\n' http://127.0.0.1/health"],
        "answer": "服务被停了 → systemctl start gameday",
        "inject": _inj_server_down, "check": _chk_server_down, "fix": _fix_server_down,
    },
    "efs-unmounted": {
        "title": "EFS 共享日志没挂载", "kind": "real", "points": 10,
        "symptom": "/var/log/efs 不再是共享目录，日志没集中；真实检查提示「只有 N 台挂载」。",
        "where": "赛题服务器终端",
        "diagnose": ["df -h | grep efs", "mount | grep /var/log/efs", "systemctl status var-log-efs.mount --no-pager"],
        "answer": "挂载单元被停 → systemctl start var-log-efs.mount",
        "inject": _inj_efs, "check": _chk_efs, "fix": _fix_efs,
    },
    "rds-table": {
        "title": "数据库表被删", "kind": "real", "points": 10,
        "symptom": "Server 命中数据库的加分没了；真实检查提示没有 test.RdsKillsTest。",
        "where": "赛题 SQL 终端",
        "diagnose": ["show databases;", "use test; show tables;"],
        "answer": "表被删了 → 重新建表。注意：test 库已存在时，官方 SQL 第一句会报 Can't create database 并中断，后面的建表不会执行；这时直接 use test; create table RdsKillsTest(id varchar(255), value varchar(255));",
        "inject": _inj_rds, "check": _chk_rds, "fix": _fix_rds,
    },
    "asg-capacity": {
        "title": "自动伸缩期望容量被改小", "kind": "real", "points": 10,
        "symptom": "真实服务器只剩 1 台，ALB 健康后端不足 2 个。",
        "where": "AWS CLI 终端",
        "diagnose": ["aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names contest-asg",
                     "aws autoscaling describe-auto-scaling-instances"],
        "answer": "aws autoscaling update-auto-scaling-group --auto-scaling-group-name contest-asg --min-size 2 --desired-capacity 2",
        "inject": _inj_asg, "check": _chk_asg, "fix": _fix_asg,
    },
    "server-port": {
        "title": "服务监听端口被改错", "kind": "real", "points": 10,
        "symptom": "服务器能连上，但健康检查连接被拒；80 端口没人监听。",
        "where": "赛题服务器终端",
        "diagnose": ["ss -lntp | grep -E ':80|:8080'", "cat /opt/gameday/server.json", "journalctl -u gameday -n 20 --no-pager"],
        "answer": "把 /opt/gameday/server.json 里的 port 改回 80，然后 systemctl restart gameday",
        "inject": _inj_port, "check": _chk_port, "fix": _fix_port,
    },
    "sg-port": {
        "title": "安全组没放行 ALB→EC2 的 80", "kind": "aws", "points": 5,
        "symptom": "架构评分点「三层安全组」不过：contest-ec2-sg 没有放行来自 contest-alb-sg 的 80。（配置类：本机真实流量不受影响，判分看 AWS 状态）",
        "where": "AWS CLI 终端",
        "diagnose": ["aws ec2 describe-security-groups --group-names contest-ec2-sg contest-alb-sg"],
        "answer": "aws ec2 authorize-security-group-ingress --group-id <EC2安全组ID> --protocol tcp --port 80 --source-group <ALB安全组ID>",
        "inject": _inj_sg, "check": _chk_sg, "fix": _fix_sg,
    },
    "tg-healthpath": {
        "title": "目标组健康检查路径错了", "kind": "aws", "points": 5,
        "symptom": "contest-tg 的健康检查路径被改成 /wrong。（配置类：本机真实负载均衡不按该路径探测，判分看 AWS 状态）",
        "where": "AWS CLI 终端",
        "diagnose": ["aws elbv2 describe-target-groups --names contest-tg"],
        "answer": "aws elbv2 modify-target-group --target-group-arn <目标组ARN> --health-check-path /health",
        "inject": _inj_tg, "check": _chk_tg, "fix": _fix_tg,
    },
}


def list_faults():
    state = _load()
    out = []
    for fid, f in FAULTS.items():
        info = state["injected"].get(fid)
        out.append({"id": fid, "title": f["title"], "kind": f["kind"], "points": f["points"], "symptom": f["symptom"],
                    "where": f["where"], "diagnose": f["diagnose"], "answer": f["answer"],
                    "injected": bool(info), "what": (info or {}).get("what", "")})
    return out


def env_ready():
    try:
        st = _status()
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "note": f"读取真实环境失败：{exc}"}
    web = _web(st)
    healthy = [c for c in web if c["healthy"]]
    problems = []
    if len(web) < 2:
        problems.append(f"赛题 Web 服务器只有 {len(web)} 台（需要 2 台）")
    if len(healthy) < len(web):
        problems.append(f"有 {len(web) - len(healthy)} 台不健康")
    if not st["alb"]["running"] or st["alb"]["code"] != 200:
        problems.append(f"真实 ALB 不可用（{st['alb']['code']}）")
    if not st["rds"]["running"]:
        problems.append("赛题 RDS 没起来")
    if st["efs"]["mounted"] < 2:
        problems.append(f"EFS 只挂载了 {st['efs']['mounted']} 台")
    return {"ok": not problems, "note": "；".join(problems) if problems else "标准架构运行正常",
            "web": len(web), "healthy": len(healthy), "alb": st["alb"]["code"],
            "rds": st["rds"]["running"], "efs_mounted": st["efs"]["mounted"]}


def inject(fault_id=None):
    if not cl.api_ready():
        return {"ok": False, "error": "本地 AWS API 未响应：先双击「启动美国区赛场.bat」"}
    env = env_ready()
    if not env["ok"]:
        return {"ok": False, "error": "先把标准架构搭好（点「一键生成标准架构」），再注入故障", "env": env}
    state = _load()
    if not fault_id or fault_id == "random":
        ids = [fid for fid in FAULTS if fid not in state["injected"]]
        if not ids:
            return {"ok": False, "error": "所有故障都已注入：先判分或一键修复"}
        fault_id = random.choice(ids)
    f = FAULTS.get(fault_id)
    if not f:
        return {"ok": False, "error": f"未知故障：{fault_id}"}
    if fault_id in state["injected"]:
        return {"ok": False, "error": "这个故障已经注入过了"}
    try:
        meta, what = f["inject"](_status())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"注入失败：{exc}"}
    if meta is None:
        return {"ok": False, "error": what}
    state["injected"][fault_id] = {"meta": meta, "what": what, "ts": int(time.time())}
    state.setdefault("history", []).append({"id": fault_id, "ts": int(time.time())})
    _save(state)
    return {"ok": True, "id": fault_id, "title": f["title"], "what": what}


def check():
    state = _load()
    results, score, maxp = [], 0, 0
    for fid, info in state["injected"].items():
        f = FAULTS.get(fid)
        if not f:
            continue
        try:
            fixed, detail = f["check"](info.get("meta") or {})
        except Exception as exc:  # noqa: BLE001
            fixed, detail = False, f"检查异常：{exc}"
        maxp += f["points"]
        if fixed:
            score += f["points"]
        results.append({"id": fid, "title": f["title"], "kind": f["kind"], "points": f["points"],
                        "fixed": fixed, "detail": detail})
    return {"score": score, "max": maxp, "results": results, "injected": len(state["injected"])}


def fix(fault_id=None):
    state = _load()
    actions = []
    targets = [fault_id] if fault_id and fault_id in state["injected"] else list(state["injected"])
    for fid in targets:
        f = FAULTS.get(fid)
        if not f:
            continue
        try:
            actions.append(f["fix"](state["injected"][fid].get("meta") or {}))
        except Exception as exc:  # noqa: BLE001
            actions.append(f"{f['title']} 修复失败：{exc}")
    return {"ok": True, "actions": actions}


def reset():
    state = _load()
    _save({"injected": {}, "history": state.get("history", [])})
    return {"ok": True}
