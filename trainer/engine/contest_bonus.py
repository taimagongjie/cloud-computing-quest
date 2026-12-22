# -*- coding: utf-8 -*-
"""加分项（可选）：监控告警 / IAM 角色 / 用户数据自动化部署。

这三块在世赛与省赛技术文件里都出现过（“实施监视解决方案，以生成警报并自动响应各种事件”、
“正确创建或更新用户数据配置”、“用户角色的创建和权限管理”），但不在 12 项核心架构评分点里，
所以做成可选加分项：核心 33 步做完已经 100 分，这里是给有余力的同学多拿分的。
"""
from __future__ import annotations

import base64
import json

import contest_lab as cl

ROLE = "contest-ec2-role"
PROFILE = "contest-ec2-profile"
TOPIC = "contest-alerts"
ALARM = "contest-alb-5xx"
ACCOUNT = "123456789012"  # 本地训练环境的固定账号
TOPIC_ARN = "arn:aws:sns:us-east-1:" + ACCOUNT + ":" + TOPIC

USERDATA_SCRIPT = (
    "#!/bin/bash\n"
    "set -e\n"
    "aws s3 cp s3://contest-server/server /opt/gameday/server\n"
    "chmod +x /opt/gameday/server\n"
    "aws s3 cp s3://contest-server/server.json /opt/gameday/server.json\n"
    "systemctl restart gameday\n"
)


def _role():
    data = cl.aws_json("iam", "get-role", "--role-name", ROLE)
    return (data or {}).get("Role")


def _profile():
    data = cl.aws_json("iam", "get-instance-profile", "--instance-profile-name", PROFILE)
    return (data or {}).get("InstanceProfile")


def _alarm():
    data = cl.aws_json("cloudwatch", "describe-alarms", "--alarm-names", ALARM)
    items = (data or {}).get("MetricAlarms", []) or []
    return items[0] if items else None


def _lt_userdata():
    lt = cl.by_name(cl.all_lts(), "contest-lt", key="LaunchTemplateName")
    if not lt:
        return None
    data = cl.aws_json("ec2", "describe-launch-template-versions", "--launch-template-name", "contest-lt",
                       "--versions", "$Latest")
    versions = (data or {}).get("LaunchTemplateVersions", []) or []
    if not versions:
        return None
    return (versions[0].get("LaunchTemplateData") or {}).get("UserData")


def steps():
    """按当前状态给出下一条加分项命令（ID/ARN 已填好）。"""
    out = []
    role = _role()
    profile = _profile()
    alarm = _alarm()
    userdata = _lt_userdata()

    trust = json.dumps({"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]})
    out.append({
        "id": "iam-role", "title": "创建 IAM 角色 contest-ec2-role（给 EC2 用）", "done": bool(role),
        "commands": ["aws iam create-role --role-name " + ROLE + " --assume-role-policy-document '" + trust + "'"],
        "note": "最小权限：服务器只需要读 S3 里的 Server 文件和写监控指标。",
    })
    inline = json.dumps({"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": ["s3:GetObject", "cloudwatch:PutMetricData"], "Resource": "*"}]})
    role_policy = None
    if role:
        data = cl.aws_json("iam", "list-role-policies", "--role-name", ROLE)
        role_policy = (data or {}).get("PolicyNames", []) or []
    out.append({
        "id": "iam-policy", "title": "给角色加内联权限（读 S3 + 写监控指标）", "done": bool(role_policy),
        "commands": ["aws iam put-role-policy --role-name " + ROLE + " --policy-name contest-ec2-inline --policy-document '"
                     + inline + "'"],
        "note": "真比赛里不要给 AdministratorAccess，按需最小权限。",
    })
    out.append({
        "id": "iam-profile", "title": "创建实例配置文件并把角色放进去", "done": bool(profile),
        "commands": ["aws iam create-instance-profile --instance-profile-name " + PROFILE,
                     "aws iam add-role-to-instance-profile --instance-profile-name " + PROFILE + " --role-name " + ROLE],
        "note": "启动模板里引用这个配置文件，新开的机器就自动带上权限。",
    })
    out.append({
        "id": "sns", "title": "创建告警通知主题 contest-alerts 并订阅邮箱", "done": bool(cl.aws_json("sns", "list-topics") and
                                                                               any(TOPIC in t.get("TopicArn", "") for t in
                                                                                   (cl.aws_json("sns", "list-topics") or {}).get("Topics", []))),
        "commands": ["aws sns create-topic --name " + TOPIC,
                     "aws sns subscribe --topic-arn " + TOPIC_ARN + " --protocol email --notification-endpoint contest@example.com"],
        "note": "告警要有人收，所以先建通知主题。",
    })
    alb = cl.by_name(cl.all_albs(), "contest-alb", key="LoadBalancerName") or {}
    alb_tail = (alb.get("LoadBalancerArn") or "").split("/")[-1]
    out.append({
        "id": "alarm", "title": "创建 CloudWatch 告警：ALB 5xx 错误 ≥ 5 次就通知", "done": bool(alarm),
        "commands": ["aws cloudwatch put-metric-alarm --alarm-name " + ALARM
                     + " --namespace AWS/ApplicationELB --metric-name HTTPCode_ELB_5XX_Count"
                     + " --dimensions Name=LoadBalancer,Value=app/contest-alb/" + alb_tail
                     + " --statistic Sum --period 60 --evaluation-periods 1 --threshold 5"
                     + " --comparison-operator GreaterThanOrEqualToThreshold --alarm-actions " + TOPIC_ARN],
        "note": "对应技术文件里的“配置必要的应用程序监视、指标和警报”。",
    })
    b64 = base64.b64encode(USERDATA_SCRIPT.encode("utf-8")).decode()
    out.append({
        "id": "userdata", "title": "给启动模板加用户数据：开机自动下载 Server 并启动", "done": bool(userdata),
        "commands": ["aws ec2 create-launch-template-version --launch-template-name contest-lt --source-version 1"
                     + " --launch-template-data '" + json.dumps({"UserData": b64}) + "'"],
        "note": "对应技术文件里的“正确创建或更新用户数据配置，包括服务器二进制文件和配置文件的下载位置”。"
                "脚本内容（已自动 base64）：从 S3 下载 Server 和 server.json，然后 systemctl restart gameday。",
    })
    return out


def next_step():
    items = steps()
    for idx, item in enumerate(items, 1):
        if not item["done"]:
            return {"ok": True, "index": idx, "total": len(items), "id": item["id"], "title": item["title"],
                    "commands": item["commands"], "note": item["note"], "finished": False}
    return {"ok": True, "index": len(items), "total": len(items), "id": None, "title": "加分项也做完了",
            "commands": [], "note": "核心 12 项 + 加分项都完成，去 SUNGAME 提交 ALB 地址", "finished": True}


def check():
    role = _role()
    profile = _profile()
    alarm = _alarm()
    userdata = _lt_userdata()
    results = [
        {"id": "iam", "title": "IAM 角色 + 实例配置文件", "ok": bool(role and profile),
         "detail": "角色与实例配置文件都在" if role and profile else "还缺角色或实例配置文件"},
        {"id": "alarm", "title": "CloudWatch 告警 + SNS 通知", "ok": bool(alarm),
         "detail": ("告警 " + ALARM + " 已创建") if alarm else "还没有告警 " + ALARM},
        {"id": "userdata", "title": "启动模板用户数据（自动化部署）", "ok": bool(userdata),
         "detail": "启动模板最新版已带 UserData" if userdata else "启动模板还没有 UserData"},
    ]
    return {"score": sum(1 for r in results if r["ok"]), "max": len(results), "results": results}


def reset():
    """清掉加分项资源（最佳努力，失败不影响主流程）。"""
    for args in (
        ("cloudwatch", "delete-alarms", "--alarm-names", ALARM),
        ("sns", "delete-topic", "--topic-arn", TOPIC_ARN),
        ("iam", "remove-role-from-instance-profile", "--instance-profile-name", PROFILE, "--role-name", ROLE),
        ("iam", "delete-instance-profile", "--instance-profile-name", PROFILE),
        ("iam", "delete-role-policy", "--role-name", ROLE, "--policy-name", "contest-ec2-inline"),
        ("iam", "delete-role", "--role-name", ROLE),
    ):
        try:
            cl.aws(*args, timeout=30)
        except Exception:  # noqa: BLE001
            pass
    return {"ok": True}
