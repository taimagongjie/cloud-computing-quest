from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "data" / "aws-resources.json"
AWS = "aws" if os.name == "nt" else "aws.exe"
ENDPOINT = "http://127.0.0.1:5001"
REGION = "us-east-1"
IDS = {}


def call(args, allow_fail=False):
    env = os.environ.copy()
    env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": REGION, "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
    p = subprocess.run([AWS, "--endpoint-url", ENDPOINT, "--region", REGION, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=40)
    output = (p.stdout or p.stderr).strip()
    if p.returncode and not allow_fail:
        raise RuntimeError(f"{' '.join(args[:2])}: {output}")
    if p.returncode:
        print(f"SKIP {' '.join(args[:2])}: {output[:300]}")
        return {}
    if not output:
        return {}
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return {"text": output}


def tags(resource, name):
    return f"ResourceType={resource},Tags=[{{Key=Name,Value={name}}},{{Key=Project,Value=aws-gameday}}]"


def ensure_scaling_policy(alb_arn, tg_arn):
    if not alb_arn or not tg_arn:
        return
    resource_label = alb_arn.split("loadbalancer/")[-1] + "/targetgroup/" + tg_arn.split("targetgroup/")[-1]
    policy = {"TargetValue": 300.0, "PredefinedMetricSpecification": {"PredefinedMetricType": "ALBRequestCountPerTarget", "ResourceLabel": resource_label}}
    call(["autoscaling", "put-scaling-policy", "--auto-scaling-group-name", "gameday-asg", "--policy-name", "gameday-request-target", "--policy-type", "TargetTrackingScaling", "--target-tracking-configuration", json.dumps(policy), "--estimated-instance-warmup", "300"], allow_fail=True)


def main():
    probe = call(["ec2", "describe-vpcs", "--filters", "Name=tag:Name,Values=gameday-vpc", "--query", "Vpcs[0].VpcId", "--output", "text"], allow_fail=True)
    existing = probe.get("text", "").strip()
    if existing and existing != "None":
        print(f"API 资源已存在：{existing}")
        if OUT.exists():
            saved = json.loads(OUT.read_text(encoding="utf-8"))
            ensure_scaling_policy(saved.get("load_balancer"), saved.get("target_group"))
        return

    # 1. VPC、双 AZ 公有／私有子网
    vpc = call(["ec2", "create-vpc", "--cidr-block", "10.10.0.0/16", "--tag-specifications", tags("vpc", "gameday-vpc")])["Vpc"]["VpcId"]
    IDS["vpc"] = vpc
    igw = call(["ec2", "create-internet-gateway", "--tag-specifications", tags("internet-gateway", "gameday-igw")])["InternetGateway"]["InternetGatewayId"]
    IDS["igw"] = igw
    call(["ec2", "attach-internet-gateway", "--internet-gateway-id", igw, "--vpc-id", vpc])
    subnets = {}
    specs = [
        ("public1", "10.10.1.0/24", "us-east-1a", "gameday-public-1"),
        ("public2", "10.10.2.0/24", "us-east-1b", "gameday-public-2"),
        ("private1", "10.10.11.0/24", "us-east-1a", "gameday-private-1"),
        ("private2", "10.10.12.0/24", "us-east-1b", "gameday-private-2"),
    ]
    for key, cidr, az, name in specs:
        subnets[key] = call(["ec2", "create-subnet", "--vpc-id", vpc, "--cidr-block", cidr, "--availability-zone", az, "--tag-specifications", tags("subnet", name)])["Subnet"]["SubnetId"]
    IDS.update(subnets)

    # 2. 公有路由＋每 AZ NAT 与私有默认路由
    public_rt = call(["ec2", "create-route-table", "--vpc-id", vpc, "--tag-specifications", tags("route-table", "gameday-public-rt")])["RouteTable"]["RouteTableId"]
    call(["ec2", "create-route", "--route-table-id", public_rt, "--destination-cidr-block", "0.0.0.0/0", "--gateway-id", igw])
    for key in ("public1", "public2"):
        call(["ec2", "associate-route-table", "--route-table-id", public_rt, "--subnet-id", subnets[key]])
    nat_ids = []
    for index, key in enumerate(("private1", "private2"), 1):
        rt = call(["ec2", "create-route-table", "--vpc-id", vpc, "--tag-specifications", tags("route-table", f"gameday-private-rt-{index}")])["RouteTable"]["RouteTableId"]
        call(["ec2", "associate-route-table", "--route-table-id", rt, "--subnet-id", subnets[key]])
        alloc = call(["ec2", "allocate-address", "--domain", "vpc"], allow_fail=True)
        nat = call(["ec2", "create-nat-gateway", "--subnet-id", subnets[f"public{index}"], "--allocation-id", alloc.get("AllocationId", ""), "--tag-specifications", tags("nat-gateway", f"gameday-nat-{index}")], allow_fail=True)
        nat_id = nat.get("NatGateway", {}).get("NatGatewayId")
        if nat_id:
            nat_ids.append(nat_id)
            call(["ec2", "create-route", "--route-table-id", rt, "--destination-cidr-block", "0.0.0.0/0", "--nat-gateway-id", nat_id], allow_fail=True)
    IDS["nat_gateways"] = nat_ids

    # 3. 分层安全组：ALB、EC2、RDS、EFS 各自独立
    def sg(name, description):
        return call(["ec2", "create-security-group", "--group-name", name, "--description", description, "--vpc-id", vpc, "--tag-specifications", tags("security-group", name)])["GroupId"]

    alb_sg = sg("gameday-alb-sg", "Internet to ALB only")
    ec2_sg = sg("gameday-ec2-sg", "ALB to private EC2")
    db_sg = sg("gameday-rds-sg", "EC2 to RDS MySQL")
    efs_sg = sg("gameday-efs-sg", "EC2 to EFS NFS")
    IDS.update(alb_sg=alb_sg, ec2_sg=ec2_sg, db_sg=db_sg, efs_sg=efs_sg)
    for port in (80, 443):
        call(["ec2", "authorize-security-group-ingress", "--group-id", alb_sg, "--protocol", "tcp", "--port", str(port), "--cidr", "0.0.0.0/0"])
    call(["ec2", "authorize-security-group-ingress", "--group-id", ec2_sg, "--protocol", "tcp", "--port", "80", "--source-group", alb_sg])
    # 本地模拟的管理源；真实账号应替换为选手当场 My IP 或 Session Manager。
    call(["ec2", "authorize-security-group-ingress", "--group-id", ec2_sg, "--protocol", "tcp", "--port", "22", "--cidr", "127.0.0.1/32"])
    call(["ec2", "authorize-security-group-ingress", "--group-id", db_sg, "--protocol", "tcp", "--port", "3306", "--source-group", ec2_sg])
    call(["ec2", "authorize-security-group-ingress", "--group-id", efs_sg, "--protocol", "tcp", "--port", "2049", "--source-group", ec2_sg])
    call(["ec2", "create-key-pair", "--key-name", "gameday-key"], allow_fail=True)

    # 4. 私有 EC2：不分配公网地址，只接受 ALB 流量
    instances = []
    for index, subnet in enumerate((subnets["private1"], subnets["private2"]), 1):
        result = call(["ec2", "run-instances", "--image-id", "ami-0abcdef1234567890", "--instance-type", "t3.micro", "--key-name", "gameday-key", "--security-group-ids", ec2_sg, "--subnet-id", subnet, "--no-associate-public-ip-address", "--metadata-options", "HttpTokens=required,HttpEndpoint=enabled", "--tag-specifications", tags("instance", f"gameday-web-{index}")])
        instances.append(result["Instances"][0]["InstanceId"])
    IDS["instances"] = instances

    # 5. 日志与共享文件系统
    call(["s3", "mb", "s3://gameday-app-data-us-east-1"], allow_fail=True)
    call(["s3api", "put-bucket-versioning", "--bucket", "gameday-app-data-us-east-1", "--versioning-configuration", "Status=Enabled"], allow_fail=True)
    fs = call(["efs", "create-file-system", "--creation-token", "gameday-efs", "--tags", '[{"Key":"Name","Value":"gameday-efs"},{"Key":"Project","Value":"aws-gameday"}]'], allow_fail=True)
    fs_id = fs.get("FileSystemId")
    if fs_id:
        IDS["efs"] = fs_id
        for key in ("private1", "private2"):
            call(["efs", "create-mount-target", "--file-system-id", fs_id, "--subnet-id", subnets[key], "--security-groups", efs_sg], allow_fail=True)

    # 6. RDS 私有子网组与 Multi-AZ（模拟器不支持时记录降级）
    call(["rds", "create-db-subnet-group", "--db-subnet-group-name", "gameday-private-subnets", "--db-subnet-group-description", "GameDay private subnets", "--subnet-ids", subnets["private1"], subnets["private2"], "--tags", '[{"Key":"Name","Value":"gameday-private-subnets"}]'], allow_fail=True)
    rds_args = ["rds", "create-db-instance", "--db-instance-identifier", "gameday-db", "--engine", "mysql", "--db-instance-class", "db.t3.micro", "--allocated-storage", "20", "--master-username", "gameday", "--master-user-password", "GameDay@2026", "--db-subnet-group-name", "gameday-private-subnets", "--vpc-security-group-ids", db_sg, "--no-publicly-accessible", "--tags", '[{"Key":"Name","Value":"gameday-db"},{"Key":"Project","Value":"aws-gameday"}]']
    rds = call([*rds_args, "--multi-az"], allow_fail=True)
    if not rds.get("DBInstance"):
        rds = call(rds_args, allow_fail=True)
    if rds.get("DBInstance"):
        IDS["rds"] = rds["DBInstance"]["DBInstanceIdentifier"]
        IDS["rds_multi_az"] = bool(rds["DBInstance"].get("MultiAZ"))

    # 7. ALB、目标组、监听器与显式健康检查
    tg = call(["elbv2", "create-target-group", "--name", "gameday-tg", "--protocol", "HTTP", "--port", "80", "--vpc-id", vpc, "--health-check-protocol", "HTTP", "--health-check-port", "traffic-port", "--health-check-path", "/health", "--health-check-interval-seconds", "30", "--health-check-timeout-seconds", "5", "--healthy-threshold-count", "5", "--unhealthy-threshold-count", "2", "--matcher", "HttpCode=200"], allow_fail=True)
    tg_arn = tg.get("TargetGroups", [{}])[0].get("TargetGroupArn")
    alb_arn = None
    if tg_arn:
        call(["elbv2", "register-targets", "--target-group-arn", tg_arn, "--targets", f"Id={instances[0]},Port=80", f"Id={instances[1]},Port=80"], allow_fail=True)
        alb = call(["elbv2", "create-load-balancer", "--name", "gameday-alb", "--scheme", "internet-facing", "--type", "application", "--subnets", subnets["public1"], subnets["public2"], "--security-groups", alb_sg, "--tags", '[{"Key":"Name","Value":"gameday-alb"}]'], allow_fail=True)
        alb_arn = alb.get("LoadBalancers", [{}])[0].get("LoadBalancerArn")
        if alb_arn:
            call(["elbv2", "create-listener", "--load-balancer-arn", alb_arn, "--protocol", "HTTP", "--port", "80", "--default-actions", f"Type=forward,TargetGroupArn={tg_arn}"], allow_fail=True)
        IDS["target_group"] = tg_arn
        IDS["load_balancer"] = alb_arn

    # 8. Launch Template＋私有 ASG＋IMDSv2＋目标跟踪
    if tg_arn:
        lt_data = {
            "ImageId": "ami-0abcdef1234567890", "InstanceType": "t3.micro", "KeyName": "gameday-key",
            "SecurityGroupIds": [ec2_sg],
            "MetadataOptions": {"HttpTokens": "required", "HttpEndpoint": "enabled"},
            "TagSpecifications": [{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": "gameday-asg-web"}, {"Key": "Project", "Value": "aws-gameday"}]}],
        }
        lt = call(["ec2", "create-launch-template", "--launch-template-name", "gameday-lt", "--launch-template-data", json.dumps(lt_data), "--tag-specifications", tags("launch-template", "gameday-lt")], allow_fail=True)
        lt_id = lt.get("LaunchTemplate", {}).get("LaunchTemplateId")
        if lt_id:
            IDS["launch_template"] = lt_id
            asg = call(["autoscaling", "create-auto-scaling-group", "--auto-scaling-group-name", "gameday-asg", "--launch-template", f"LaunchTemplateId={lt_id},Version=$Latest", "--min-size", "2", "--max-size", "4", "--desired-capacity", "2", "--vpc-zone-identifier", f"{subnets['private1']},{subnets['private2']}", "--target-group-arns", tg_arn, "--tags", "Key=Name,Value=gameday-asg,PropagateAtLaunch=false", "Key=Project,Value=aws-gameday,PropagateAtLaunch=true"], allow_fail=True)
            if asg is not None:
                call(["autoscaling", "update-auto-scaling-group", "--auto-scaling-group-name", "gameday-asg", "--default-instance-warmup", "300"], allow_fail=True)
                ensure_scaling_policy(alb_arn, tg_arn)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(IDS, ensure_ascii=False, indent=2), encoding="utf-8")
    print("AWS API us-east-1 P0 架构初始化完成：私有 EC2/ASG、NAT、分层 SG、Launch Template")


if __name__ == "__main__":
    main()
