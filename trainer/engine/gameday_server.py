from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import docker_lab
import linux_lab
import sql_lab
import python_lab
import aws_lab
import download_lab
import term_lab
import contest_lab
import aws_boot
import contest_real
import trouble_lab
import contest_bonus

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "runtime" / "data"
STATE_FILE = DATA / "state.json"
NGINX_CONF = ROOT / "nginx" / "default.conf"
CONSOLE_HTML = ROOT.parent / "云计算_备赛资料大全" / "AWS全真考场·五站通关模拟器.html"
LEARN_HTML = ROOT.parent / "云计算比赛_零基础一日通关" / "开始学习_云计算比赛一日通关.html"
DOCKER_HTML = ROOT / "engine" / "docker.html"
START_HTML = ROOT / "engine" / "start.html"
LINUX_HTML = ROOT / "engine" / "linux.html"
AWS_CONSOLE_HTML = ROOT / "engine" / "aws_console.html"
SQL_HTML = ROOT / "engine" / "sql.html"
PYTHON_HTML = ROOT / "engine" / "python.html"
AWS_CLI_HTML = ROOT / "engine" / "aws_cli.html"
STUDY_HTML = ROOT / "engine" / "study.html"
COACH_HTML = ROOT / "engine" / "coach.html"
DOWNLOAD_HTML = ROOT / "engine" / "download.html"
PORTAL_HTML = ROOT / "portal" / "index.html"
TERMINAL_HTML = ROOT / "engine" / "terminal.html"
SUN_HTML = ROOT / "engine" / "sun.html"
CONTEST_HTML = ROOT / "engine" / "contest.html"
TROUBLE_HTML = ROOT / "engine" / "trouble.html"
EASY_HTML = ROOT / "engine" / "easy.html"
EXAM_HTML = ROOT / "engine" / "exam.html"
ACADEMY_HTML = ROOT / "engine" / "academy.html"
ASSETS_DIR = ROOT / "engine" / "assets"
PAGE_HTML = ROOT / "engine" / "gameday.html"
HOST, PORT = "127.0.0.1", 8766
DOCKER = "docker" if os.name == "nt" else "docker.exe"
AWS = "aws" if os.name == "nt" else "aws.exe"
AWS_ENDPOINT = "http://127.0.0.1:5001"
ALB_URL = "http://127.0.0.1:18085"
LOCK = threading.RLock()

INSTANCES = [
    {"name": "gameday-ec2-a1", "id": "i-gameday001", "az": "us-east-1a", "http": 18101, "ssh": 22222},
    {"name": "gameday-ec2-a2", "id": "i-gameday002", "az": "us-east-1b", "http": 18102, "ssh": 22223},
    {"name": "gameday-ec2-b1", "id": "i-gameday003", "az": "us-east-1a", "http": 18103, "ssh": 22224},
    {"name": "gameday-ec2-b2", "id": "i-gameday004", "az": "us-east-1b", "http": 18104, "ssh": 22225},
]
DEFAULT = {
    "desired": 2, "auto_scaling": True, "exam_start": None, "manual": {},
    "faults": {"health_path": False, "rds": False, "efs": False, "az_a": False, "stop_a1": False},
    "pressure": {"running": False}, "last_scale": 0,
    "timing": {"health_interval": 2, "warmup_sec": 10, "scaleout_cooldown": 8, "scalein_cooldown": 60},
    "blind": False,
}


def run(args, timeout=30):
    try:
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except FileNotFoundError as exc:
        return 127, str(exc)


def docker(*args, timeout=30):
    return run([DOCKER, *args], timeout=timeout)


def aws(*args, timeout=15):
    env = os.environ.copy()
    env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1", "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
    for attempt in (0, 1):
        try:
            p = subprocess.run([AWS, "--endpoint-url", AWS_ENDPOINT, "--region", "us-east-1", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
            code, output = p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
        except Exception as exc:
            code, output = 1, str(exc)
        if attempt == 0 and code and ("Could not connect to the endpoint" in output or "ConnectionRefused" in output or "endpoint URL" in output):
            if aws_boot.ensure_moto():
                continue
        return code, output
    return code, output


def default_state():
    return json.loads(json.dumps(DEFAULT))


def load_state():
    DATA.mkdir(parents=True, exist_ok=True)
    if not STATE_FILE.exists():
        return default_state()
    try:
        saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        state = default_state()
        state.update(saved)
        state["faults"] = {**DEFAULT["faults"], **saved.get("faults", {})}
        state["timing"] = {**DEFAULT["timing"], **saved.get("timing", {})}
        state["manual"] = saved.get("manual", {})
        return state
    except Exception:
        return default_state()


def save_state(state):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = STATE_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(STATE_FILE)


STATE = load_state()
if STATE.get("pressure", {}).get("running"):
    STATE["pressure"] = {"running": False, "interrupted": True}
TARGET_HEALTH = {spec["name"]: {"state": "initial", "success": 0, "failure": 0} for spec in INSTANCES}
INSTANCE_READY_AT = {}
ASG_RUNTIME = {"last_total": None, "last_time": None, "rpm": 0.0}


def http_json(url, timeout=2):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return response.status, json.load(response)
    except Exception:
        return 0, {}


def http_status(url, timeout=8):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, str(exc)
    except Exception as exc:
        return 0, str(exc)


def container_running(name):
    code, output = docker("inspect", "-f", "{{.State.Running}}", name, timeout=6)
    return code == 0 and "true" in output.lower()


def wait_health(spec, seconds=75):
    until = time.time() + seconds
    while time.time() < until:
        code, data = http_json(f"http://127.0.0.1:{spec['http']}/health", timeout=2)
        if code == 200 and data.get("status") == "ok":
            return True
        time.sleep(2)
    return False


def start_instance(spec):
    name = spec["name"]
    if container_running(name):
        INSTANCE_READY_AT.setdefault(name, time.time())
        return True
    code, exists = docker("ps", "-a", "--filter", f"name=^/{name}$", "--format", "{{.Names}}", timeout=8)
    if code == 0 and name in exists:
        docker("start", name, timeout=45)
    else:
        args = [
            "run", "-d", "--name", name, "--hostname", spec["id"],
            "--network", "aws-gameday-backend", "--network-alias", name,
            "--label", f"Name={name}", "--label", "Project=aws-gameday",
            "--label", f"AZ={spec['az']}", "--privileged", "--cgroupns=host",
            "-v", "/sys/fs/cgroup:/sys/fs/cgroup:rw",
            "-p", f"127.0.0.1:{spec['http']}:80", "-p", f"127.0.0.1:{spec['ssh']}:22",
            "-e", f"INSTANCE_ID={spec['id']}", "-e", f"AZ={spec['az']}",
            "gameday-ec2:1.1",
        ]
        code, output = docker(*args, timeout=60)
        if code != 0:
            print(output, flush=True)
            return False
    ready = wait_health(spec)
    if ready:
        INSTANCE_READY_AT[name] = time.time() + STATE["timing"]["warmup_sec"]
    return ready


def stop_instance(spec, remove=False):
    if remove:
        docker("rm", "-f", spec["name"], timeout=20)
    else:
        docker("stop", spec["name"], timeout=25)


def running_specs():
    code, output = docker("ps", "--filter", "name=gameday-ec2-", "--format", "{{.Names}}", timeout=8)
    names = set(output.splitlines()) if code == 0 else set()
    return [spec for spec in INSTANCES if spec["name"] in names]


def instance_details():
    running_names = {spec["name"] for spec in running_specs()}
    details = []
    for spec in INSTANCES:
        code, data = http_json(f"http://127.0.0.1:{spec['http']}/health", timeout=2)
        running = spec["name"] in running_names or code == 200
        health = TARGET_HEALTH[spec["name"]]
        target_state = health["state"] if running else "unused"
        healthy = running and target_state == "healthy"
        details.append({**spec, "running": running, "healthy": healthy, "target_state": target_state, "health_success": health["success"], "health_failure": health["failure"], "metrics": data})
    return details


def update_alb():
    details = instance_details()
    healthy = [x for x in details if x["healthy"]]
    running = [x for x in details if x["running"]]
    fail_open = bool(running) and not healthy and all(x["target_state"] == "unhealthy" for x in running)
    targets = healthy if healthy else (running if fail_open else [])
    lines = ["upstream gameday_backend {"]
    if targets:
        lines += [f"    server {x['name']}:80 max_fails=1 fail_timeout=3s;" for x in targets]
    else:
        lines.append("    server 127.0.0.1:65535;")
    lines += ["}", "", "server {", "    listen 80;", "    server_name _;", "    location = /alb-health { access_log off; return 200 \"gameday-alb-ok\\n\"; }", "    location / {", "        proxy_pass http://gameday_backend;", "        proxy_http_version 1.1;", "        proxy_set_header Connection \"\";", "        proxy_set_header Host $host;", "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;", "        proxy_connect_timeout 2s;", "        proxy_send_timeout 20s;", "        proxy_read_timeout 20s;", "        proxy_next_upstream error timeout http_502 http_504;", "        proxy_next_upstream_tries 2;", "    }", "}", ""]
    temp_conf = NGINX_CONF.with_suffix(".tmp")
    temp_conf.write_text("\n".join(lines), encoding="utf-8")
    temp_conf.replace(NGINX_CONF)
    docker("exec", "gameday-alb", "nginx", "-t", timeout=10)
    docker("exec", "gameday-alb", "nginx", "-s", "reload", timeout=10)
    time.sleep(0.5)


def health_monitor_loop():
    while True:
        time.sleep(max(1, int(STATE["timing"]["health_interval"])))
        try:
            with LOCK:
                changed = False
                for spec in INSTANCES:
                    health = TARGET_HEALTH[spec["name"]]
                    if not container_running(spec["name"]):
                        if health["state"] != "unused":
                            health.update(state="unused", success=0, failure=0)
                            changed = True
                        continue
                    code, _ = http_json(f"http://127.0.0.1:{spec['http']}/health", timeout=2)
                    ok = code == 200 and not STATE["faults"].get("health_path", False)
                    previous = health["state"]
                    if ok:
                        health["success"] += 1
                        health["failure"] = 0
                    else:
                        health["failure"] += 1
                        health["success"] = 0
                    if health["failure"] >= 2:
                        health["state"] = "unhealthy"
                    elif health["success"] >= 5:
                        health["state"] = "healthy"
                    elif previous not in ("healthy", "unhealthy"):
                        health["state"] = "initial"
                    if previous != health["state"]:
                        changed = True
                if changed:
                    update_alb()
        except Exception as exc:
            print(f"health monitor: {exc}", flush=True)


def reconcile():
    desired = max(1, min(4, int(STATE["desired"])))
    for spec in INSTANCES[:desired]:
        start_instance(spec)
    for spec in INSTANCES[desired:]:
        if container_running(spec["name"]):
            stop_instance(spec)
    update_alb()


def rds_status():
    running = container_running("gameday-rds")
    if not running:
        return {"running": False, "table": False, "detail": "RDS stopped"}
    code, output = docker("exec", "-e", "MYSQL_PWD=GameDay@2026", "gameday-rds", "mysql", "-ugameday", "test", "-N", "-e", "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='test' AND table_name='RdsKillsTest'", timeout=8)
    table = code == 0 and output.strip().startswith("1")
    return {"running": True, "table": table, "detail": output}


def efs_status(details=None):
    mounted = 0
    protocols = []
    specs = [x for x in details if x["running"]] if details is not None else running_specs()
    for spec in specs:
        code, output = docker("exec", spec["name"], "findmnt", "-no", "SOURCE,FSTYPE", "/var/log/efs", timeout=6)
        if code == 0 and "nfs" in output.lower():
            mounted += 1
            protocols.append(output.strip())
    return {"mounted": mounted, "shared": mounted > 0 and not STATE["faults"].get("efs", False), "protocols": protocols}


def systemd_status(details=None):
    specs = [x for x in details if x["running"]] if details is not None else running_specs()
    for spec in specs:
        code, output = docker("exec", spec["name"], "systemctl", "is-active", "gameday", timeout=8)
        if code == 0 and "active" in output:
            return True
    return False


def metric_totals(details=None):
    total = {"active": 0, "queued": 0, "total": 0, "cache_hit": 0, "cache_miss": 0, "status_503": 0, "log_errors": 0}
    specs = [x for x in details if x["running"]] if details is not None else running_specs()
    for spec in specs:
        code, data = http_json(f"http://127.0.0.1:{spec['http']}/metrics", timeout=2)
        for key in total:
            total[key] += int(data.get(key, 0) or 0)
    return total


def score(details, rds, efs, metrics):
    healthy = [x for x in details if x["healthy"]]
    running = [x for x in details if x["running"]]
    azs = {x["az"] for x in running}
    alb_code, _ = http_status(ALB_URL + "/", timeout=5)
    systemd_ok = systemd_status(details)
    panel = []
    def add(name, pts, ok, evidence):
        panel.append({"name": name, "points": pts, "ok": bool(ok), "evidence": evidence})
    add("VPC／EC2 跨两个可用区", 10, len(azs) >= 2, f"当前 AZ：{sorted(azs)}")
    add("Server 实例健康并可访问", 5, len(healthy) >= 1, f"healthy={len(healthy)}")
    add("ALB 实际接入至少两个健康后端", 10, len(healthy) >= 2 and alb_code == 200, f"healthy={len(healthy)} ALB={alb_code}")
    add("ASG 双 AZ＋伸缩策略启用", 10, STATE["auto_scaling"] and len(azs) >= 2 and STATE["desired"] >= 2, f"auto={STATE['auto_scaling']} desired={STATE['desired']}")
    add("RDS 正常且 test.RdsKillsTest 存在", 10, rds["running"] and rds["table"], rds["detail"])
    add("EFS 共享日志已挂载", 5, efs["shared"], f"mounted={efs['mounted']}")
    add("MySQL 缓存命中获得加分", 5, metrics["cache_hit"] > 0, f"cache_hit={metrics['cache_hit']}")
    add("systemd 服务开机自启", 5, systemd_ok, "gameday.service")
    panel_score = sum(x["points"] for x in panel if x["ok"])
    manual = STATE.get("manual", {})
    pressure_done = bool(STATE.get("pressure", {}).get("after"))
    arch_defs = [
        ("双 AZ 网络与子网规划", len(azs) >= 2), ("路由与入口已配置", len(healthy) >= 1),
        ("最小权限安全边界", rds["running"]), ("资源命名与标签", len(running) >= 1),
        ("计算跨 AZ", len(azs) >= 2), ("systemd 服务自启", systemd_ok),
        ("负载均衡健康", len(healthy) >= 2 and alb_code == 200), ("自动扩缩策略", STATE["auto_scaling"] and STATE["desired"] >= 2),
        ("RDS 私有初始化", rds["running"] and rds["table"]), ("EFS 集中日志", efs["shared"]),
        ("指标与监控可读取", metrics["total"] > 0), ("拓扑图已提交", manual.get("topology", False)),
        ("压测记录已生成", pressure_done), ("无关临时项清理，评分资源保持运行", manual.get("cleanup", False)),
        ("退出登录已确认", manual.get("logout", False)), ("全链路复验完成", manual.get("verify", False)),
    ]
    arch = [{"name": name, "points": 2.5, "ok": bool(ok)} for name, ok in arch_defs]
    return {"panel": panel, "panel_score": panel_score, "arch": arch, "arch_score": sum(x["points"] for x in arch if x["ok"]), "total": panel_score + sum(x["points"] for x in arch if x["ok"])}


AWS_INV_CACHE = {"ts": 0.0, "data": None}
AWS_INV_LOCK = threading.Lock()


def aws_inventory(fresh=False, _attempt=0):
    """读取真实 AWS API 资源（并行查询 + 短缓存），供控制台展示。"""
    now = time.time()
    with AWS_INV_LOCK:
        if not fresh and AWS_INV_CACHE["data"] is not None and now - AWS_INV_CACHE["ts"] < 20:
            return AWS_INV_CACHE["data"]

    stats = {"fail": 0}

    def call(args):
        code, output = aws(*args, timeout=25)
        if code:
            stats["fail"] += 1
            return None
        try:
            return json.loads(output)
        except Exception:
            stats["fail"] += 1
            return None

    inv = {"region": "us-east-1", "vpc": None, "subnets": [], "route_tables": [], "security_groups": [], "instances": [], "rds": [], "efs": [], "albs": [], "target_groups": [], "asgs": [], "launch_templates": [], "policies": [], "nats": []}
    jobs = {
        "vpcs": ["ec2", "describe-vpcs", "--filters", "Name=tag:Name,Values=gameday-vpc"],
        "inst": ["ec2", "describe-instances"],
        "rds": ["rds", "describe-db-instances"],
        "efs": ["efs", "describe-file-systems"],
        "alb": ["elbv2", "describe-load-balancers"],
        "tg": ["elbv2", "describe-target-groups"],
        "asg": ["autoscaling", "describe-auto-scaling-groups"],
        "lt": ["ec2", "describe-launch-templates"],
        "pol": ["autoscaling", "describe-policies"],
    }
    res = {}
    with ThreadPoolExecutor(max_workers=9) as pool:
        futs = {k: pool.submit(call, v) for k, v in jobs.items()}
        for k, fut in futs.items():
            try:
                res[k] = fut.result(timeout=30)
            except Exception:
                res[k] = None
    vpc_list = (res.get("vpcs") or {}).get("Vpcs", [])
    if vpc_list:
        vpc = vpc_list[0]
        inv["vpc"] = {"id": vpc["VpcId"], "cidr": vpc["CidrBlock"], "state": vpc.get("State", "available")}
        subjobs = {
            "subs": ["ec2", "describe-subnets", "--filters", f"Name=vpc-id,Values={vpc['VpcId']}"],
            "rts": ["ec2", "describe-route-tables", "--filters", f"Name=vpc-id,Values={vpc['VpcId']}"],
            "sgs": ["ec2", "describe-security-groups", "--filters", f"Name=vpc-id,Values={vpc['VpcId']}"],
            "nats": ["ec2", "describe-nat-gateways", "--filter", f"Name=vpc-id,Values={vpc['VpcId']}"],
        }
        sub = {}
        with ThreadPoolExecutor(max_workers=4) as pool:
            futs = {k: pool.submit(call, v) for k, v in subjobs.items()}
            for k, fut in futs.items():
                try:
                    sub[k] = fut.result(timeout=25)
                except Exception:
                    sub[k] = None
        subs = sub.get("subs") or {}
        inv["subnets"] = [{"id": s["SubnetId"], "cidr": s["CidrBlock"], "az": s["AvailabilityZone"], "name": next((t["Value"] for t in s.get("Tags", []) if t["Key"] == "Name"), "-"), "public_ip_on_launch": s.get("MapPublicIpOnLaunch", False)} for s in subs.get("Subnets", []) if s["CidrBlock"].startswith("10.10.")]
        rts = sub.get("rts") or {}
        inv["route_tables"] = [{"id": rt["RouteTableId"], "name": next((t["Value"] for t in rt.get("Tags", []) if t["Key"] == "Name"), "-"), "routes": [{"dest": r.get("DestinationCidrBlock"), "target": r.get("GatewayId") or r.get("NatGatewayId") or "local"} for r in rt.get("Routes", [])], "subnets": [a["SubnetId"] for a in rt.get("Associations", []) if a.get("SubnetId")]} for rt in rts.get("RouteTables", [])]
        sgs = sub.get("sgs") or {}
        inv["security_groups"] = [{"id": g["GroupId"], "name": g["GroupName"], "rules": [{"port": p.get("FromPort"), "protocol": p.get("IpProtocol"), "cidr": [r["CidrIp"] for r in p.get("IpRanges", [])], "source_group": [u["GroupId"] for u in p.get("UserIdGroupPairs", [])]} for p in g.get("IpPermissions", [])]} for g in sgs.get("SecurityGroups", []) if g["GroupName"].startswith("gameday")]
        nats = sub.get("nats") or {}
        inv["nats"] = [{"id": n["NatGatewayId"], "state": n["State"], "subnet": n.get("SubnetId")} for n in nats.get("NatGateways", [])]
    inst = res.get("inst") or {}
    active = [i for r in inst.get("Reservations", []) for i in r.get("Instances", []) if (i.get("State") or {}).get("Name") not in ("terminated", "shutting-down")]
    inv["instances"] = [{"id": i["InstanceId"], "type": i["InstanceType"], "az": i["Placement"]["AvailabilityZone"], "subnet": i.get("SubnetId"), "state": i["State"]["Name"], "public_ip": i.get("PublicIpAddress"), "private_ip": i.get("PrivateIpAddress"), "vpc": i.get("VpcId"), "sg": [g.get("GroupName") for g in i.get("SecurityGroups", [])], "image": i.get("ImageId"), "launch_time": i.get("LaunchTime")} for i in active]
    # 补上实例名称标签（describe-instances 已包含 Tags）
    names = []
    for r in inst.get("Reservations", []):
        for i in r.get("Instances", []):
            if (i.get("State") or {}).get("Name") in ("terminated", "shutting-down"):
                continue
            names.append(next((t["Value"] for t in i.get("Tags", []) if t["Key"] == "Name"), "-"))
    for item, nm in zip(inv["instances"], names):
        item["name"] = nm
    rds = res.get("rds") or {}
    inv["rds"] = [{"id": d["DBInstanceIdentifier"], "engine": d["Engine"], "class": d["DBInstanceClass"], "public": d["PubliclyAccessible"], "multi_az": d.get("MultiAZ"), "status": d.get("DBInstanceStatus"), "az": d.get("AvailabilityZone"), "endpoint": (d.get("Endpoint") or {}).get("Address"), "sg": [g.get("VpcSecurityGroupId") for g in d.get("VpcSecurityGroups", [])]} for d in rds.get("DBInstances", [])]
    efs = res.get("efs") or {}
    efs_items = []
    for f in efs.get("FileSystems", []):
        mounts = (call(["efs", "describe-mount-targets", "--file-system-id", f["FileSystemId"]]) or {}).get("MountTargets", [])
        efs_items.append({"id": f["FileSystemId"], "state": f.get("LifeCycleState"), "mounts": mounts, "sg": [g.get("VpcSecurityGroupId") for g in []]})
    inv["efs"] = efs_items
    alb = res.get("alb") or {}
    inv["albs"] = [{"name": a["LoadBalancerName"], "scheme": a["Scheme"], "type": a["Type"], "dns": a.get("DNSName"), "azs": [z["ZoneName"] for z in a.get("AvailabilityZones", [])], "state": (a.get("State") or {}).get("Code", "active"), "arn": a.get("LoadBalancerArn")} for a in alb.get("LoadBalancers", [])]
    tg = res.get("tg") or {}
    inv["target_groups"] = [{"name": t["TargetGroupName"], "protocol": t["Protocol"], "port": t["Port"], "health_path": t.get("HealthCheckPath"), "interval": t.get("HealthCheckIntervalSeconds"), "healthy_threshold": t.get("HealthyThresholdCount"), "unhealthy_threshold": t.get("UnhealthyThresholdCount"), "arn": t.get("TargetGroupArn")} for t in tg.get("TargetGroups", [])]
    asg = res.get("asg") or {}
    inv["asgs"] = [{"name": g["AutoScalingGroupName"], "min": g["MinSize"], "desired": g["DesiredCapacity"], "max": g["MaxSize"], "subnets": g["VPCZoneIdentifier"].split(","), "launch_template": (g.get("LaunchTemplate") or {}).get("LaunchTemplateName"), "warmup": g.get("DefaultInstanceWarmup"), "azs": g.get("AvailabilityZones", [])} for g in asg.get("AutoScalingGroups", [])]
    lt = res.get("lt") or {}
    inv["launch_templates"] = [{"id": t["LaunchTemplateId"], "name": t["LaunchTemplateName"]} for t in lt.get("LaunchTemplates", [])]
    pol = res.get("pol") or {}
    inv["policies"] = [{"name": p["PolicyName"], "type": p["PolicyType"], "metric": ((p.get("TargetTrackingConfiguration", {}).get("PredefinedMetricSpecification", {}) or {}).get("PredefinedMetricType")), "target": (p.get("TargetTrackingConfiguration", {}) or {}).get("TargetValue"), "warmup": p.get("EstimatedInstanceWarmup")} for p in pol.get("ScalingPolicies", [])]
    if stats["fail"] and _attempt < 1:
        # 并行查询期间如果刚好遇到 API 自愈（拉起 moto / 重跑种子），结果会不完整，重查一次
        time.sleep(2)
        return aws_inventory(fresh=True, _attempt=_attempt + 1)
    if inv["vpc"] is None and aws_boot.ensure_baseline():
        with AWS_INV_LOCK:
            AWS_INV_CACHE["ts"] = 0.0
            AWS_INV_CACHE["data"] = None
        return aws_inventory(fresh=True, _attempt=1)
    with AWS_INV_LOCK:
        AWS_INV_CACHE["ts"] = time.time()
        AWS_INV_CACHE["data"] = inv
    return inv


SUN_STATE_FILE = DATA / "sun_state.json"
SUN_LOCK = threading.Lock()
SUN_USERS = {"user_1": {"password": "GameDay@2026", "nickname": "user_1"}}
SUN_EVENT = "test"


def sun_load():
    try:
        state = json.loads(SUN_STATE_FILE.read_text(encoding="utf-8"))
        state.setdefault("events", [])
        state.setdefault("urls", {})
        return state
    except Exception:
        return {"events": [], "urls": {}}


def sun_save(state):
    DATA.mkdir(parents=True, exist_ok=True)
    SUN_STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def sun_auth(headers):
    auth = headers.get("Authorization", "")
    if auth.startswith("Bearer local."):
        name = auth[len("Bearer local."):]
        if name in SUN_USERS:
            return name
    return None


def sun_totals():
    state = sun_load()
    total = sum(int(e.get("score", 0)) for e in state.get("events", []))
    recent = state["events"][-1]["score"] if state.get("events") else 0
    return state, total, recent


def sun_url_reachable(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SunGameLocal/1.0"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=5) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def status():
    with LOCK:
        details = instance_details()
        rds = rds_status()
        efs = efs_status(details)
        metrics = metric_totals(details)
        scores = score(details, rds, efs, metrics)
        remaining = None
        if STATE.get("exam_start"):
            remaining = max(0, 21600 - int(time.time() - STATE["exam_start"]))
        api_code, api_output = aws("ec2", "describe-vpcs", "--query", "length(Vpcs)", "--output", "text")
        return {
            "time": datetime.now(timezone.utc).isoformat(), "region": "us-east-1", "endpoint": AWS_ENDPOINT,
            "alb": ALB_URL, "adminer": "http://127.0.0.1:18091", "instances": details,
            "rds": rds, "efs": efs, "metrics": metrics, "scores": scores,
            "desired": STATE["desired"], "auto_scaling": STATE["auto_scaling"],
            "exam_remaining": remaining, "pressure": STATE.get("pressure", {}),
            "manual": STATE.get("manual", {}), "faults": STATE.get("faults", {}),
            "blind": STATE.get("blind", False), "timing": STATE["timing"],
            "asg": {"metric": "ALBRequestCountPerTarget", "target_rpm": 300, "current_rpm": ASG_RUNTIME["rpm"], "warming": any(time.time() < INSTANCE_READY_AT.get(spec["name"], 0) for spec in running_specs())},
            "api": {"ok": api_code == 0, "detail": api_output},
        }


def pressure_worker():
    before = len(running_specs())
    started = time.time()
    run_id = int(started)
    STATE["pressure"] = {"running": True, "before": before, "started": started, "run_id": run_id}
    STATE["last_scale"] = 0
    save_state(STATE)
    statuses = {}
    deadline = started + 35
    def one(worker):
        local = []
        sequence = 0
        while time.time() < deadline:
            key = f"load-{run_id}-{worker}-{sequence}"
            code, _ = http_status(ALB_URL + f"/?key={key}&delay=1200", timeout=35)
            local.append(str(code))
            sequence += 1
            time.sleep(0.2)
        return local
    with ThreadPoolExecutor(max_workers=20) as pool:
        for codes in pool.map(one, range(20)):
            for code in codes:
                statuses[code] = statuses.get(code, 0) + 1
    # 同一个 key 连续访问两次，第二次必须验证数据库缓存命中
    http_status(ALB_URL + "/?key=cache-proof", timeout=10)
    cache_code, cache_body = http_status(ALB_URL + "/?key=cache-proof", timeout=10)
    after = len(running_specs())
    result = {"running": False, "before": before, "after": after, "duration_sec": round(time.time() - started, 2), "status": statuses, "requests": sum(statuses.values()), "cache_check": cache_code, "cache_body": cache_body[-500:], "finished": time.time()}
    STATE["pressure"] = result
    STATE["last_scale"] = time.time()
    save_state(STATE)
    (DATA / "pressure-latest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def action(name, payload):
    global STATE
    with LOCK:
        if name == "full":
            STATE["desired"] = 2
            STATE["auto_scaling"] = True
            reconcile()
        elif name == "single":
            STATE["desired"] = 1
            STATE["auto_scaling"] = False
            reconcile()
        elif name == "scale-out":
            STATE["desired"] = min(4, STATE["desired"] + 1)
            reconcile()
        elif name == "scale-in":
            STATE["desired"] = max(2, STATE["desired"] - 1)
            reconcile()
        elif name == "auto-on":
            STATE["auto_scaling"] = True
        elif name == "auto-off":
            STATE["auto_scaling"] = False
        elif name == "timing-real":
            STATE["timing"] = {"health_interval": 30, "warmup_sec": 300, "scaleout_cooldown": 300, "scalein_cooldown": 300}
        elif name == "timing-fast":
            STATE["timing"] = {"health_interval": 2, "warmup_sec": 10, "scaleout_cooldown": 8, "scalein_cooldown": 60}
        elif name == "blind-toggle":
            STATE["blind"] = not STATE.get("blind", False)
        elif name == "start-exam":
            STATE["exam_start"] = time.time()
        elif name == "stop-exam":
            STATE["exam_start"] = None
        elif name == "pressure":
            if not STATE.get("pressure", {}).get("running"):
                threading.Thread(target=pressure_worker, daemon=True).start()
        elif name == "manual":
            key = str(payload.get("key", ""))
            if key in {"topology", "cleanup", "logout", "verify"}:
                STATE["manual"][key] = bool(payload.get("done"))
        elif name == "reset":
            for spec in INSTANCES:
                stop_instance(spec, remove=True)
            STATE = default_state()
            STATE["desired"] = 1
            STATE["auto_scaling"] = False
            reconcile()
        elif name == "fault":
            fault = str(payload.get("fault", ""))
            fix = bool(payload.get("fix"))
            if fault == "stop-a1":
                STATE["faults"]["stop_a1"] = not fix
                if fix: start_instance(INSTANCES[0])
                else: stop_instance(INSTANCES[0])
            elif fault == "health-path":
                STATE["faults"]["health_path"] = not fix
            elif fault == "rds":
                STATE["faults"]["rds"] = not fix
                if fix: docker("start", "gameday-rds", timeout=30)
                else: docker("stop", "gameday-rds", timeout=20)
            elif fault == "efs":
                STATE["faults"]["efs"] = not fix
                if fix:
                    for spec in running_specs():
                        docker("restart", spec["name"], timeout=45)
                        wait_health(spec, 40)
                else:
                    for spec in running_specs():
                        docker("exec", spec["name"], "umount", "/var/log/efs", timeout=10)
            elif fault == "az-a":
                STATE["faults"]["az_a"] = not fix
                if fix:
                    start_instance(INSTANCES[0])
                    if STATE["desired"] >= 3: start_instance(INSTANCES[2])
                else:
                    stop_instance(INSTANCES[0])
                    stop_instance(INSTANCES[2])
            update_alb()
        save_state(STATE)
        return {"ok": True}


def auto_loop():
    while True:
        time.sleep(2)
        try:
            if not STATE["auto_scaling"]:
                continue
            metrics = metric_totals()
            now = time.time()
            if ASG_RUNTIME["last_total"] is None:
                ASG_RUNTIME.update(last_total=metrics["total"], last_time=now, rpm=0.0)
                continue
            elapsed = max(0.1, now - ASG_RUNTIME["last_time"])
            delta = max(0, metrics["total"] - ASG_RUNTIME["last_total"])
            count = max(1, len(running_specs()))
            ASG_RUNTIME["rpm"] = round(delta / elapsed * 60 / count, 2)
            ASG_RUNTIME["last_total"] = metrics["total"]
            ASG_RUNTIME["last_time"] = now
            desired = STATE["desired"]
            rpm = ASG_RUNTIME["rpm"]
            overloaded = metrics["queued"] > 0 or rpm > 300 or metrics["active"] >= max(4, desired * 4)
            if overloaded and desired < 4 and now - STATE.get("last_scale", 0) > STATE["timing"]["scaleout_cooldown"]:
                with LOCK:
                    STATE["desired"] = desired + 1
                    STATE["last_scale"] = now
                    reconcile()
                    save_state(STATE)
            else:
                warming = any(now < INSTANCE_READY_AT.get(spec["name"], 0) for spec in running_specs())
                calm = not overloaded and rpm < 120 and metrics["active"] <= 1 and metrics["queued"] == 0
                if calm and not warming and desired > 2 and now - STATE.get("last_scale", 0) > STATE["timing"]["scalein_cooldown"]:
                    with LOCK:
                        STATE["desired"] = desired - 1
                        STATE["last_scale"] = now
                        reconcile()
                        save_state(STATE)
        except Exception as exc:
            print(f"auto scaling: {exc}", flush=True)


def contest_sync_loop():
    last_full = 0.0
    while True:
        time.sleep(15)
        try:
            has_containers = bool(contest_real._contest_containers())
            if not has_containers and time.time() - last_full < 45:
                continue
            contest_real.sync()
            last_full = time.time()
        except Exception as exc:
            print(f"contest sync: {exc}", flush=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def send_data(self, data, content_type, code=200):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def json_response(self, data, code=200):
        self.send_data(json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", code)

    def html(self, path):
        if not path.exists():
            self.json_response({"error": "page missing"}, 404)
            return
        self.send_data(path.read_bytes(), "text/html; charset=utf-8")

    def static_asset(self):
        """只读 engine/assets 下的本地前端组件，禁止目录穿越。"""
        root = ASSETS_DIR.resolve()
        name = self.path[len("/assets/"):]
        target = (root / name).resolve()
        if root not in target.parents or not target.is_file():
            self.json_response({"error": "asset missing"}, 404)
            return
        types = {".js": "application/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
                 ".map": "application/json; charset=utf-8", ".woff2": "font/woff2", ".svg": "image/svg+xml"}
        self.send_data(target.read_bytes(), types.get(target.suffix.lower(), "application/octet-stream"))

    def body(self):
        length = min(int(self.headers.get("Content-Length", "0")), 100000)
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        self.query = self.path.partition('?')[2]
        self.path = self.path.split('?', 1)[0]   # 路由按路径匹配，查询参数保留在 self.query
        if self.path.startswith("/assets/"):
            self.static_asset()
        elif self.path == "/academy":
            self.html(ACADEMY_HTML)
        elif self.path == "/":
            self.html(PAGE_HTML)
        elif self.path == "/console":
            self.html(CONSOLE_HTML)
        elif self.path == "/learn":
            self.html(LEARN_HTML)
        elif self.path == "/docker":
            self.html(DOCKER_HTML)
        elif self.path == "/start":
            self.html(START_HTML)
        elif self.path == "/linux":
            self.html(LINUX_HTML)
        elif self.path == "/aws-console":
            self.html(AWS_CONSOLE_HTML)
        elif self.path == "/sql":
            self.html(SQL_HTML)
        elif self.path == "/python":
            self.html(PYTHON_HTML)
        elif self.path == "/aws-cli":
            self.html(AWS_CLI_HTML)
        elif self.path == "/study":
            self.html(STUDY_HTML)
        elif self.path == "/coach":
            self.html(COACH_HTML)
        elif self.path == "/download":
            self.html(DOWNLOAD_HTML)
        elif self.path == "/portal":
            self.html(PORTAL_HTML)
        elif self.path == "/terminal":
            self.html(TERMINAL_HTML)
        elif self.path == "/sun":
            self.html(SUN_HTML)
        elif self.path == "/contest":
            self.html(CONTEST_HTML)
        elif self.path == "/trouble":
            self.html(TROUBLE_HTML)
        elif self.path == "/easy":
            self.html(EASY_HTML)
        elif self.path == "/exam":
            self.html(EXAM_HTML)
        elif self.path == "/api/contest/next":
            self.json_response(contest_lab.next_step())
        elif self.path == "/api/contest/bonus":
            self.json_response({"next": contest_bonus.next_step(), "check": contest_bonus.check()})
        elif self.path == "/api/trouble/list":
            self.json_response({"faults": trouble_lab.list_faults(), "env": trouble_lab.env_ready()})
        elif self.path == "/api/status":
            self.json_response(status())
        elif self.path == "/api/logs":
            text = "暂无日志"
            for spec in running_specs():
                code, output = docker("exec", spec["name"], "sh", "-c", "tail -n 40 /var/log/efs/access.jsonl 2>/dev/null", timeout=8)
                if output:
                    text = output
                    break
            self.json_response({"logs": text})
        elif self.path == "/api/docker/tasks":
            self.json_response({"tasks": docker_lab.task_list()})
        elif self.path == "/api/linux/tasks":
            self.json_response({"tasks": linux_lab.task_list()})
        elif self.path.startswith("/api/aws/inventory"):
            fresh = "fresh=1" in self.query or "fresh=true" in self.query
            self.json_response(aws_inventory(fresh=fresh))
        elif self.path == "/api/sql/tasks":
            self.json_response({"tasks": sql_lab.task_list()})
        elif self.path == "/api/python/tasks":
            self.json_response({"tasks": python_lab.task_list()})
        elif self.path == "/api/python/file":
            from urllib.parse import parse_qs
            name = (parse_qs(self.query).get("name") or [""])[0]
            self.json_response(python_lab.read_file(name))
        elif self.path == "/api/awscli/tasks":
            self.json_response({"tasks": aws_lab.task_list()})
        elif self.path == "/api/contest/tasks":
            self.json_response({"tasks": contest_lab.task_list()})
        elif self.path == "/api/contest/real":
            self.json_response(contest_real.status())
        elif self.path == "/api/contest/panel":
            self.json_response(contest_real.panel())
        elif self.path == "/api/download/tasks":
            self.json_response({"tasks": download_lab.task_list()})
        elif self.path == "/api/sun/url":
            user = sun_auth(self.headers)
            if not user:
                self.json_response({"code": 401, "message": "未登录", "data": None}, 401)
            else:
                state = sun_load()
                item = state["urls"].get("url")
                urls = [{"id": 1, "url_type": "url", "url": item.get("url", ""), "created_at": item.get("created_at", "")}] if item else []
                self.json_response({"code": 200, "message": "success", "data": {"event_id": SUN_EVENT, "total": len(urls), "urls": urls}})
        elif self.path.startswith("/api/sun/ranking"):
            user = sun_auth(self.headers)
            if not user:
                self.json_response({"code": 401, "message": "未登录", "data": None}, 401)
            else:
                state, total, recent = sun_totals()
                self.json_response({"code": 200, "message": "success", "data": {"rankings": [{"rank": 1, "login_name": user, "nickname": SUN_USERS[user]["nickname"], "total_score": total, "recent_score": recent}], "timestamp": int(time.time())}})
        elif self.path == "/api/sun/score-events":
            user = sun_auth(self.headers)
            if not user:
                self.json_response({"code": 401, "message": "未登录", "data": None}, 401)
            else:
                state = sun_load()
                events = list(reversed(state["events"]))
                self.json_response({"code": 200, "message": "success", "data": {"events": events, "total": len(events)}})
        elif self.path.startswith("/api/sun/game-types"):
            self.json_response({"code": 200, "message": "success", "data": {"event_id": SUN_EVENT, "game_id": "show", "url_types": [{"URLType": "url", "URLDescribe": "show程序部署成功的访问网址，例如：http://127.0.0.1:18085/"}]}})
        else:
            self.json_response({"error": "Not found"}, 404)

    def do_POST(self):
        try:
            data = self.body()
            if self.path == "/api/action":
                self.json_response(action(str(data.get("action", "")), data))
            elif self.path == "/api/trouble/inject":
                self.json_response(trouble_lab.inject(str(data.get("id") or "") or None))
            elif self.path == "/api/trouble/check":
                self.json_response(trouble_lab.check())
            elif self.path == "/api/trouble/fix":
                self.json_response(trouble_lab.fix(str(data.get("id") or "") or None))
            elif self.path == "/api/trouble/reset":
                self.json_response(trouble_lab.reset())
            elif self.path == "/api/docker/check":
                self.json_response(docker_lab.check_all())
            elif self.path == "/api/docker/reset":
                self.json_response(docker_lab.reset())
            elif self.path == "/api/linux/check":
                self.json_response(linux_lab.check_all())
            elif self.path == "/api/linux/reset":
                self.json_response(linux_lab.reset())
            elif self.path == "/api/linux/solve":
                linux_lab.solve_all()
                self.json_response({"ok": True, "result": linux_lab.check_all()})
            elif self.path == "/api/linux/debug":
                task_id = str(data.get("task", ""))
                task = next((t for t in linux_lab.TASKS if t["id"] == task_id), None)
                if not task:
                    self.json_response({"error": "unknown task"}, 404)
                    return
                logs = []
                original = linux_lab.sh

                def traced(command, timeout=60):
                    code, output = original(command, timeout=timeout)
                    logs.append({"cmd": command, "code": code, "output": output[-800:]})
                    return code, output

                linux_lab.sh = traced
                try:
                    task["solve"]()
                finally:
                    linux_lab.sh = original
                self.json_response({"task": task_id, "logs": logs, "check": bool(task["check"]())})
            elif self.path == "/api/sql/check":
                self.json_response(sql_lab.check_all())
            elif self.path == "/api/sql/reset":
                self.json_response(sql_lab.reset())
            elif self.path == "/api/sql/solve":
                sql_lab.solve_all()
                self.json_response({"ok": True, "result": sql_lab.check_all()})
            elif self.path == "/api/python/save":
                self.json_response(python_lab.save_file(str(data.get("file", "")), str(data.get("content", "")), bool(data.get("run", True))))
            elif self.path == "/api/python/check":
                self.json_response(python_lab.check_all())
            elif self.path == "/api/python/reset":
                self.json_response(python_lab.reset())
            elif self.path == "/api/python/solve":
                python_lab.solve_all()
                self.json_response({"ok": True, "result": python_lab.check_all()})
            elif self.path == "/api/awscli/check":
                self.json_response(aws_lab.check_all())
            elif self.path == "/api/aws/reseed":
                ok = aws_boot.reseed()
                with AWS_INV_LOCK:
                    AWS_INV_CACHE["ts"] = 0.0
                    AWS_INV_CACHE["data"] = None
                self.json_response({"ok": bool(ok), "inventory": aws_inventory(fresh=True)})
            elif self.path == "/api/contest/sync":
                self.json_response(contest_real.sync())
            elif self.path == "/api/contest/check":
                self.json_response(contest_lab.check_all())
            elif self.path == "/api/contest/reset":
                self.json_response(contest_lab.reset())
            elif self.path == "/api/contest/solve":
                self.json_response(contest_lab.solve_all())
            elif self.path == "/api/awscli/reset":
                self.json_response(aws_lab.reset())
            elif self.path == "/api/awscli/solve":
                aws_lab.solve_all()
                self.json_response({"ok": True, "result": aws_lab.check_all()})
            elif self.path == "/api/download/check":
                self.json_response(download_lab.check_all())
            elif self.path == "/api/download/reset":
                self.json_response(download_lab.reset())
            elif self.path == "/api/download/solve":
                download_lab.solve_all()
                self.json_response({"ok": True, "result": download_lab.check_all()})
            elif self.path == "/api/term/exec":
                self.json_response(term_lab.exec_command(str(data.get("shell", "")), str(data.get("command", ""))))
            elif self.path == "/api/sun/login":
                eventid = str(data.get("eventid", "")).strip()
                username = str(data.get("username", "")).strip()
                password = str(data.get("password", ""))
                user = SUN_USERS.get(username)
                if eventid != SUN_EVENT or not user or user["password"] != password:
                    self.json_response({"code": 400, "message": "事件代码、用户名或密码错误", "data": None})
                else:
                    self.json_response({"code": 200, "message": "success", "data": {"token": f"local.{username}", "user": {"id": 1, "login_name": username, "eventid": eventid, "nickname": user["nickname"], "aws": {"aws_id": "local", "aws_key_id": "test", "aws_key": "test", "aws_token": "", "aws_web_url": "/aws-console"}}}})
            elif self.path == "/api/sun/submit-url":
                user = sun_auth(self.headers)
                if not user:
                    self.json_response({"code": 401, "message": "未登录或登录已过期", "data": None}, 401)
                    return
                url_type = str(data.get("url_type", "url"))
                url = str(data.get("url", "")).strip()
                if url_type != "url" or not (url.startswith("http://") or url.startswith("https://")):
                    self.json_response({"code": 400, "message": "请填写以 http:// 或 https:// 开头的访问网址", "data": None})
                elif not sun_url_reachable(url):
                    self.json_response({"code": 400, "message": "平台访问不了这个网址：请确认 show 程序已经部署好、地址能打开（例如 http://127.0.0.1:18085/）", "data": None})
                else:
                    note_text = "平台访问成功，按当前真实架构自动评分（满分 60）"
                    if ":18086" in url:
                        try:
                            result = contest_real.panel()
                            panel = result["items"]
                            note_text = "平台访问成功，按你搭建的赛题环境真实运行状态评分（满分 60）"
                        except Exception:
                            panel = []
                    else:
                        try:
                            live = status()
                            panel = live.get("scores", {}).get("panel", [])
                        except Exception:
                            panel = []
                    items = [{"name": x.get("name"), "points": x.get("points"), "ok": bool(x.get("ok")), "evidence": x.get("evidence")} for x in panel]
                    score_val = sum(int(x["points"]) for x in items if x["ok"])
                    with SUN_LOCK:
                        state = sun_load()
                        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        state["urls"]["url"] = {"url": url, "created_at": now}
                        state["events"] = [e for e in state["events"] if e.get("url_type") != "url"]
                        state["events"].append({"id": len(state["events"]) + 1, "url_type": "url", "url": url, "score": score_val, "created_at": now, "note": note_text, "items": items})
                        sun_save(state)
                    self.json_response({"code": 200, "message": "success", "data": {"message": f"提交成功，平台评分 {score_val} / 60 分", "score": score_val, "items": items}})
            elif self.path == "/api/sun/aws_update":
                user = sun_auth(self.headers)
                if not user:
                    self.json_response({"code": 401, "message": "未登录", "data": None}, 401)
                else:
                    self.json_response({"code": 200, "message": "success", "data": {"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_SESSION_TOKEN": "", "aws_url": "http://127.0.0.1:8766/aws-console"}})
            elif self.path == "/api/sun/reset":
                with SUN_LOCK:
                    sun_save({"events": [], "urls": {}})
                self.json_response({"code": 200, "message": "success", "data": {"message": "本地模拟平台已重置"}})
            elif self.path == "/api/coach/open":
                win = str(data.get("window", ""))
                windows = {"linux": "启动Linux命令行.bat", "docker": "启动Docker命令行.bat", "sql": "启动SQL命令行.bat", "aws": "启动AWS命令行.bat", "python": "打开Python练习目录.bat", "python_cmd": "启动Python命令行.bat"}
                rel = windows.get(win)
                if not rel:
                    self.json_response({"error": "unknown window"}, 404)
                    return
                target = aws_lab.win_path(ROOT / rel)
                cmd_exe = "/mnt/c/Windows/System32/cmd.exe"
                if not os.path.exists(cmd_exe):
                    cmd_exe = "cmd.exe"
                try:
                    subprocess.Popen([cmd_exe, "/c", "start", "", target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.json_response({"ok": True, "window": win, "file": target})
                except Exception as exc:
                    self.json_response({"ok": False, "error": str(exc)})
            elif self.path == "/api/coach/check":
                lab = str(data.get("lab", ""))
                tid = str(data.get("task", ""))
                if lab == "python":
                    task = next((t for t in python_lab.TASKS if t["id"] == tid), None)
                    if not task:
                        self.json_response({"error": "unknown task"}, 404)
                        return
                    ok, detail = python_lab.check_output(task["file"], task["expected"], task.get("args"))
                else:
                    modules = {"linux": linux_lab, "docker": docker_lab, "sql": sql_lab, "awscli": aws_lab}
                    mod = modules.get(lab)
                    task = next((t for t in mod.TASKS if t["id"] == tid), None) if mod else None
                    if not task:
                        self.json_response({"error": "unknown task"}, 404)
                        return
                    try:
                        ok = bool(task["check"]())
                        detail = "通过" if ok else "还没满足这个检查"
                    except Exception as exc:
                        ok, detail = False, str(exc)
                self.json_response({"pass": bool(ok), "points": task["points"] if ok else 0, "detail": detail})
            elif self.path == "/api/docker/solve":
                docker_lab.solve_all()
                self.json_response({"ok": True, "result": docker_lab.check_all()})
            elif self.path == "/api/docker/debug":
                task_id = str(data.get("task", ""))
                task = next((t for t in docker_lab.TASKS if t["id"] == task_id), None)
                if not task:
                    self.json_response({"error": "unknown task"}, 404)
                    return
                logs = []
                original = docker_lab.run

                def traced(args, timeout=180):
                    code, output = original(args, timeout=timeout)
                    logs.append({"args": args, "code": code, "output": output[-1500:]})
                    return code, output

                docker_lab.run = traced
                try:
                    task["solve"]()
                finally:
                    docker_lab.run = original
                self.json_response({"task": task_id, "logs": logs, "check": bool(task["check"]())})
            else:
                self.json_response({"error": "Not found"}, 404)
        except Exception as exc:
            self.json_response({"error": str(exc)}, 400)


if __name__ == "__main__":
    threading.Thread(target=health_monitor_loop, daemon=True).start()
    threading.Thread(target=auto_loop, daemon=True).start()
    threading.Thread(target=contest_sync_loop, daemon=True).start()
    if not running_specs():
        reconcile()
    else:
        update_alb()
    print(f"AWS GameDay us-east-1：http://{HOST}:{PORT}", flush=True)
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.daemon_threads = True
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
