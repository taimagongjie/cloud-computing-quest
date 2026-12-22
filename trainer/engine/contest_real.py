from __future__ import annotations
"""把赛题任务书里用 AWS CLI 建出来的 contest-* 资源，真正开通成可用的本地基础设施。

映射关系（全部是真实运行的东西，不是页面假数据）：
- contest-* EC2 实例      → 真实 Ubuntu systemd 容器（跑比赛同款 Server：5 并发 / 排队 / 503 / MySQL 缓存）
- contest-alb             → 真实 nginx 负载均衡容器（真转发、真健康检查）
- contest-db（RDS）        → 真实 MySQL 8.0 容器（要选手自己执行官方初始化 SQL 才有表）
- contest-efs             → 真实 NFSv4 文件系统容器（EC2 里真挂载到 /var/log/efs）
- contest-asg             → 真实按期望容量扩缩容器；配了目标跟踪策略就按真实请求量自动扩缩
"""
import json
import os
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

import contest_lab as cl

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "runtime" / "data"
STATE_FILE = DATA / "contest_real.json"
DOCKER = "docker" if os.name == "nt" else "docker.exe"
NETWORK = "aws-gameday-backend"
EC2_IMAGE = "gameday-ec2:1.1"
EFS_IMAGE = "gameday-efs:1.0"
RDS_IMAGE = "mysql:8.0"
ALB_IMAGE = "nginx:alpine"
ALB_NAME = "contest-alb"
ALB_PORT = 18086
RDS_NAME = "contest-rds"
RDS_PORT = 13306
EFS_NAME = "contest-efs"
EFS_VOLUME = "contest-efs-data"
HTTP_BASE, SSH_BASE = 18201, 22301
MAX_INSTANCES = 12
RDS_ROOT_PW = "GameDayRoot@2026"
APP_USER, APP_PW = "gameday", "GameDay@2026"
ADMIN_USER = "contestadmin"
LOCK = threading.RLock()


def _docker(*args, timeout=90, stdin_text=None):
    try:
        proc = subprocess.run([DOCKER, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, input=stdin_text)
        return proc.returncode, ((proc.stdout or "") + (proc.stderr or "")).strip()
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def _container_running(name):
    code, out = _docker("inspect", "-f", "{{.State.Running}}", name, timeout=15)
    return code == 0 and "true" in out.lower()


def _container_exists(name):
    code, _ = _docker("inspect", "-f", "{{.State.Status}}", name, timeout=20)
    return code == 0


_REMOVING: dict[str, float] = {}


def _remove_container(name):
    """先 stop 再 rm，避免并发 rm 把容器卡在「removal in progress」。"""
    now = time.time()
    if now - _REMOVING.get(name, 0) < 30:
        return
    _REMOVING[name] = now
    _docker("stop", "-t", "10", name, timeout=45)
    code, out = _docker("rm", "-f", name, timeout=60)
    if code == 0 or "No such container" in out or "already in progress" in out:
        return
    _docker("kill", name, timeout=30)
    _docker("rm", "-f", name, timeout=60)


def _contest_containers():
    code, out = _docker("ps", "-a", "--filter", "label=Project=contest", "--format", "{{.Names}}", timeout=20)
    return [line.strip() for line in out.splitlines() if line.strip()] if code == 0 else []


def _http_json(url, timeout=3):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace") or "{}")
    except Exception:  # noqa: BLE001
        return 0, {}


def _http_code(url, timeout=4):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:  # noqa: PERF203
        return exc.code
    except Exception:  # noqa: BLE001
        return 0


def _load_state():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"ports": {}, "cfg": {}, "alb_conf": "", "asg": {}}


def _save_state(state):
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def _allocate_ports(state, instance_id):
    entry = state["ports"].get(instance_id)
    if entry:
        return entry["http"], entry["ssh"]
    used_http = {v["http"] for v in state["ports"].values()}
    used_ssh = {v["ssh"] for v in state["ports"].values()}
    http = next((p for p in range(HTTP_BASE, HTTP_BASE + MAX_INSTANCES) if p not in used_http), None)
    ssh = next((p for p in range(SSH_BASE, SSH_BASE + MAX_INSTANCES) if p not in used_ssh), None)
    if http is None or ssh is None:
        return None, None
    state["ports"][instance_id] = {"http": http, "ssh": ssh}
    return http, ssh


def _mysql_root(sql, timeout=30):
    return _docker("exec", "-e", f"MYSQL_PWD={RDS_ROOT_PW}", RDS_NAME, "mysql", "-uroot", "--default-character-set=utf8mb4", "-e", sql, timeout=timeout)


def _mysql_ready():
    code, _ = _docker("exec", RDS_NAME, "mysqladmin", "ping", "-uroot", f"-p{RDS_ROOT_PW}", "--silent", timeout=15)
    return code == 0


def rds_table_exists():
    code, out = _docker("exec", "-e", f"MYSQL_PWD={RDS_ROOT_PW}", RDS_NAME, "mysql", "-uroot", "-N", "-e",
                        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='test' AND table_name='RdsKillsTest'", timeout=20)
    return code == 0 and out.strip().startswith("1")


def _ensure_efs(needed, actions):
    if not needed:
        if _container_exists(EFS_NAME):
            _remove_container(EFS_NAME)
            actions.append("已删除 EFS 容器（AWS 里没有 contest-efs）")
        return False
    if not _container_running(EFS_NAME):
        _remove_container(EFS_NAME)
        code, out = _docker("run", "-d", "--name", EFS_NAME, "--network", NETWORK, "--network-alias", EFS_NAME,
                            "--privileged", "-v", f"{EFS_VOLUME}:/exports", "--label", "Project=contest", EFS_IMAGE, timeout=120)
        if code != 0:
            actions.append(f"EFS 容器创建失败：{out[:160]}")
            return False
        actions.append("已创建真实 EFS（NFSv4）容器 contest-efs")
        for _ in range(30):
            time.sleep(1)
            code, out = _docker("exec", EFS_NAME, "sh", "-c", "exportfs -v | grep -q /exports", timeout=15)
            if code == 0:
                break
    return _container_running(EFS_NAME)


def _ensure_rds(needed, actions):
    if not needed:
        if _container_exists(RDS_NAME):
            _remove_container(RDS_NAME)
            actions.append("已删除 RDS 容器（AWS 里没有 contest-db）")
        return False
    if not _container_running(RDS_NAME):
        _remove_container(RDS_NAME)
        code, out = _docker("run", "-d", "--name", RDS_NAME, "--network", NETWORK, "--network-alias", RDS_NAME,
                            "-e", f"MYSQL_ROOT_PASSWORD={RDS_ROOT_PW}",
                            "-p", f"127.0.0.1:{RDS_PORT}:3306", "--label", "Project=contest", RDS_IMAGE, timeout=180)
        if code != 0:
            actions.append(f"RDS 容器创建失败：{out[:160]}")
            return False
        actions.append("已创建真实 RDS（MySQL 8.0）容器 contest-rds")
        for _ in range(45):
            time.sleep(2)
            if _mysql_ready():
                break
    if not _mysql_ready():
        return False
    # 应用账号最小权限（不能建表），管理员账号给选手执行官方初始化 SQL 用；test 库不预建，必须由选手按官方 SQL 创建
    _mysql_root(f"CREATE USER IF NOT EXISTS '{APP_USER}'@'%' IDENTIFIED BY '{APP_PW}';"
                f"GRANT SELECT, INSERT, UPDATE ON test.* TO '{APP_USER}'@'%';"
                f"CREATE USER IF NOT EXISTS '{ADMIN_USER}'@'%' IDENTIFIED BY '{APP_PW}';"
                f"GRANT ALL PRIVILEGES ON *.* TO '{ADMIN_USER}'@'%' WITH GRANT OPTION;FLUSH PRIVILEGES;", timeout=40)
    return True


OFFICIAL_SQL = "create database test;\nuse test;\ncreate table RdsKillsTest(id varchar(255), value varchar(255));"


def run_official_sql(sql: str = OFFICIAL_SQL):
    """用管理员账号在赛题 RDS 上执行 SQL（标准答案用；选手请在「赛题 SQL」终端自己敲）。"""
    if not _container_running(RDS_NAME):
        return {"ok": False, "error": "赛题 RDS 容器还没起来"}
    code, out = _docker("exec", "-i", "-e", f"MYSQL_PWD={APP_PW}", RDS_NAME, "mysql", f"-u{ADMIN_USER}",
                        "--default-character-set=utf8mb4", timeout=40, stdin_text=sql)
    return {"ok": code == 0, "output": out}


def _server_config(instance_id, az, db_host):
    dsn = f"{APP_USER}:{APP_PW}@tcp({db_host}:3306)/test?timeout=3s&readTimeout=5s&writeTimeout=5s" if db_host else \
        f"{APP_USER}:{APP_PW}@tcp(127.0.0.1:1)/test?timeout=1s"
    return {"port": 80, "maxConcurrency": 5, "queueSize": 3, "workDelayMs": 1500, "cacheDelayMs": 40,
            "mysqlDsn": dsn, "logPath": "/var/log/efs/access.jsonl", "instanceId": instance_id, "availabilityZone": az}


MOUNT_UNIT = """[Unit]
Description=Contest EFS NFSv4.1 shared log mount
After=network-online.target
Wants=network-online.target

[Mount]
What={target}:/
Where=/var/log/efs
Type=nfs
Options=vers=4.1,hard,timeo=600,retrans=2,rsize=1048576,wsize=1048576
TimeoutSec=30

[Install]
WantedBy=multi-user.target
"""


def _configure_instance(name, instance_id, az, db_host, efs_up):
    cfg = json.dumps(_server_config(instance_id, az, db_host), ensure_ascii=False, indent=2)
    _docker("exec", "-i", name, "tee", "/opt/gameday/server.json", timeout=30, stdin_text=cfg)
    if efs_up:
        _docker("exec", "-i", name, "tee", "/etc/systemd/system/var-log-efs.mount", timeout=30,
                stdin_text=MOUNT_UNIT.format(target=EFS_NAME))
    _docker("exec", name, "systemctl", "daemon-reload", timeout=30)
    if efs_up:
        _docker("exec", name, "systemctl", "restart", "var-log-efs.mount", timeout=60)
    else:
        _docker("exec", name, "systemctl", "disable", "--now", "var-log-efs.mount", timeout=30)
    _docker("exec", name, "systemctl", "restart", "gameday", timeout=45)


def _ensure_instance(inst, state, db_host, efs_up, actions):
    instance_id = inst["InstanceId"]
    tag = cl.tag_value(inst) or "contest-ec2"
    az = (inst.get("Placement") or {}).get("AvailabilityZone") or "us-east-1a"
    name = "contest-ec2-" + instance_id[-8:]
    http, ssh = _allocate_ports(state, instance_id)
    if http is None:
        actions.append(f"端口池已满，跳过实例 {tag}")
        return None
    created = False
    if not _container_running(name):
        _remove_container(name)
        code, out = _docker("run", "-d", "--name", name, "--hostname", instance_id, "--network", NETWORK,
                            "--network-alias", name, "--label", f"Name={tag}", "--label", "Project=contest",
                            "--label", f"AZ={az}", "--label", f"InstanceId={instance_id}", "--privileged",
                            "--cgroupns=host", "-v", "/sys/fs/cgroup:/sys/fs/cgroup:rw",
                            "-p", f"127.0.0.1:{http}:80", "-p", f"127.0.0.1:{ssh}:22",
                            "-e", f"INSTANCE_ID={instance_id}", "-e", f"AZ={az}", EC2_IMAGE, timeout=120)
        if code != 0:
            actions.append(f"实例 {tag} 容器创建失败：{out[:160]}")
            return None
        actions.append(f"已开通真实服务器 {name}（{tag} / {az} / 127.0.0.1:{http}）")
        created = True
        time.sleep(4)
    cfg_key = {"db": db_host or "", "efs": bool(efs_up), "az": az}
    if created or state["cfg"].get(instance_id) != cfg_key:
        _configure_instance(name, instance_id, az, db_host, efs_up)
        state["cfg"][instance_id] = cfg_key
    healthy = False
    for _ in range(30 if created else 6):
        code, data = _http_json(f"http://127.0.0.1:{http}/health", timeout=3)
        if code == 200 and data.get("status") == "ok":
            healthy = True
            break
        time.sleep(2)
    code, metrics = _http_json(f"http://127.0.0.1:{http}/metrics", timeout=3)
    return {"id": instance_id, "name": name, "tag": tag, "az": az, "http": http, "ssh": ssh,
            "healthy": healthy, "metrics": metrics if code == 200 else {}}


def _alb_conf(live):
    targets = [x for x in live if x and x.get("healthy")]
    lines = ["upstream contest_backend {"]
    if targets:
        lines += [f"    server {x['name']}:80 max_fails=1 fail_timeout=3s;" for x in targets]
    else:
        lines.append("    server 127.0.0.1:65535;")
    lines += ["}", "", "server {", "    listen 80;", "    server_name _;",
              "    location = /alb-health { access_log off; return 200 \"contest-alb-ok\\n\"; }",
              "    location / {", "        proxy_pass http://contest_backend;", "        proxy_http_version 1.1;",
              "        proxy_set_header Connection \"\";", "        proxy_set_header Host $host;",
              "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;",
              "        proxy_connect_timeout 2s;", "        proxy_send_timeout 20s;", "        proxy_read_timeout 20s;",
              "        proxy_next_upstream error timeout http_502 http_504;", "        proxy_next_upstream_tries 2;",
              "    }", "}", ""]
    return "\n".join(lines)


def _ensure_alb(needed, live, state, actions):
    if not needed:
        if _container_exists(ALB_NAME):
            _remove_container(ALB_NAME)
            actions.append("已删除 ALB 容器（AWS 里没有 contest-alb）")
        state["alb_conf"] = ""
        return False
    conf = _alb_conf(live)
    if not _container_running(ALB_NAME):
        _remove_container(ALB_NAME)
        code, out = _docker("run", "-d", "--name", ALB_NAME, "--network", NETWORK, "-p", f"127.0.0.1:{ALB_PORT}:80",
                            "--label", "Project=contest", ALB_IMAGE, timeout=90)
        if code != 0:
            actions.append(f"ALB 容器创建失败：{out[:160]}")
            return False
        actions.append(f"已开通真实负载均衡 contest-alb（http://127.0.0.1:{ALB_PORT}/）")
        time.sleep(2)
    if conf != state.get("alb_conf"):
        _docker("exec", "-i", ALB_NAME, "tee", "/etc/nginx/conf.d/default.conf", timeout=30, stdin_text=conf)
        _docker("exec", ALB_NAME, "nginx", "-t", timeout=20)
        _docker("exec", ALB_NAME, "nginx", "-s", "reload", timeout=20)
        state["alb_conf"] = conf
    return True


def _autoscale(asg, live, state, actions):
    """配了目标跟踪策略就按真实请求量扩缩（改的是 AWS 里的期望容量，实例与容器随之变化）。"""
    target = None
    for policy in cl.all_policies():
        if policy.get("AutoScalingGroupName") != "contest-asg":
            continue
        spec = (policy.get("TargetTrackingConfiguration") or {}).get("PredefinedMetricSpecification", {}) or {}
        if spec.get("PredefinedMetricType") == "ALBRequestCountPerTarget":
            target = float((policy.get("TargetTrackingConfiguration") or {}).get("TargetValue") or 0)
    if not target:
        return
    running = [x for x in live if x]
    total = sum(int((x.get("metrics") or {}).get("total", 0) or 0) for x in running)
    s503 = sum(int((x.get("metrics") or {}).get("status_503", 0) or 0) for x in running)
    queued = sum(int((x.get("metrics") or {}).get("queued", 0) or 0) for x in running)
    active = sum(int((x.get("metrics") or {}).get("active", 0) or 0) for x in running)
    now = time.time()
    prev = state.get("asg") or {}
    if prev.get("ts") and now - prev["ts"] > 0.5:
        rpm = max(0.0, (total - prev.get("total", 0)) / (now - prev["ts"]) * 60 / max(1, len(running)))
    else:
        rpm = 0.0
    d503 = max(0, s503 - prev.get("s503", 0))
    overloaded = rpm > target or queued > 0 or active >= max(4, len(running) * 4) or d503 > 0
    calm = rpm < target * 0.4 and queued == 0 and active <= 1 and d503 == 0
    state["asg"] = {"ts": now, "total": total, "s503": s503, "rpm": round(rpm, 2),
                    "last_scale": prev.get("last_scale", 0)}
    desired = int(asg.get("DesiredCapacity", 2))
    mn, mx = int(asg.get("MinSize", 1)), int(asg.get("MaxSize", 4))
    last = prev.get("last_scale", 0)
    new_desired = desired
    if overloaded and desired < mx and now - last > 30:
        new_desired = desired + 1
    elif calm and desired > mn and now - last > 60:
        new_desired = desired - 1
    if new_desired != desired:
        code, out = cl.aws("autoscaling", "update-auto-scaling-group", "--auto-scaling-group-name", "contest-asg",
                           "--desired-capacity", str(new_desired), timeout=30)
        if code == 0:
            state["asg"]["last_scale"] = now
            why = "排队/503" if (queued or d503) else f"请求量 {rpm:.0f} RPM/实例（目标 {target:.0f}）"
            actions.append(f"自动扩缩：{why}，期望容量 {desired} → {new_desired}")


def sync():
    """把 AWS API 里的 contest-* 资源同步成真实可用的基础设施（幂等）。"""
    with LOCK:
        actions: list[str] = []
        if not cl.api_ready():
            return {"ok": False, "error": "本地 AWS API 未响应", "actions": actions}
        state = _load_state()
        instances = [i for i in cl.all_instances() if (cl.tag_value(i) or "").startswith("contest-")]
        rds = cl.by_name(cl.all_rds(), "contest-db", key="DBInstanceIdentifier")
        efs = next((f for f in cl.all_efs() if cl.tag_value(f) == "contest-efs"), None)
        alb = cl.by_name(cl.all_albs(), "contest-alb", key="LoadBalancerName")
        asg = cl.by_name(cl.all_asgs(), "contest-asg", key="AutoScalingGroupName")
        efs_up = _ensure_efs(efs is not None, actions)
        rds_up = _ensure_rds(rds is not None, actions)
        db_host = RDS_NAME if rds_up else None
        live = []
        for inst in instances:
            info = _ensure_instance(inst, state, db_host, efs_up, actions)
            if info:
                live.append(info)
        wanted = {x["name"] for x in live} | ({ALB_NAME} if alb else set()) | ({RDS_NAME} if rds else set()) | ({EFS_NAME} if efs else set())
        for name in _contest_containers():
            if name not in wanted:
                _remove_container(name)
                actions.append(f"已回收容器 {name}（对应 AWS 资源已删除）")
        live_ids = {x["id"] for x in live}
        for gone in [k for k in state["ports"] if k not in live_ids]:
            state["ports"].pop(gone, None)
            state["cfg"].pop(gone, None)
        _ensure_alb(alb is not None, live, state, actions)
        if asg:
            _autoscale(asg, live, state, actions)
        _save_state(state)
        return {"ok": True, "actions": actions, "status": status()}


def _mounted_count(names):
    count = 0
    for name in names:
        code, out = _docker("exec", name, "findmnt", "-no", "FSTYPE", "/var/log/efs", timeout=20)
        if code == 0 and "nfs" in out.lower():
            count += 1
    return count


def _systemd_ok(names):
    for name in names:
        code, out = _docker("exec", name, "systemctl", "is-active", "gameday", timeout=20)
        if code == 0 and "active" in out:
            return True
    return False


_STATUS_CACHE = {"ts": 0.0, "data": None}


def status(force=False):
    """真实运行状态：容器、负载均衡、数据库、文件系统、扩缩组（2 秒缓存，避免重复重活）。"""
    if not force and _STATUS_CACHE["data"] is not None and time.time() - _STATUS_CACHE["ts"] < 2:
        return _STATUS_CACHE["data"]
    data = _status_now()
    _STATUS_CACHE["ts"] = time.time()
    _STATUS_CACHE["data"] = data
    return data


def _status_now():
    state = _load_state()
    instances = [i for i in cl.all_instances() if (cl.tag_value(i) or "").startswith("contest-")] if cl.api_ready() else []
    containers = []
    for inst in instances:
        instance_id = inst["InstanceId"]
        name = "contest-ec2-" + instance_id[-8:]
        ports = state["ports"].get(instance_id, {})
        http = ports.get("http")
        code, health = _http_json(f"http://127.0.0.1:{http}/health", timeout=3) if http else (0, {})
        mcode, metrics = _http_json(f"http://127.0.0.1:{http}/metrics", timeout=3) if http else (0, {})
        containers.append({"id": instance_id, "name": name, "tag": cl.tag_value(inst) or "",
                           "az": (inst.get("Placement") or {}).get("AvailabilityZone") or "",
                           "http": http, "ssh": ports.get("ssh"), "running": _container_running(name),
                           "healthy": code == 200 and health.get("status") == "ok",
                           "db": health.get("db", ""), "metrics": metrics if mcode == 200 else {}})
    names = [c["name"] for c in containers if c["running"]]
    alb_running = _container_running(ALB_NAME)
    alb_code = _http_code(f"http://127.0.0.1:{ALB_PORT}/", timeout=5) if alb_running else 0
    healthy_upstreams = len([c for c in containers if c["healthy"]])
    rds_running = _container_running(RDS_NAME)
    efs_running = _container_running(EFS_NAME)
    mounted = _mounted_count(names) if (efs_running and names) else 0
    asg = cl.by_name(cl.all_asgs(), "contest-asg", key="AutoScalingGroupName") if cl.api_ready() else None
    azs = {c["az"] for c in containers if c["az"]}
    totals = {"total": 0, "cache_hit": 0, "cache_miss": 0, "status_503": 0, "queued": 0, "active": 0}
    for c in containers:
        for key in totals:
            totals[key] += int((c.get("metrics") or {}).get(key, 0) or 0)
    return {
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "containers": containers,
        "alb": {"name": ALB_NAME, "running": alb_running, "url": f"http://127.0.0.1:{ALB_PORT}/", "code": alb_code,
                "healthy_upstreams": healthy_upstreams},
        "rds": {"name": RDS_NAME, "running": rds_running, "table": rds_table_exists() if rds_running else False,
                "endpoint": f"{RDS_NAME}:3306", "host_port": RDS_PORT},
        "efs": {"name": EFS_NAME, "running": efs_running, "mounted": mounted},
        "asg": {"exists": bool(asg), "min": int(asg.get("MinSize", 0)) if asg else 0,
                "desired": int(asg.get("DesiredCapacity", 0)) if asg else 0,
                "max": int(asg.get("MaxSize", 0)) if asg else 0, "running": len(names)},
        "azs": sorted(azs),
        "metrics": totals,
        "systemd": _systemd_ok(names) if names else False,
    }


def panel():
    """按官方面板分 8 项给分（满分 60），完全基于真实运行状态。"""
    st = status()
    items = []

    def add(name, pts, ok, evidence):
        items.append({"name": name, "points": pts, "ok": bool(ok), "evidence": evidence})

    add("VPC／EC2 跨两个可用区", 10, len(st["azs"]) >= 2, f"真实服务器所在可用区：{st['azs'] or '无'}")
    healthy = [c for c in st["containers"] if c["healthy"]]
    add("Server 实例健康并可访问", 5, len(healthy) >= 1, f"healthy={len(healthy)} / {len(st['containers'])}")
    add("ALB 实际接入至少两个健康后端", 10, st["alb"]["code"] == 200 and st["alb"]["healthy_upstreams"] >= 2,
        f"ALB={st['alb']['code']} 健康后端={st['alb']['healthy_upstreams']}")
    add("ASG 双 AZ＋伸缩策略启用", 10, st["asg"]["exists"] and st["asg"]["running"] >= max(2, st["asg"]["min"]) and len(st["azs"]) >= 2,
        f"期望 {st['asg']['desired']} / 实际运行 {st['asg']['running']}，AZ={st['azs']}")
    add("RDS 正常且 test.RdsKillsTest 存在", 10, st["rds"]["running"] and st["rds"]["table"],
        "MySQL 容器运行中，数据表已建" if st["rds"]["table"] else "数据库里还没有 RdsKillsTest 表（需执行官方初始化 SQL）")
    add("EFS 共享日志已挂载", 5, st["efs"]["running"] and st["efs"]["mounted"] >= 2, f"已挂载 {st['efs']['mounted']} 台")
    add("MySQL 缓存命中获得加分", 5, st["metrics"]["cache_hit"] > 0, f"cache_hit={st['metrics']['cache_hit']}")
    add("systemd 服务开机自启", 5, st["systemd"], "gameday.service active")
    return {"items": items, "score": sum(x["points"] for x in items if x["ok"]), "max": 60, "status": st}


if __name__ == "__main__":
    print(json.dumps(sync(), ensure_ascii=False, indent=2)[:4000])
