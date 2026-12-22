from __future__ import annotations
"""官方样题任务书（架构评分点全覆盖）· 本地 us-east-1 AWS API 真实判分。

设计要点
- 判分只认名称以 ``contest-`` 开头的资源：官方架构评分点要求「资源命名与标签」，
  统一前缀既方便判分，也强制练习命名规范。
- 判分读取本地 AWS API（moto，us-east-1）里的真实资源状态，不看命令历史。
- ``solve_*`` 会用 AWS CLI 把整套架构建出来（幂等），``reset`` 只删 ``contest-`` 资源，
  不影响赛场预置的 ``gameday-*`` 架构。
"""
import json
import os
import subprocess
import time

import aws_boot

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AWS = "aws" if os.name == "nt" else "aws.exe"
DOCKER = "docker" if os.name == "nt" else "docker.exe"
ENDPOINT = "http://127.0.0.1:5001"
REGION = "us-east-1"
PREFIX = "contest-"
VPC_CIDR = "10.20.0.0/16"
AZS = ("us-east-1a", "us-east-1b")
PUBLIC = (("contest-public-1", "10.20.1.0/24", AZS[0]), ("contest-public-2", "10.20.2.0/24", AZS[1]))
PRIVATE = (("contest-private-1", "10.20.11.0/24", AZS[0]), ("contest-private-2", "10.20.12.0/24", AZS[1]))
AMI = "ami-0abcdef1234567890"


def aws(*args, timeout=40):
    env = os.environ.copy()
    env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": REGION, "AWS_PAGER": "",
                "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
    code, output = 1, ""
    for attempt in (0, 1):
        try:
            p = subprocess.run([AWS, "--endpoint-url", ENDPOINT, "--region", REGION, *args], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=timeout, env=env)
            code, output = p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
        except Exception as exc:  # noqa: BLE001
            code, output = 1, str(exc)
        if attempt == 0 and code and ("Could not connect to the endpoint" in output or "ConnectionRefused" in output or "endpoint URL" in output):
            if aws_boot.ensure_moto():
                continue
        return code, output
    return code, output


def aws_json(*args):
    code, output = aws(*args, "--output", "json")
    if code != 0:
        return None
    try:
        return json.loads(output)
    except Exception:  # noqa: BLE001
        return None


def api_ready():
    code, _ = aws("sts", "get-caller-identity", "--query", "Account", "--output", "text", timeout=15)
    return code == 0


def tag_value(resource, key="Name"):
    for tag in resource.get("Tags", []) or []:
        if tag.get("Key") == key:
            return tag.get("Value")
    return None


def name_of(resource):
    return tag_value(resource) or resource.get("Name") or resource.get("GroupName") or ""


def _items(data, key):
    return (data or {}).get(key, []) or []


def all_vpcs():
    return _items(aws_json("ec2", "describe-vpcs"), "Vpcs")


def all_subnets():
    return _items(aws_json("ec2", "describe-subnets"), "Subnets")


def all_igws():
    return _items(aws_json("ec2", "describe-internet-gateways"), "InternetGateways")


def all_rts():
    return _items(aws_json("ec2", "describe-route-tables"), "RouteTables")


def all_sgs():
    return _items(aws_json("ec2", "describe-security-groups"), "SecurityGroups")


def all_nats():
    return _items(aws_json("ec2", "describe-nat-gateways"), "NatGateways")


def all_instances():
    data = aws_json("ec2", "describe-instances") or {}
    out = []
    for reservation in data.get("Reservations", []) or []:
        for inst in reservation.get("Instances", []) or []:
            if (inst.get("State") or {}).get("Name") not in ("terminated", "shutting-down"):
                out.append(inst)
    return out


def all_lts():
    return _items(aws_json("ec2", "describe-launch-templates"), "LaunchTemplates")


def all_tgs():
    return _items(aws_json("elbv2", "describe-target-groups"), "TargetGroups")


def all_albs():
    return _items(aws_json("elbv2", "describe-load-balancers"), "LoadBalancers")


def listeners(alb_arn):
    return _items(aws_json("elbv2", "describe-listeners", "--load-balancer-arn", alb_arn), "Listeners")


def tg_targets(tg_arn):
    data = aws_json("elbv2", "describe-target-health", "--target-group-arn", tg_arn) or {}
    return data.get("TargetHealthDescriptions", []) or []


def all_asgs():
    return _items(aws_json("autoscaling", "describe-auto-scaling-groups"), "AutoScalingGroups")


def all_policies():
    return _items(aws_json("autoscaling", "describe-policies"), "ScalingPolicies")


def all_rds():
    return _items(aws_json("rds", "describe-db-instances"), "DBInstances")


def all_efs():
    return _items(aws_json("efs", "describe-file-systems"), "FileSystems")


def efs_mounts(fs_id):
    return _items(aws_json("efs", "describe-mount-targets", "--file-system-id", fs_id), "MountTargets")


def by_name(items, name, key="Name"):
    for item in items:
        if item.get(key) == name or name_of(item) == name:
            return item
    return None


def contest_vpc():
    for vpc in all_vpcs():
        if tag_value(vpc) == "contest-vpc":
            return vpc
    return None


def contest_subnet(name):
    vpc = contest_vpc()
    if not vpc:
        return None
    for subnet in all_subnets():
        if subnet.get("VpcId") == vpc["VpcId"] and tag_value(subnet) == name:
            return subnet
    return None


def contest_sg(name):
    vpc = contest_vpc()
    if not vpc:
        return None
    for sg in all_sgs():
        if sg.get("VpcId") == vpc["VpcId"] and sg.get("GroupName") == name:
            return sg
    return None


def mysql_table_ready():
    """官方附录初始化 SQL 是否已在数据库里执行（test.RdsKillsTest）。"""
    try:
        p = subprocess.run([DOCKER, "exec", "-e", "MYSQL_PWD=GameDay@2026", "gameday-rds", "mysql", "-ugameday", "test", "-N", "-e",
                            "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='test' AND table_name='RdsKillsTest'"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=12)
        return p.returncode == 0 and (p.stdout or "").strip().startswith("1")
    except Exception:  # noqa: BLE001
        return False


# ---------------------------------------------------------------- 判分
def check_vpc():
    vpc = contest_vpc()
    if not vpc:
        return False, "没有找到名称标签为 contest-vpc 的 VPC"
    if vpc.get("CidrBlock") != VPC_CIDR:
        return False, f"VPC 网段是 {vpc.get('CidrBlock')}，应为 {VPC_CIDR}"
    return True, f"VPC {vpc['VpcId']} {VPC_CIDR}"


def check_subnets():
    vpc = contest_vpc()
    if not vpc:
        return False, "先完成任务 1（contest-vpc）"
    missing = [name for name, _, _ in PUBLIC + PRIVATE if not contest_subnet(name)]
    if missing:
        return False, "缺少子网：" + "、".join(missing)
    azs = {contest_subnet(name)["AvailabilityZone"] for name, _, _ in PUBLIC + PRIVATE}
    if len(azs) < 2:
        return False, f"子网只用了 {sorted(azs)}，必须跨两个可用区"
    return True, "4 个子网已跨 " + " / ".join(sorted(azs))


def check_igw():
    vpc = contest_vpc()
    if not vpc:
        return False, "先完成任务 1（contest-vpc）"
    for igw in all_igws():
        if tag_value(igw) == "contest-igw":
            attached = any(a.get("VpcId") == vpc["VpcId"] for a in igw.get("Attachments", []) or [])
            return (True, "IGW 已挂到 contest-vpc") if attached else (False, "contest-igw 还没挂到 contest-vpc")
    return False, "没有找到名称标签为 contest-igw 的互联网网关"


def check_routes():
    vpc = contest_vpc()
    if not vpc:
        return False, "先完成任务 1（contest-vpc）"
    rt = next((x for x in all_rts() if x.get("VpcId") == vpc["VpcId"] and tag_value(x) == "contest-public-rt"), None)
    if not rt:
        return False, "没有找到路由表 contest-public-rt"
    has_igw = any(r.get("DestinationCidrBlock") == "0.0.0.0/0" and str(r.get("GatewayId", "")).startswith("igw-") for r in rt.get("Routes", []))
    if not has_igw:
        return False, "contest-public-rt 缺少 0.0.0.0/0 → 互联网网关 的路由"
    assoc = {a.get("SubnetId") for a in rt.get("Associations", []) or [] if a.get("SubnetId")}
    need = {contest_subnet(name)["SubnetId"] for name, _, _ in PUBLIC if contest_subnet(name)}
    if not need or not need.issubset(assoc):
        return False, "contest-public-rt 还没关联两个公有子网"
    return True, "公有路由 0.0.0.0/0 → IGW，且已关联两个公有子网"


def _sg_rules(sg):
    rules = []
    for perm in sg.get("IpPermissions", []) or []:
        rules.append({
            "port": perm.get("FromPort"),
            "proto": perm.get("IpProtocol"),
            "cidr": [r.get("CidrIp") for r in perm.get("IpRanges", []) or []],
            "groups": [g.get("GroupId") for g in perm.get("UserIdGroupPairs", []) or []],
        })
    return rules


def check_sg():
    alb_sg, ec2_sg, db_sg = contest_sg("contest-alb-sg"), contest_sg("contest-ec2-sg"), contest_sg("contest-db-sg")
    if not alb_sg or not ec2_sg or not db_sg:
        return False, "需要三个安全组：contest-alb-sg、contest-ec2-sg、contest-db-sg"
    if not any(str(r["port"]) == "80" and "0.0.0.0/0" in r["cidr"] for r in _sg_rules(alb_sg)):
        return False, "contest-alb-sg 没有对 0.0.0.0/0 放行 80 端口"
    if not any(str(r["port"]) == "80" and alb_sg["GroupId"] in r["groups"] for r in _sg_rules(ec2_sg)):
        return False, "contest-ec2-sg 的 80 端口来源必须是 contest-alb-sg（最小权限）"
    if not any(str(r["port"]) == "3306" and ec2_sg["GroupId"] in r["groups"] for r in _sg_rules(db_sg)):
        return False, "contest-db-sg 的 3306 端口来源必须是 contest-ec2-sg"
    return True, "三层安全组最小权限已到位（ALB→EC2→RDS）"


def check_ec2():
    vpc = contest_vpc()
    if not vpc:
        return False, "先完成任务 1（contest-vpc）"
    private_ids = {contest_subnet(name)["SubnetId"] for name, _, _ in PRIVATE if contest_subnet(name)}
    mine = [i for i in all_instances() if i.get("VpcId") == vpc["VpcId"] and (tag_value(i) or "").startswith("contest-web-")]
    if len(mine) < 2:
        return False, f"contest-web-* 实例只有 {len(mine)} 台，需要两台"
    if any(not tag_value(i) for i in mine):
        return False, "有实例没有打 Name 标签（架构评分点：EC2 实例全部创建标签）"
    if any(i.get("PublicIpAddress") for i in mine):
        return False, "Web 实例不应分配公网 IP（应放在私有子网，只由 ALB 访问）"
    if private_ids and not {i.get("SubnetId") for i in mine}.issubset(private_ids):
        return False, "Web 实例必须放在 contest-private-1/2 私有子网"
    azs = {(i.get("Placement") or {}).get("AvailabilityZone") for i in mine}
    if len(azs) < 2:
        return False, f"两台实例都在 {sorted(azs)}，必须分属两个可用区"
    return True, f"{len(mine)} 台实例跨 {' / '.join(sorted(azs))}，无公网 IP，已打标签"


def check_lt():
    if by_name(all_lts(), "contest-lt", key="LaunchTemplateName"):
        return True, "启动模板 contest-lt 已创建"
    return False, "没有找到启动模板 contest-lt"


def check_tg():
    tg = by_name(all_tgs(), "contest-tg", key="TargetGroupName")
    if not tg:
        return False, "没有找到目标组 contest-tg"
    if tg.get("HealthCheckPath") != "/health":
        return False, f"健康检查路径是 {tg.get('HealthCheckPath')}，应为 /health"
    registered = [t for t in tg_targets(tg["TargetGroupArn"]) if (t.get("Target") or {}).get("Id")]
    if len(registered) < 2:
        return False, f"目标组里只注册了 {len(registered)} 个目标，需要两台 Web 实例"
    return True, f"目标组 HTTP:80 健康检查 /health，已注册 {len(registered)} 个目标"


def check_alb():
    alb = by_name(all_albs(), "contest-alb", key="LoadBalancerName")
    if not alb:
        return False, "没有找到负载均衡器 contest-alb"
    azs = [z.get("ZoneName") for z in alb.get("AvailabilityZones", []) or []]
    if len(set(azs)) < 2:
        return False, f"ALB 只跨了 {sorted(set(azs))}，必须跨两个可用区"
    if alb.get("Scheme") != "internet-facing":
        return False, "ALB 方案应为 internet-facing（面向互联网）"
    tg = by_name(all_tgs(), "contest-tg", key="TargetGroupName")
    if not tg:
        return False, "先创建目标组 contest-tg"
    ok_listener = False
    for listener in listeners(alb["LoadBalancerArn"]):
        if str(listener.get("Port")) == "80":
            for action in listener.get("DefaultActions", []) or []:
                if action.get("TargetGroupArn") == tg["TargetGroupArn"]:
                    ok_listener = True
    if not ok_listener:
        return False, "ALB 缺少 80 端口监听器，或没有转发到 contest-tg"
    return True, f"ALB 跨 {' / '.join(sorted(set(azs)))}，80 端口已转发到 contest-tg"


def check_asg():
    asg = by_name(all_asgs(), "contest-asg", key="AutoScalingGroupName")
    if not asg:
        return False, "没有找到 Auto Scaling 组 contest-asg"
    if int(asg.get("MinSize", 0)) < 2 or int(asg.get("MaxSize", 0)) < 4:
        return False, f"容量是 {asg.get('MinSize')}/{asg.get('DesiredCapacity')}/{asg.get('MaxSize')}，要求最小 ≥2、最大 ≥4"
    subnets = set((asg.get("VPCZoneIdentifier") or "").split(","))
    azs = set()
    for name, _, _ in PRIVATE:
        subnet = contest_subnet(name)
        if subnet and subnet["SubnetId"] in subnets:
            azs.add(subnet.get("AvailabilityZone"))
    if len(azs) < 2:
        return False, "ASG 的子网没有跨两个可用区（架构评分点：自动扩缩组至少双可用区）"
    if not (asg.get("LaunchTemplate") or {}).get("LaunchTemplateName"):
        return False, "ASG 没有关联启动模板 contest-lt"
    policies = [p for p in all_policies() if p.get("AutoScalingGroupName") == "contest-asg"]
    if not policies:
        return False, "ASG 还没有扩展策略（目标跟踪）"
    return True, f"ASG {asg.get('MinSize')}/{asg.get('DesiredCapacity')}/{asg.get('MaxSize')} 跨 {' / '.join(sorted(azs))}，已挂启动模板与伸缩策略"


def check_rds():
    db = by_name(all_rds(), "contest-db", key="DBInstanceIdentifier")
    if not db:
        return False, "没有找到 RDS 实例 contest-db"
    if db.get("Engine") != "mysql":
        return False, f"引擎是 {db.get('Engine')}，应为 mysql"
    if db.get("PubliclyAccessible"):
        return False, "RDS 不应公开可访问（应放在私有子网）"
    return True, f"RDS MySQL {db.get('DBInstanceClass')} 私有实例已创建"


def check_efs():
    fs = next((f for f in all_efs() if tag_value(f) == "contest-efs"), None)
    if not fs:
        return False, "没有找到名称标签为 contest-efs 的 EFS 文件系统"
    mounts = efs_mounts(fs["FileSystemId"])
    if len(mounts) < 2:
        return False, f"挂载目标只有 {len(mounts)} 个，需要两个（每个可用区一个）"
    azs = {m.get("AvailabilityZoneName") for m in mounts}
    if len(azs) < 2:
        return False, f"挂载目标都在 {sorted(azs)}，必须跨两个可用区"
    return True, f"EFS {fs['FileSystemId']} 已有 {len(mounts)} 个挂载目标，跨 {' / '.join(sorted(azs))}"


# ---------------------------------------------------------------- 标准答案（幂等）
def solve_vpc():
    if contest_vpc():
        return
    aws("ec2", "create-vpc", "--cidr-block", VPC_CIDR, "--tag-specifications",
        "ResourceType=vpc,Tags=[{Key=Name,Value=contest-vpc},{Key=Project,Value=contest}]")


def solve_subnets():
    vpc = contest_vpc()
    if not vpc:
        solve_vpc()
        vpc = contest_vpc()
    for name, cidr, az in PUBLIC + PRIVATE:
        if contest_subnet(name):
            continue
        aws("ec2", "create-subnet", "--vpc-id", vpc["VpcId"], "--cidr-block", cidr, "--availability-zone", az, "--tag-specifications",
            f"ResourceType=subnet,Tags=[{{Key=Name,Value={name}}},{{Key=Project,Value=contest}}]")


def solve_igw():
    vpc = contest_vpc()
    if not vpc:
        return
    if any(tag_value(g) == "contest-igw" for g in all_igws()):
        return
    igw = aws_json("ec2", "create-internet-gateway", "--tag-specifications",
                   "ResourceType=internet-gateway,Tags=[{Key=Name,Value=contest-igw},{Key=Project,Value=contest}]") or {}
    igw_id = (igw.get("InternetGateway") or {}).get("InternetGatewayId")
    if igw_id:
        aws("ec2", "attach-internet-gateway", "--internet-gateway-id", igw_id, "--vpc-id", vpc["VpcId"])


def solve_routes():
    vpc = contest_vpc()
    if not vpc:
        return
    igw = next((g for g in all_igws() if tag_value(g) == "contest-igw"), None)
    if not igw:
        return
    rt = next((x for x in all_rts() if x.get("VpcId") == vpc["VpcId"] and tag_value(x) == "contest-public-rt"), None)
    if not rt:
        data = aws_json("ec2", "create-route-table", "--vpc-id", vpc["VpcId"], "--tag-specifications",
                        "ResourceType=route-table,Tags=[{Key=Name,Value=contest-public-rt},{Key=Project,Value=contest}]") or {}
        rt = data.get("RouteTable") or {}
    rt_id = rt.get("RouteTableId")
    if not rt_id:
        return
    aws("ec2", "create-route", "--route-table-id", rt_id, "--destination-cidr-block", "0.0.0.0/0",
        "--gateway-id", igw["InternetGatewayId"])
    for name, _, _ in PUBLIC:
        subnet = contest_subnet(name)
        if subnet:
            aws("ec2", "associate-route-table", "--route-table-id", rt_id, "--subnet-id", subnet["SubnetId"])


def solve_sg():
    vpc = contest_vpc()
    if not vpc:
        return
    ids = {}
    for name, desc in (("contest-alb-sg", "Internet to ALB"), ("contest-ec2-sg", "ALB to EC2"), ("contest-db-sg", "EC2 to RDS")):
        sg = contest_sg(name)
        if not sg:
            data = aws_json("ec2", "create-security-group", "--group-name", name, "--description", desc, "--vpc-id", vpc["VpcId"],
                            "--tag-specifications", f"ResourceType=security-group,Tags=[{{Key=Name,Value={name}}},{{Key=Project,Value=contest}}]") or {}
            sg = {"GroupId": data.get("GroupId")}
        ids[name] = (sg or {}).get("GroupId")
    if ids.get("contest-alb-sg"):
        aws("ec2", "authorize-security-group-ingress", "--group-id", ids["contest-alb-sg"], "--protocol", "tcp", "--port", "80", "--cidr", "0.0.0.0/0")
    if ids.get("contest-alb-sg") and ids.get("contest-ec2-sg"):
        aws("ec2", "authorize-security-group-ingress", "--group-id", ids["contest-ec2-sg"], "--protocol", "tcp", "--port", "80",
            "--source-group", ids["contest-alb-sg"])
    if ids.get("contest-ec2-sg") and ids.get("contest-db-sg"):
        aws("ec2", "authorize-security-group-ingress", "--group-id", ids["contest-db-sg"], "--protocol", "tcp", "--port", "3306",
            "--source-group", ids["contest-ec2-sg"])


def solve_ec2():
    vpc = contest_vpc()
    if not vpc:
        return
    ec2_sg = contest_sg("contest-ec2-sg")
    if not ec2_sg:
        return
    aws("ec2", "create-key-pair", "--key-name", "contest-key")
    mine = [i for i in all_instances() if (tag_value(i) or "").startswith("contest-web-")]
    if len(mine) >= 2:
        return
    for index, (name, _, _) in enumerate(PRIVATE, 1):
        subnet = contest_subnet(name)
        if not subnet:
            continue
        aws("ec2", "run-instances", "--image-id", AMI, "--instance-type", "t3.micro", "--key-name", "contest-key",
            "--security-group-ids", ec2_sg["GroupId"], "--subnet-id", subnet["SubnetId"], "--no-associate-public-ip-address",
            "--metadata-options", "HttpTokens=required,HttpEndpoint=enabled", "--tag-specifications",
            f"ResourceType=instance,Tags=[{{Key=Name,Value=contest-web-{index}}},{{Key=Project,Value=contest}}]")


def solve_lt():
    if by_name(all_lts(), "contest-lt", key="LaunchTemplateName"):
        return
    ec2_sg = contest_sg("contest-ec2-sg")
    if not ec2_sg:
        return
    lt_data = {"ImageId": AMI, "InstanceType": "t3.micro", "KeyName": "contest-key", "SecurityGroupIds": [ec2_sg["GroupId"]],
               "MetadataOptions": {"HttpTokens": "required", "HttpEndpoint": "enabled"},
               "TagSpecifications": [{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": "contest-asg-web"}, {"Key": "Project", "Value": "contest"}]}]}
    aws("ec2", "create-launch-template", "--launch-template-name", "contest-lt", "--launch-template-data", json.dumps(lt_data),
        "--tag-specifications", "ResourceType=launch-template,Tags=[{Key=Name,Value=contest-lt},{Key=Project,Value=contest}]")


def solve_tg():
    vpc = contest_vpc()
    if not vpc or by_name(all_tgs(), "contest-tg", key="TargetGroupName"):
        return
    data = aws_json("elbv2", "create-target-group", "--name", "contest-tg", "--protocol", "HTTP", "--port", "80", "--vpc-id", vpc["VpcId"],
                    "--health-check-protocol", "HTTP", "--health-check-port", "traffic-port", "--health-check-path", "/health",
                    "--health-check-interval-seconds", "30", "--health-check-timeout-seconds", "5", "--healthy-threshold-count", "5",
                    "--unhealthy-threshold-count", "2", "--matcher", "HttpCode=200") or {}
    tg_arn = (data.get("TargetGroups") or [{}])[0].get("TargetGroupArn")
    targets = [f"Id={i['InstanceId']},Port=80" for i in all_instances() if (tag_value(i) or "").startswith("contest-web-")]
    if tg_arn and targets:
        aws("elbv2", "register-targets", "--target-group-arn", tg_arn, "--targets", *targets)


def solve_alb():
    alb = by_name(all_albs(), "contest-alb", key="LoadBalancerName")
    tg = by_name(all_tgs(), "contest-tg", key="TargetGroupName")
    alb_sg = contest_sg("contest-alb-sg")
    if not tg or not alb_sg:
        return
    if not alb:
        subnets = [contest_subnet(name)["SubnetId"] for name, _, _ in PUBLIC if contest_subnet(name)]
        if len(subnets) < 2:
            return
        data = aws_json("elbv2", "create-load-balancer", "--name", "contest-alb", "--scheme", "internet-facing", "--type", "application",
                        "--subnets", *subnets, "--security-groups", alb_sg["GroupId"],
                        "--tags", '[{"Key":"Name","Value":"contest-alb"},{"Key":"Project","Value":"contest"}]') or {}
        alb = (data.get("LoadBalancers") or [{}])[0]
    alb_arn = (alb or {}).get("LoadBalancerArn")
    if alb_arn and not listeners(alb_arn):
        aws("elbv2", "create-listener", "--load-balancer-arn", alb_arn, "--protocol", "HTTP", "--port", "80",
            "--default-actions", f"Type=forward,TargetGroupArn={tg['TargetGroupArn']}")


def solve_asg():
    if by_name(all_asgs(), "contest-asg", key="AutoScalingGroupName"):
        return
    lt = by_name(all_lts(), "contest-lt", key="LaunchTemplateName")
    tg = by_name(all_tgs(), "contest-tg", key="TargetGroupName")
    subnets = [contest_subnet(name)["SubnetId"] for name, _, _ in PRIVATE if contest_subnet(name)]
    if not lt or not tg or len(subnets) < 2:
        return
    aws("autoscaling", "create-auto-scaling-group", "--auto-scaling-group-name", "contest-asg",
        "--launch-template", f"LaunchTemplateId={lt['LaunchTemplateId']},Version=$Latest", "--min-size", "2", "--max-size", "4",
        "--desired-capacity", "2", "--vpc-zone-identifier", ",".join(subnets), "--target-group-arns", tg["TargetGroupArn"],
        "--tags", "Key=Name,Value=contest-asg,PropagateAtLaunch=false", "Key=Project,Value=contest,PropagateAtLaunch=true")
    aws("autoscaling", "update-auto-scaling-group", "--auto-scaling-group-name", "contest-asg", "--default-instance-warmup", "300")
    alb = by_name(all_albs(), "contest-alb", key="LoadBalancerName")
    if alb and alb.get("LoadBalancerArn"):
        label = alb["LoadBalancerArn"].split("loadbalancer/")[-1] + "/targetgroup/" + tg["TargetGroupArn"].split("targetgroup/")[-1]
        policy = {"TargetValue": 300.0, "PredefinedMetricSpecification": {"PredefinedMetricType": "ALBRequestCountPerTarget", "ResourceLabel": label}}
        aws("autoscaling", "put-scaling-policy", "--auto-scaling-group-name", "contest-asg", "--policy-name", "contest-request-target",
            "--policy-type", "TargetTrackingScaling", "--target-tracking-configuration", json.dumps(policy), "--estimated-instance-warmup", "300")


def solve_rds():
    if by_name(all_rds(), "contest-db", key="DBInstanceIdentifier"):
        return
    db_sg = contest_sg("contest-db-sg")
    subnets = [contest_subnet(name)["SubnetId"] for name, _, _ in PRIVATE if contest_subnet(name)]
    if not db_sg or len(subnets) < 2:
        return
    aws("rds", "create-db-subnet-group", "--db-subnet-group-name", "contest-private-subnets", "--db-subnet-group-description",
        "contest private subnets", "--subnet-ids", *subnets)
    args = ["rds", "create-db-instance", "--db-instance-identifier", "contest-db", "--engine", "mysql", "--db-instance-class", "db.t3.micro",
            "--allocated-storage", "20", "--master-username", "gameday", "--master-user-password", "GameDay@2026",
            "--db-subnet-group-name", "contest-private-subnets", "--vpc-security-group-ids", db_sg["GroupId"], "--no-publicly-accessible",
            "--tags", '[{"Key":"Name","Value":"contest-db"},{"Key":"Project","Value":"contest"}]']
    code, output = aws(*args, "--multi-az")
    if code != 0:
        aws(*args)


def solve_efs():
    if next((f for f in all_efs() if tag_value(f) == "contest-efs"), None):
        return
    data = aws_json("efs", "create-file-system", "--creation-token", "contest-efs",
                    "--tags", '[{"Key":"Name","Value":"contest-efs"},{"Key":"Project","Value":"contest"}]') or {}
    fs_id = data.get("FileSystemId")
    efs_sg = contest_sg("contest-ec2-sg")
    if not fs_id:
        return
    for name, _, _ in PRIVATE:
        subnet = contest_subnet(name)
        if subnet:
            args = ["efs", "create-mount-target", "--file-system-id", fs_id, "--subnet-id", subnet["SubnetId"]]
            if efs_sg:
                args += ["--security-groups", efs_sg["GroupId"]]
            aws(*args)


# ---------------------------------------------------------------- 任务表
TASKS = [
    {"id": "vpc", "title": "创建 VPC 10.20.0.0/16（名称标签 contest-vpc）", "points": 10, "check": check_vpc, "solve": solve_vpc,
     "cmd": "aws ec2 create-vpc --cidr-block 10.20.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=contest-vpc}]'",
     "hint": "官方要求 VPC 高可用可扩展；名称统一用 contest- 前缀，这是架构评分点「资源命名与标签」。"},
    {"id": "subnets", "title": "创建 4 个子网：公有 10.20.1.0/24、10.20.2.0/24；私有 10.20.11.0/24、10.20.12.0/24（跨 us-east-1a / 1b）", "points": 10, "check": check_subnets, "solve": solve_subnets,
     "cmd": "aws ec2 create-subnet --vpc-id vpc-你的ID --cidr-block 10.20.1.0/24 --availability-zone us-east-1a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=contest-public-1}]'",
     "hint": "四个子网名字固定：contest-public-1、contest-public-2、contest-private-1、contest-private-2；可用区必须是 us-east-1a 和 us-east-1b 两个。"},
    {"id": "igw", "title": "创建互联网网关 contest-igw 并挂到 contest-vpc", "points": 6, "check": check_igw, "solve": solve_igw,
     "cmd": "aws ec2 create-internet-gateway --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=contest-igw}]'\naws ec2 attach-internet-gateway --internet-gateway-id igw-你的ID --vpc-id vpc-你的ID",
     "hint": "创建完一定要 attach，只创建不挂载等于没通外网。"},
    {"id": "routes", "title": "创建公有路由表 contest-public-rt：0.0.0.0/0 → IGW，并关联两个公有子网", "points": 10, "check": check_routes, "solve": solve_routes,
     "cmd": "aws ec2 create-route-table --vpc-id vpc-你的ID --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=contest-public-rt}]'\naws ec2 create-route --route-table-id rtb-你的ID --destination-cidr-block 0.0.0.0/0 --gateway-id igw-你的ID\naws ec2 associate-route-table --route-table-id rtb-你的ID --subnet-id subnet-你的ID",
     "hint": "三步：建路由表 → 加默认路由指向 IGW → 关联两个公有子网。私有子网如果要出网，可另建路由表指向 NAT 网关（加分项）。"},
    {"id": "sg", "title": "三层安全组：contest-alb-sg 放行 80；contest-ec2-sg 只收 ALB 的 80；contest-db-sg 只收 EC2 的 3306", "points": 8, "check": check_sg, "solve": solve_sg,
     "cmd": "aws ec2 create-security-group --group-name contest-alb-sg --description \"Internet to ALB\" --vpc-id vpc-你的ID\naws ec2 authorize-security-group-ingress --group-id sg-ALB --protocol tcp --port 80 --cidr 0.0.0.0/0\naws ec2 authorize-security-group-ingress --group-id sg-EC2 --protocol tcp --port 80 --source-group sg-ALB",
     "hint": "最小权限是架构分关键：EC2 不要对 0.0.0.0/0 开放，来源写安全组 ID（--source-group）。"},
    {"id": "ec2", "title": "在两个私有子网各启动一台 Web 实例 contest-web-1 / contest-web-2（t3.micro、无公网 IP、打标签）", "points": 8, "check": check_ec2, "solve": solve_ec2,
     "cmd": "aws ec2 run-instances --image-id ami-0abcdef1234567890 --instance-type t3.micro --key-name contest-key --security-group-ids sg-EC2 --subnet-id subnet-私有1 --no-associate-public-ip-address --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=contest-web-1}]'",
     "hint": "两台必须分属两个可用区的私有子网，且都要有 Name 标签；先建密钥对：aws ec2 create-key-pair --key-name contest-key"},
    {"id": "lt", "title": "创建启动模板 contest-lt（AMI、t3.micro、contest-ec2-sg、IMDSv2）", "points": 6, "check": check_lt, "solve": solve_lt,
     "cmd": "aws ec2 create-launch-template --launch-template-name contest-lt --launch-template-data '{\"ImageId\":\"ami-0abcdef1234567890\",\"InstanceType\":\"t3.micro\",\"KeyName\":\"contest-key\",\"SecurityGroupIds\":[\"sg-EC2\"]}'",
     "hint": "Auto Scaling 靠启动模板开新机器，模板里要写好 AMI、机型、安全组和实例标签。"},
    {"id": "tg", "title": "创建目标组 contest-tg（HTTP:80，健康检查 /health）并注册两台 Web 实例", "points": 6, "check": check_tg, "solve": solve_tg,
     "cmd": "aws elbv2 create-target-group --name contest-tg --protocol HTTP --port 80 --vpc-id vpc-你的ID --health-check-path /health --matcher HttpCode=200\naws elbv2 register-targets --target-group-arn arn-你的TG --targets Id=i-实例1,Port=80 Id=i-实例2,Port=80",
     "hint": "健康检查路径必须和 Server 实际提供的路径一致（样题里是 /health），否则目标组永远 unhealthy。"},
    {"id": "alb", "title": "创建负载均衡器 contest-alb（internet-facing，跨两个公有子网）并监听 80 转发到 contest-tg", "points": 10, "check": check_alb, "solve": solve_alb,
     "cmd": "aws elbv2 create-load-balancer --name contest-alb --scheme internet-facing --type application --subnets subnet-公有1 subnet-公有2 --security-groups sg-ALB\naws elbv2 create-listener --load-balancer-arn arn-你的ALB --protocol HTTP --port 80 --default-actions Type=forward,TargetGroupArn=arn-你的TG",
     "hint": "ALB 必须放在两个公有子网（架构评分点：创建并使用负载均衡器）。真实 nginx 负载均衡会自动开通在 http://127.0.0.1:18086/，建好后可以直接 curl 验证。"},
    {"id": "asg", "title": "创建 Auto Scaling 组 contest-asg（2/2/4，私有子网跨两个 AZ，挂 contest-tg）并配置目标跟踪策略", "points": 10, "check": check_asg, "solve": solve_asg,
     "cmd": "aws autoscaling create-auto-scaling-group --auto-scaling-group-name contest-asg --launch-template LaunchTemplateId=lt-你的ID,Version=\\$Latest --min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier subnet-私有1,subnet-私有2 --target-group-arns arn-你的TG",
     "hint": "架构评分点：自动扩缩组至少双可用区。建完再 put-scaling-policy（ALBRequestCountPerTarget 目标 300），之后压测你的 ALB 就会看到真实容器自动增加。"},
    {"id": "rds", "title": "创建 RDS MySQL contest-db（db.t3.micro、私有、Multi-AZ），并在「赛题 SQL」终端执行官方初始化 SQL", "points": 8, "check": check_rds, "solve": solve_rds,
     "cmd": "aws rds create-db-subnet-group --db-subnet-group-name contest-private-subnets --db-subnet-group-description \"contest private\" --subnet-ids subnet-私有1 subnet-私有2\naws rds create-db-instance --db-instance-identifier contest-db --engine mysql --db-instance-class db.t3.micro --allocated-storage 20 --master-username gameday --master-user-password GameDay@2026 --db-subnet-group-name contest-private-subnets --vpc-security-group-ids sg-DB --no-publicly-accessible --multi-az",
     "hint": "建完 RDS 后，真实 MySQL 容器 contest-rds 会自动开通（端口 13306）。到「网页终端 → 赛题 SQL」用管理员账号执行官方 SQL：create database test; use test; create table RdsKillsTest(id varchar(255), value varchar(255));（test 库不会预建，必须自己建）"},
    {"id": "efs", "title": "创建 EFS contest-efs，并在两个私有子网各建一个挂载目标（集中管理日志）", "points": 8, "check": check_efs, "solve": solve_efs,
     "cmd": "aws efs create-file-system --creation-token contest-efs --tags '[{\"Key\":\"Name\",\"Value\":\"contest-efs\"}]'\naws efs create-mount-target --file-system-id fs-你的ID --subnet-id subnet-私有1 --security-groups sg-EC2",
     "hint": "官方样题写明可用 EFS 集中管理 log；两个可用区都要有挂载目标。真实 NFS 容器 contest-efs 会自动开通，并真的挂进你的 EC2（/var/log/efs）。"},
]


def _real_checks(task_id, st):
    """把 AWS 资源状态和真实运行状态对上：资源建出来了，还必须真的能用。"""
    if st is None:
        return True, "真实环境未同步"
    healthy = [x for x in st["containers"] if x["healthy"]]
    web = [x for x in st["containers"] if (x.get("tag") or "").startswith("contest-web-")]
    if task_id == "lt":
        try:
            import contest_real  # 延迟导入
            code, _ = contest_real._docker("image", "inspect", contest_real.EC2_IMAGE, timeout=20)
            img_ok = code == 0
        except Exception:  # noqa: BLE001
            img_ok = True
        if not img_ok:
            return False, "本机缺少赛题服务器镜像，无法真实开通"
        if st["containers"]:
            return True, "启动模板的 AMI 已真实开通成服务器"
        return True, "AMI 对应的真实镜像已就绪（用模板启动实例后自动真实开通）"
    if task_id == "ec2":
        if not web:
            return False, "还没有真实服务器：创建 contest-web-1 / contest-web-2 后自动开通"
        bad = [x["tag"] or x["name"] for x in web if not x["healthy"]]
        if bad:
            return False, "真实服务器没起来：" + "、".join(bad)
        return True, f"真实服务器 {len(web)} 台健康（127.0.0.1:{web[0]['http']} 等）"
    if task_id == "tg":
        if len(healthy) < 2:
            return False, f"真实健康后端只有 {len(healthy)} 个"
        return True, f"真实健康后端 {len(healthy)} 个"
    if task_id == "alb":
        alb = st["alb"]
        if not alb["running"]:
            return False, "真实负载均衡容器没起来"
        if alb["code"] != 200:
            return False, f"真实负载均衡返回 {alb['code']}（后端不健康或没注册）"
        if alb["healthy_upstreams"] < 2:
            return False, f"真实负载均衡只有 {alb['healthy_upstreams']} 个健康后端"
        return True, f"真实负载均衡 {alb['url']} 返回 200，健康后端 {alb['healthy_upstreams']} 个"
    if task_id == "asg":
        asg = st["asg"]
        need = max(2, asg["min"])
        if asg["running"] < need:
            return False, f"真实运行 {asg['running']} 台，少于期望 {need} 台"
        if len(st["azs"]) < 2:
            return False, f"真实服务器只在 {st['azs']}"
        return True, f"真实运行 {asg['running']} 台，跨 {' / '.join(st['azs'])}"
    if task_id == "rds":
        rds = st["rds"]
        if not rds["running"]:
            return False, "真实 MySQL 容器没起来"
        if not rds["table"]:
            return False, "真实数据库里还没有 test.RdsKillsTest：请在「赛题 SQL」终端执行官方初始化 SQL"
        return True, "真实 MySQL 已建库建表"
    if task_id == "efs":
        efs = st["efs"]
        if not efs["running"]:
            return False, "真实 NFS 容器没起来"
        if efs["mounted"] < 2:
            return False, f"只有 {efs['mounted']} 台真实服务器挂载了 /var/log/efs"
        return True, f"真实挂载 {efs['mounted']} 台"
    return True, "真实环境已同步"


def task_list():
    return [{"id": t["id"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all(sync_real=True):
    if not api_ready():
        return {"score": 0, "max": 100, "error": "本地 AWS API（us-east-1）未响应：请双击「启动美国区赛场.bat」后再判分", "results": []}
    real = None
    if sync_real:
        try:
            import contest_real  # 延迟导入，避免模块互相引用
            contest_real.sync()
            real = contest_real.status()
        except Exception as exc:  # noqa: BLE001
            real = None
            print(f"contest real sync failed: {exc}", flush=True)
    results = []
    total = 0
    for task in TASKS:
        try:
            ok, detail = task["check"]()
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, f"检查异常：{exc}"
        if real is not None:
            try:
                rok, rdetail = _real_checks(task["id"], real)
                detail = f"{detail}；真实环境：{rdetail}"
                if ok and not rok:
                    ok = False
            except Exception as exc:  # noqa: BLE001
                detail = f"{detail}；真实环境检查异常：{exc}"
        earned = task["points"] if ok else 0
        total += earned
        results.append({"id": task["id"], "title": task["title"], "points": task["points"], "earned": earned, "pass": bool(ok), "detail": detail})
    return {"score": total, "max": sum(t["points"] for t in TASKS), "results": results}


def solve_all():
    if not api_ready():
        return {"ok": False, "error": "本地 AWS API 未响应"}
    for task in TASKS:
        try:
            task["solve"]()
        except Exception as exc:  # noqa: BLE001
            print(f"contest solve {task['id']}: {exc}", flush=True)
    time.sleep(2)
    try:
        import contest_real
        contest_real.sync()
        for attempt in range(15):   # 标准答案包含「执行官方初始化 SQL」这一步；MySQL 容器可能要几十秒才就绪
            if contest_real.rds_table_exists():
                break
            sql = contest_real.OFFICIAL_SQL if attempt < 3 else (
                "CREATE DATABASE IF NOT EXISTS test;\nUSE test;\n"
                "CREATE TABLE IF NOT EXISTS RdsKillsTest(id varchar(255), value varchar(255));")
            contest_real.run_official_sql(sql)
            time.sleep(4)
        contest_real.sync()
    except Exception as exc:  # noqa: BLE001
        print(f"contest real provision failed: {exc}", flush=True)
    return {"ok": True, "result": check_all()}


def reset():
    if not api_ready():
        return {"ok": False, "error": "本地 AWS API 未响应"}
    try:
        import contest_bonus  # 加分项资源也一起清掉，保证重练时从零开始
        contest_bonus.reset()
    except Exception as exc:  # noqa: BLE001
        print(f"contest bonus reset: {exc}", flush=True)
    for group in all_asgs():
        if group["AutoScalingGroupName"].startswith(PREFIX):
            for policy in all_policies():
                if policy.get("AutoScalingGroupName") == group["AutoScalingGroupName"]:
                    aws("autoscaling", "delete-policy", "--auto-scaling-group-name", group["AutoScalingGroupName"], "--policy-name", policy["PolicyName"])
            aws("autoscaling", "delete-auto-scaling-group", "--auto-scaling-group-name", group["AutoScalingGroupName"], "--force-delete")
    for alb in all_albs():
        if alb["LoadBalancerName"].startswith(PREFIX):
            for listener in listeners(alb["LoadBalancerArn"]):
                aws("elbv2", "delete-listener", "--listener-arn", listener["ListenerArn"])
            aws("elbv2", "delete-load-balancer", "--load-balancer-arn", alb["LoadBalancerArn"])
    for tg in all_tgs():
        if tg["TargetGroupName"].startswith(PREFIX):
            aws("elbv2", "delete-target-group", "--target-group-arn", tg["TargetGroupArn"])
    for lt in all_lts():
        if lt["LaunchTemplateName"].startswith(PREFIX):
            aws("ec2", "delete-launch-template", "--launch-template-name", lt["LaunchTemplateName"])
    ids = [i["InstanceId"] for i in all_instances() if (tag_value(i) or "").startswith(PREFIX)]
    if ids:
        aws("ec2", "terminate-instances", "--instance-ids", *ids)
        time.sleep(2)
    for db in all_rds():
        if db["DBInstanceIdentifier"].startswith(PREFIX):
            aws("rds", "delete-db-instance", "--db-instance-identifier", db["DBInstanceIdentifier"], "--skip-final-snapshot")
    for fs in all_efs():
        if (tag_value(fs) or "").startswith(PREFIX):
            for mount in efs_mounts(fs["FileSystemId"]):
                aws("efs", "delete-mount-target", "--mount-target-id", mount["MountTargetId"])
            aws("efs", "delete-file-system", "--file-system-id", fs["FileSystemId"])
    for nat in all_nats():
        if (tag_value(nat) or "").startswith(PREFIX):
            aws("ec2", "delete-nat-gateway", "--nat-gateway-id", nat["NatGatewayId"])
    def _drop_route_table(rt_id):
        for _ in range(3):
            fresh = next((x for x in all_rts() if x.get("RouteTableId") == rt_id), None)
            if not fresh:
                return
            pending = [a for a in fresh.get("Associations", []) or [] if not a.get("Main")]
            if not pending:
                break
            for assoc in pending:
                assoc_id = assoc.get("RouteTableAssociationId") or assoc.get("AssociationId")
                if assoc_id:
                    aws("ec2", "disassociate-route-table", "--association-id", assoc_id)
        aws("ec2", "delete-route-table", "--route-table-id", rt_id)

    rt_ids = [rt["RouteTableId"] for rt in all_rts() if (tag_value(rt) or "").startswith(PREFIX)]
    for rt_id in rt_ids:
        _drop_route_table(rt_id)
    for subnet in all_subnets():
        if (tag_value(subnet) or "").startswith(PREFIX):
            aws("ec2", "delete-subnet", "--subnet-id", subnet["SubnetId"])
    for rt_id in rt_ids:
        _drop_route_table(rt_id)
    for sg in all_sgs():
        if (sg.get("GroupName") or "").startswith(PREFIX):
            aws("ec2", "delete-security-group", "--group-id", sg["GroupId"])
    for igw in all_igws():
        if (tag_value(igw) or "").startswith(PREFIX):
            for attach in igw.get("Attachments", []) or []:
                aws("ec2", "detach-internet-gateway", "--internet-gateway-id", igw["InternetGatewayId"], "--vpc-id", attach.get("VpcId"))
            aws("ec2", "delete-internet-gateway", "--internet-gateway-id", igw["InternetGatewayId"])
    for vpc in all_vpcs():
        if (tag_value(vpc) or "").startswith(PREFIX):
            aws("ec2", "delete-vpc", "--vpc-id", vpc["VpcId"])
    for vpc in all_vpcs():
        if (tag_value(vpc) or "").startswith(PREFIX):
            aws("ec2", "delete-vpc", "--vpc-id", vpc["VpcId"])
    aws("ec2", "delete-key-pair", "--key-name", "contest-key")
    aws("rds", "delete-db-subnet-group", "--db-subnet-group-name", "contest-private-subnets")
    time.sleep(1)
    try:
        import contest_real
        contest_real.sync()   # AWS 资源没了，真实容器/负载均衡/数据库/文件系统一起回收
    except Exception as exc:  # noqa: BLE001
        print(f"contest real cleanup failed: {exc}", flush=True)
    return {"ok": True, "result": check_all()}


if __name__ == "__main__":
    print(json.dumps(check_all(), ensure_ascii=False, indent=2))

# ================= 极简模式：一次一条，ID 全部填好 =================
def _sg_allows(sg, port, source_sg=None, cidr=None):
    if not sg:
        return False
    for perm in sg.get("IpPermissions", []) or []:
        if perm.get("IpProtocol") != "tcp":
            continue
        low, high = int(perm.get("FromPort", 0) or 0), int(perm.get("ToPort", 65535) or 65535)
        if not (low <= port <= high):
            continue
        if source_sg:
            for pair in perm.get("UserIdGroupPairs", []) or []:
                if pair.get("GroupId") == source_sg:
                    return True
        if cidr:
            for ip in perm.get("IpRanges", []) or []:
                if ip.get("CidrIp") == cidr:
                    return True
    return False


def _ids():
    vpc = contest_vpc() or {}
    vpc_id = vpc.get("VpcId")
    subnets = {tag_value(x): x["SubnetId"] for x in all_subnets() if x.get("VpcId") == vpc_id}
    sgs = {x["GroupName"]: x for x in all_sgs() if x.get("VpcId") == vpc_id}
    igw = next((g for g in all_igws() if tag_value(g) == "contest-igw"), None)
    rt = next((r for r in all_rts() if tag_value(r) == "contest-public-rt"), None)
    tg = by_name(all_tgs(), "contest-tg", key="TargetGroupName") or {}
    alb = by_name(all_albs(), "contest-alb", key="LoadBalancerName") or {}
    lts = {t["LaunchTemplateName"]: t["LaunchTemplateId"] for t in all_lts()}
    inst = {tag_value(i): i["InstanceId"] for i in all_instances() if (tag_value(i) or "").startswith("contest-web-")}
    fs = next((f for f in all_efs() if tag_value(f) == "contest-efs"), None)
    asg = by_name(all_asgs(), "contest-asg", key="AutoScalingGroupName")
    return {"vpc": vpc_id, "subnets": subnets, "sgs": sgs, "igw": igw, "rt": rt, "tg": tg, "alb": alb,
            "lts": lts, "inst": inst, "fs": fs, "asg": asg}


def _micro_steps():
    """按当前真实状态算出「下一条要敲的命令」，ID 已经填好，直接复制粘贴即可。"""
    I = _ids()
    vpc = I["vpc"]
    subs = I["subnets"]
    sgs = I["sgs"]
    alb_sg = sgs.get("contest-alb-sg") or {}
    ec2_sg = sgs.get("contest-ec2-sg") or {}
    db_sg = sgs.get("contest-db-sg") or {}
    igw = I["igw"]
    rt = I["rt"]
    tg = I["tg"]
    alb = I["alb"]
    steps = []

    def add(sid, title, done, cmds, note=""):
        steps.append({"id": sid, "title": title, "done": bool(done), "commands": cmds if not done else [], "note": note})

    add("vpc", "创建 VPC 10.20.0.0/16", vpc,
        ["aws ec2 create-vpc --cidr-block 10.20.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=contest-vpc}]'"])
    for name, cidr, az in (PUBLIC + PRIVATE):
        add(f"subnet-{name}", f"创建子网 {name}（{cidr} / {az}）", name in subs,
            [f"aws ec2 create-subnet --vpc-id {vpc} --cidr-block {cidr} --availability-zone {az} "
             f"--tag-specifications 'ResourceType=subnet,Tags=[{{Key=Name,Value={name}}}]'"] if vpc else [])
    add("igw-create", "创建互联网网关 contest-igw", igw,
        ["aws ec2 create-internet-gateway --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=contest-igw}]'"])
    attached = any(a.get("VpcId") == vpc for a in (igw or {}).get("Attachments", []) or [])
    add("igw-attach", "把网关挂到 contest-vpc", attached,
        [f"aws ec2 attach-internet-gateway --internet-gateway-id {(igw or {}).get('InternetGatewayId', 'igw-你的ID')} --vpc-id {vpc}"] if igw and vpc else [])
    add("rt-create", "创建公有路由表 contest-public-rt", rt,
        [f"aws ec2 create-route-table --vpc-id {vpc} --tag-specifications 'ResourceType=route-table,Tags=[{{Key=Name,Value=contest-public-rt}}]'"] if vpc else [])
    has_route = any(r.get("DestinationCidrBlock") == "0.0.0.0/0" and r.get("GatewayId") == (igw or {}).get("InternetGatewayId")
                    for r in (rt or {}).get("Routes", []) or [])
    add("rt-route", "默认路由 0.0.0.0/0 → 网关", has_route,
        [f"aws ec2 create-route --route-table-id {(rt or {}).get('RouteTableId', 'rtb-你的ID')} "
         f"--destination-cidr-block 0.0.0.0/0 --gateway-id {(igw or {}).get('InternetGatewayId', 'igw-你的ID')}"] if rt and igw else [])
    assoc = {a.get("SubnetId") for a in (rt or {}).get("Associations", []) or []}
    for pub in ("contest-public-1", "contest-public-2"):
        sid = subs.get(pub)
        add(f"rt-assoc-{pub}", f"路由表关联 {pub}", sid and sid in assoc,
            [f"aws ec2 associate-route-table --route-table-id {(rt or {}).get('RouteTableId', 'rtb-你的ID')} --subnet-id {sid}"] if rt and sid else [])
    add("sg-alb", "创建安全组 contest-alb-sg", alb_sg,
        [f'aws ec2 create-security-group --group-name contest-alb-sg --description "Internet to ALB" --vpc-id {vpc}'] if vpc else [])
    add("sg-alb-80", "放行 ALB 的 80 端口（对公网）", _sg_allows(alb_sg, 80, cidr="0.0.0.0/0"),
        [f"aws ec2 authorize-security-group-ingress --group-id {alb_sg.get('GroupId', 'sg-ALB')} --protocol tcp --port 80 --cidr 0.0.0.0/0"] if alb_sg else [])
    add("sg-ec2", "创建安全组 contest-ec2-sg", ec2_sg,
        [f'aws ec2 create-security-group --group-name contest-ec2-sg --description "ALB to EC2" --vpc-id {vpc}'] if vpc else [])
    add("sg-ec2-80", "只放行 ALB → EC2 的 80", _sg_allows(ec2_sg, 80, source_sg=alb_sg.get("GroupId")),
        [f"aws ec2 authorize-security-group-ingress --group-id {ec2_sg.get('GroupId', 'sg-EC2')} --protocol tcp --port 80 "
         f"--source-group {alb_sg.get('GroupId', 'sg-ALB')}"] if ec2_sg and alb_sg else [])
    add("sg-db", "创建安全组 contest-db-sg", db_sg,
        [f'aws ec2 create-security-group --group-name contest-db-sg --description "EC2 to RDS" --vpc-id {vpc}'] if vpc else [])
    add("sg-db-3306", "只放行 EC2 → 数据库的 3306", _sg_allows(db_sg, 3306, source_sg=ec2_sg.get("GroupId")),
        [f"aws ec2 authorize-security-group-ingress --group-id {db_sg.get('GroupId', 'sg-DB')} --protocol tcp --port 3306 "
         f"--source-group {ec2_sg.get('GroupId', 'sg-EC2')}"] if db_sg and ec2_sg else [])
    key_ok = aws_json("ec2", "describe-key-pairs", "--key-names", "contest-key") is not None
    add("key", "创建密钥对 contest-key", key_ok, ["aws ec2 create-key-pair --key-name contest-key"])
    for tag, sub in (("contest-web-1", "contest-private-1"), ("contest-web-2", "contest-private-2")):
        sid = subs.get(sub)
        add(f"ec2-{tag}", f"启动实例 {tag}（私有子网、无公网 IP）", tag in I["inst"],
            [f"aws ec2 run-instances --image-id {AMI} --instance-type t3.micro --key-name contest-key "
             f"--security-group-ids {ec2_sg.get('GroupId', 'sg-EC2')} --subnet-id {sid} --no-associate-public-ip-address "
             f"--tag-specifications 'ResourceType=instance,Tags=[{{Key=Name,Value={tag}}}]'"] if sid and ec2_sg else [])
    lt_sg = ec2_sg.get("GroupId", "sg-EC2")
    lt_data = {"ImageId": AMI, "InstanceType": "t3.micro", "KeyName": "contest-key", "SecurityGroupIds": [lt_sg]}
    add("lt", "创建启动模板 contest-lt", "contest-lt" in I["lts"],
        ["aws ec2 create-launch-template --launch-template-name contest-lt --launch-template-data '"
         + json.dumps(lt_data) + "'"] if ec2_sg else [])
    add("tg", "创建目标组 contest-tg（健康检查 /health）", tg,
        [f"aws elbv2 create-target-group --name contest-tg --protocol HTTP --port 80 --vpc-id {vpc} "
         f"--health-check-path /health --matcher HttpCode=200"] if vpc else [])
    registered = {t.get("Target", {}).get("Id") for t in (tg_targets(tg["TargetGroupArn"]) if tg else [])}
    add("tg-register", "把两台 Web 注册进目标组", tg and {"contest-web-1", "contest-web-2"} <= set(I["inst"]) and
        {I["inst"].get("contest-web-1"), I["inst"].get("contest-web-2")} <= registered,
        [f"aws elbv2 register-targets --target-group-arn {tg.get('TargetGroupArn', 'arn-你的TG')} "
         f"--targets Id={I['inst'].get('contest-web-1', 'i-1')},Port=80 Id={I['inst'].get('contest-web-2', 'i-2')},Port=80"] if tg else [])
    pub1, pub2 = subs.get("contest-public-1"), subs.get("contest-public-2")
    add("alb", "创建负载均衡器 contest-alb（跨两个公有子网）", alb,
        [f"aws elbv2 create-load-balancer --name contest-alb --scheme internet-facing --type application "
         f"--subnets {pub1} {pub2} --security-groups {alb_sg.get('GroupId', 'sg-ALB')}"] if pub1 and pub2 and alb_sg else [])
    has_listener = bool(alb and listeners(alb["LoadBalancerArn"]))
    add("alb-listener", "监听 80 并转发到 contest-tg", has_listener,
        [f"aws elbv2 create-listener --load-balancer-arn {alb.get('LoadBalancerArn', 'arn-你的ALB')} --protocol HTTP --port 80 "
         f"--default-actions Type=forward,TargetGroupArn={tg.get('TargetGroupArn', 'arn-你的TG')}"] if alb and tg else [])
    priv1, priv2 = subs.get("contest-private-1"), subs.get("contest-private-2")
    add("asg", "创建自动伸缩组 contest-asg（2/2/4，跨两个可用区）", I["asg"],
        [f"aws autoscaling create-auto-scaling-group --auto-scaling-group-name contest-asg "
         f"--launch-template LaunchTemplateId={I['lts'].get('contest-lt', 'lt-你的ID')},Version='$Latest' "
         f"--min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier {priv1},{priv2} "
         f"--target-group-arns {tg.get('TargetGroupArn', 'arn-你的TG')}"] if priv1 and priv2 and tg else [])
    has_policy = any(p.get("AutoScalingGroupName") == "contest-asg" for p in all_policies())
    alb_tail = (alb.get("LoadBalancerArn") or "").split("/")[-1]
    tg_tail = (tg.get("TargetGroupArn") or "").split("/")[-1]
    policy_cfg = {"PredefinedMetricSpecification": {"PredefinedMetricType": "ALBRequestCountPerTarget",
                                                    "ResourceLabel": "app/contest-alb/" + alb_tail + "/targetgroup/contest-tg/" + tg_tail},
                  "TargetValue": 50}
    add("asg-policy", "配置目标跟踪伸缩策略", has_policy,
        ["aws autoscaling put-scaling-policy --auto-scaling-group-name contest-asg --policy-name contest-target-tracking "
         "--policy-type TargetTrackingScaling --target-tracking-configuration '" + json.dumps(policy_cfg) + "'"]
        if I["asg"] and alb and tg else [])
    dsg = aws_json("rds", "describe-db-subnet-groups", "--db-subnet-group-name", "contest-private-subnets")
    add("rds-subnets", "创建数据库子网组（两个私有子网）", dsg,
        [f'aws rds create-db-subnet-group --db-subnet-group-name contest-private-subnets '
         f'--db-subnet-group-description "contest private" --subnet-ids {priv1} {priv2}'] if priv1 and priv2 else [])
    add("rds", "创建 RDS MySQL contest-db", by_name(all_rds(), "contest-db", key="DBInstanceIdentifier"),
        [f"aws rds create-db-instance --db-instance-identifier contest-db --engine mysql --db-instance-class db.t3.micro "
         f"--allocated-storage 20 --master-username gameday --master-user-password GameDay@2026 "
         f"--db-subnet-group-name contest-private-subnets --vpc-security-group-ids {db_sg.get('GroupId', 'sg-DB')} "
         f"--no-publicly-accessible --multi-az"] if db_sg else [])
    try:
        import contest_real
        table_ok = contest_real.rds_table_exists()
    except Exception:  # noqa: BLE001
        table_ok = False
    add("rds-sql", "执行官方初始化 SQL（到「赛题 SQL」终端粘贴）", table_ok,
        ["create database test;", "use test;", "create table RdsKillsTest(id varchar(255), value varchar(255));"],
        "这一步不在 AWS CLI 里敲：打开「网页终端 → 赛题 SQL」，把上面三行粘进去回车。")
    fs = I["fs"]
    add("efs", "创建 EFS 文件系统 contest-efs", fs,
        ["aws efs create-file-system --creation-token contest-efs --tags '[{\"Key\":\"Name\",\"Value\":\"contest-efs\"}]'"])
    mounts = {m.get("SubnetId") for m in (efs_mounts(fs["FileSystemId"]) if fs else [])}
    for sub in ("contest-private-1", "contest-private-2"):
        sid = subs.get(sub)
        add(f"efs-mt-{sub}", f"在 {sub} 创建 EFS 挂载目标", sid and sid in mounts,
            [f"aws efs create-mount-target --file-system-id {(fs or {}).get('FileSystemId', 'fs-你的ID')} "
             f"--subnet-id {sid} --security-groups {ec2_sg.get('GroupId', 'sg-EC2')}"] if fs and sid and ec2_sg else [])
    return steps


def next_step():
    steps = _micro_steps()
    total = len(steps)
    for idx, st in enumerate(steps, 1):
        if not st["done"]:
            return {"ok": True, "index": idx, "total": total, "id": st["id"], "title": st["title"],
                    "commands": st["commands"], "note": st["note"], "finished": False}
    return {"ok": True, "index": total, "total": total, "id": None, "title": "全部做完了",
            "commands": [], "note": "现在去 SUNGAME 提交 http://127.0.0.1:18086/ 拿面板分", "finished": True}
