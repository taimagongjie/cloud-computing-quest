from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AWS = "aws" if os.name == "nt" else "aws.exe"
ENDPOINT = "http://127.0.0.1:5001"
LAB = ROOT / "aws_lab"
BUCKET = "lab-bucket-gameday-2026"
LAB_CIDR = "10.99.0.0/16"
SUBNET_CIDR = "10.99.1.0/24"


def aws(*args, timeout=25):
    env = os.environ.copy()
    env.update({"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": "us-east-1", "AWS_PAGER": "", "WSLENV": "AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER"})
    try:
        p = subprocess.run([AWS, "--endpoint-url", ENDPOINT, "--region", "us-east-1", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except Exception as exc:
        return 1, str(exc)


def aws_json(*args):
    code, output = aws(*args, "--output", "json")
    if code != 0:
        return None
    try:
        return json.loads(output)
    except Exception:
        return None


def win_path(path):
    text = str(path)
    if text.startswith("/mnt/") and len(text) > 6:
        return text[5].upper() + ":" + text[6:].replace("/", "\\")
    return text


def api_ready():
    code, _ = aws("sts", "get-caller-identity", "--query", "Account", "--output", "text")
    return code == 0


def tag_value(resource, key="Name"):
    for tag in resource.get("Tags", []) or []:
        if tag.get("Key") == key:
            return tag.get("Value")
    return None


def vpcs():
    return (aws_json("ec2", "describe-vpcs") or {}).get("Vpcs", [])


def lab_vpcs():
    return [v for v in vpcs() if v.get("CidrBlock") == LAB_CIDR]


def subnets():
    return (aws_json("ec2", "describe-subnets") or {}).get("Subnets", [])


def lab_subnets():
    ids = {v["VpcId"] for v in lab_vpcs()}
    return [s for s in subnets() if s.get("CidrBlock") == SUBNET_CIDR and s.get("VpcId") in ids]


def security_groups():
    return (aws_json("ec2", "describe-security-groups") or {}).get("SecurityGroups", [])


def lab_sg():
    return next((g for g in security_groups() if g.get("GroupName") == "lab-web-sg"), None)


def key_pairs():
    return (aws_json("ec2", "describe-key-pairs") or {}).get("KeyPairs", [])


def buckets():
    return [b["Name"] for b in (aws_json("s3api", "list-buckets") or {}).get("Buckets", [])]


def bucket_objects():
    data = aws_json("s3api", "list-objects-v2", "--bucket", BUCKET)
    return [o["Key"] for o in (data or {}).get("Contents", [])]


def sns_topics():
    return [t["TopicArn"] for t in (aws_json("sns", "list-topics") or {}).get("Topics", [])]


def reset():
    if not api_ready():
        return {"ok": False, "error": "AWS API 未响应，请重新双击“启动美国区赛场.bat”"}
    for bucket in [BUCKET]:
        if bucket in buckets():
            aws("s3", "rm", f"s3://{bucket}", "--recursive")
            aws("s3", "rb", f"s3://{bucket}")
    for arn in sns_topics():
        if arn.endswith(":lab-alerts"):
            aws("sns", "delete-topic", "--topic-arn", arn)
    if any(k.get("KeyName") == "lab-key" for k in key_pairs()):
        aws("ec2", "delete-key-pair", "--key-name", "lab-key")
    for sg in security_groups():
        if sg.get("GroupName") == "lab-web-sg":
            aws("ec2", "delete-security-group", "--group-id", sg["GroupId"])
    for vpc in lab_vpcs():
        for subnet in subnets():
            if subnet.get("VpcId") == vpc["VpcId"]:
                aws("ec2", "delete-subnet", "--subnet-id", subnet["SubnetId"])
        for sg in security_groups():
            if sg.get("VpcId") == vpc["VpcId"] and sg.get("GroupName") != "default":
                aws("ec2", "delete-security-group", "--group-id", sg["GroupId"])
        aws("ec2", "delete-vpc", "--vpc-id", vpc["VpcId"])
    LAB.mkdir(parents=True, exist_ok=True)
    (LAB / "hello.txt").write_text("hello from aws cli lab\n", encoding="utf-8")
    return {"ok": True, "lab_dir": str(LAB)}


def solve_vpc():
    aws("ec2", "create-vpc", "--cidr-block", LAB_CIDR)


def solve_tag_vpc():
    vpc = lab_vpcs()[0]
    aws("ec2", "create-tags", "--resources", vpc["VpcId"], "--tags", "Key=Name,Value=lab-vpc")


def solve_subnet():
    vpc = lab_vpcs()[0]
    aws("ec2", "create-subnet", "--vpc-id", vpc["VpcId"], "--cidr-block", SUBNET_CIDR)


def solve_tag_subnet():
    subnet = lab_subnets()[0]
    aws("ec2", "create-tags", "--resources", subnet["SubnetId"], "--tags", "Key=Name,Value=lab-subnet")


def solve_sg():
    vpc = lab_vpcs()[0]
    aws("ec2", "create-security-group", "--group-name", "lab-web-sg", "--description", "lab web sg", "--vpc-id", vpc["VpcId"])


def solve_ingress():
    aws("ec2", "authorize-security-group-ingress", "--group-name", "lab-web-sg", "--protocol", "tcp", "--port", "80", "--cidr", "0.0.0.0/0")


def solve_keypair():
    aws("ec2", "create-key-pair", "--key-name", "lab-key", "--query", "KeyMaterial", "--output", "text")


def solve_bucket():
    aws("s3", "mb", f"s3://{BUCKET}")


def solve_upload():
    aws("s3", "cp", win_path(LAB / "hello.txt"), f"s3://{BUCKET}/hello.txt")


def solve_topic():
    aws("sns", "create-topic", "--name", "lab-alerts")


def _sg_open_80():
    sg = lab_sg()
    if not sg:
        return False
    for perm in sg.get("IpPermissions", []):
        if str(perm.get("FromPort")) == "80" and perm.get("IpProtocol") == "tcp":
            for rng in perm.get("IpRanges", []):
                if rng.get("CidrIp") == "0.0.0.0/0":
                    return True
    return False


TASKS = [
    {"id": "vpc", "title": "创建 VPC 10.99.0.0/16", "points": 10,
     "cmd": "aws ec2 create-vpc --cidr-block 10.99.0.0/16",
     "hint": "输出里有一行 VpcId: vpc-xxxx。想只打印 ID 可加 --query 'Vpc.VpcId' --output text", "solve": solve_vpc,
     "check": lambda: len(lab_vpcs()) >= 1},
    {"id": "tagvpc", "title": "给 VPC 打名字标签 lab-vpc", "points": 10,
     "cmd": "aws ec2 create-tags --resources vpc-你的ID --tags Key=Name,Value=lab-vpc",
     "hint": "把 vpc-你的ID 换成第 1 步输出里的 vpc-xxxx（整段替换）", "solve": solve_tag_vpc,
     "check": lambda: any(tag_value(v) == "lab-vpc" for v in lab_vpcs())},
    {"id": "subnet", "title": "在 VPC 里创建子网 10.99.1.0/24", "points": 10,
     "cmd": "aws ec2 create-subnet --vpc-id vpc-你的ID --cidr-block 10.99.1.0/24",
     "hint": "同样把 vpc-你的ID 换成你的 VPC ID", "solve": solve_subnet,
     "check": lambda: len(lab_subnets()) >= 1},
    {"id": "tagsubnet", "title": "给子网打名字标签 lab-subnet", "points": 10,
     "cmd": "aws ec2 create-tags --resources subnet-你的ID --tags Key=Name,Value=lab-subnet",
     "hint": "子网 ID 是第 3 步输出里的 subnet-xxxx", "solve": solve_tag_subnet,
     "check": lambda: any(tag_value(s) == "lab-subnet" for s in lab_subnets())},
    {"id": "sg", "title": "创建安全组 lab-web-sg", "points": 10,
     "cmd": "aws ec2 create-security-group --group-name lab-web-sg --description \"lab web sg\" --vpc-id vpc-你的ID",
     "hint": "安全组必须建在 VPC 里，所以要带 --vpc-id", "solve": solve_sg,
     "check": lambda: lab_sg() is not None},
    {"id": "ingress", "title": "给安全组放行 80 端口", "points": 10,
     "cmd": "aws ec2 authorize-security-group-ingress --group-name lab-web-sg --protocol tcp --port 80 --cidr 0.0.0.0/0",
     "hint": "协议 tcp、端口 80、来源 0.0.0.0/0，三个参数缺一不可", "solve": solve_ingress,
     "check": _sg_open_80},
    {"id": "keypair", "title": "创建密钥对 lab-key 并存成文件", "points": 10,
     "cmd": "aws ec2 create-key-pair --key-name lab-key --query KeyMaterial --output text > lab-key.pem",
     "hint": "私钥只在创建时返回一次；真实环境里不要把私钥发给别人", "solve": solve_keypair,
     "check": lambda: any(k.get("KeyName") == "lab-key" for k in key_pairs())},
    {"id": "bucket", "title": "创建 S3 桶 lab-bucket-gameday-2026", "points": 10,
     "cmd": "aws s3 mb s3://lab-bucket-gameday-2026",
     "hint": "s3:// 开头，桶名全局唯一；mb 就是 make bucket", "solve": solve_bucket,
     "check": lambda: BUCKET in buckets()},
    {"id": "upload", "title": "上传文件 hello.txt 到 S3", "points": 10,
     "cmd": "aws s3 cp aws_lab\\hello.txt s3://lab-bucket-gameday-2026/hello.txt",
     "hint": "上传后可以验证：aws s3 ls s3://lab-bucket-gameday-2026/", "solve": solve_upload,
     "check": lambda: "hello.txt" in bucket_objects()},
    {"id": "topic", "title": "创建 SNS 主题 lab-alerts", "points": 10,
     "cmd": "aws sns create-topic --name lab-alerts",
     "hint": "返回的 TopicArn 里能看到 :lab-alerts", "solve": solve_topic,
     "check": lambda: any(arn.endswith(":lab-alerts") for arn in sns_topics())},
]


def task_list():
    return [{"id": t["id"], "title": t["title"], "points": t["points"], "cmd": t["cmd"], "hint": t["hint"]} for t in TASKS]


def check_all():
    if not api_ready():
        return {"score": 0, "max": 100, "error": "AWS API 未响应，请重新双击“启动美国区赛场.bat”", "results": []}
    results = []
    total = 0
    for task in TASKS:
        try:
            ok = bool(task["check"]())
            detail = "通过" if ok else "AWS 里还没有这个资源，对照命令再执行一次"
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