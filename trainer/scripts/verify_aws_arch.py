from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESOURCES = json.loads((ROOT / 'runtime' / 'data' / 'aws-resources.json').read_text(encoding='utf-8'))
REPORT = ROOT / 'runtime' / 'data' / 'aws-arch-acceptance.json'
AWS = 'aws' if os.name == 'nt' else 'aws.exe'
ENV = {**os.environ, 'AWS_ACCESS_KEY_ID': 'test', 'AWS_SECRET_ACCESS_KEY': 'test', 'AWS_DEFAULT_REGION': 'us-east-1', 'AWS_PAGER': '', 'WSLENV': 'AWS_ACCESS_KEY_ID:AWS_SECRET_ACCESS_KEY:AWS_DEFAULT_REGION:AWS_PAGER'}
RESULTS = []


def aws(*args):
    p = subprocess.run([AWS, '--endpoint-url', 'http://127.0.0.1:5001', '--region', 'us-east-1', *args], capture_output=True, text=True, encoding='utf-8', errors='replace', env=ENV, timeout=40)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip())
    return json.loads(p.stdout or '{}')


def check(name, condition, detail):
    RESULTS.append({'name': name, 'pass': bool(condition), 'detail': detail})
    print(('PASS ' if condition else 'FAIL ') + name, flush=True)
    if not condition:
        raise AssertionError(f'{name}: {detail}')


def main():
    vpcs = aws('ec2', 'describe-vpcs', '--vpc-ids', RESOURCES['vpc'])['Vpcs']
    check('VPC CIDR', vpcs[0]['CidrBlock'] == '10.10.0.0/16', vpcs[0]['CidrBlock'])
    subnets = aws('ec2', 'describe-subnets', '--filters', 'Name=vpc-id,Values=' + RESOURCES['vpc'])['Subnets']
    game_subnets = [s for s in subnets if s['CidrBlock'].startswith('10.10.')]
    check('四个子网与双AZ', len(game_subnets) == 4 and len({s['AvailabilityZone'] for s in game_subnets}) == 2, [(s['CidrBlock'], s['AvailabilityZone']) for s in game_subnets])
    private_ids = {RESOURCES['private1'], RESOURCES['private2']}
    nats = aws('ec2', 'describe-nat-gateways', '--filter', 'Name=vpc-id,Values=' + RESOURCES['vpc'])['NatGateways']
    check('双AZ NAT可用', len([n for n in nats if n['State'] == 'available']) == 2, [(n['NatGatewayId'], n['State']) for n in nats])
    tables = aws('ec2', 'describe-route-tables', '--filters', 'Name=vpc-id,Values=' + RESOURCES['vpc'])['RouteTables']
    nat_routes = [r for rt in tables for r in rt['Routes'] if r.get('NatGatewayId')]
    check('私有默认路由到NAT', len(nat_routes) >= 2, nat_routes)
    sgs = aws('ec2', 'describe-security-groups', '--filters', 'Name=vpc-id,Values=' + RESOURCES['vpc'])['SecurityGroups']
    by_name = {s['GroupName']: s for s in sgs}
    def has_rule(name, port, source_group=None):
        for rule in by_name[name]['IpPermissions']:
            if rule.get('FromPort') == port:
                if source_group is None or any(g['GroupId'] == source_group for g in rule['UserIdGroupPairs']):
                    return True
        return False
    check('ALB安全组', has_rule('gameday-alb-sg', 80), RESOURCES['alb_sg'])
    check('EC2仅接受ALB 80', has_rule('gameday-ec2-sg', 80, RESOURCES['alb_sg']), RESOURCES['ec2_sg'])
    check('RDS仅接受EC2 3306', has_rule('gameday-rds-sg', 3306, RESOURCES['ec2_sg']), RESOURCES['db_sg'])
    check('EFS仅接受EC2 2049', has_rule('gameday-efs-sg', 2049, RESOURCES['ec2_sg']), RESOURCES['efs_sg'])
    instances = [i for r in aws('ec2', 'describe-instances')['Reservations'] for i in r['Instances'] if i['InstanceId'] in RESOURCES['instances']]
    check('EC2位于私有子网', len(instances) == 2 and all(i['SubnetId'] in private_ids and not i.get('PublicIpAddress') for i in instances), [(i['InstanceId'], i['SubnetId'], i.get('PublicIpAddress')) for i in instances])
    rds = aws('rds', 'describe-db-instances', '--db-instance-identifier', RESOURCES['rds'])['DBInstances'][0]
    check('RDS私有且Multi-AZ', not rds['PubliclyAccessible'] and rds['MultiAZ'], {'public': rds['PubliclyAccessible'], 'multi_az': rds['MultiAZ']})
    mounts = aws('efs', 'describe-mount-targets', '--file-system-id', RESOURCES['efs'])['MountTargets']
    check('EFS双AZ挂载点', len(mounts) == 2 and {m['SubnetId'] for m in mounts} == private_ids, [(m['MountTargetId'], m['SubnetId']) for m in mounts])
    versions = aws('ec2', 'describe-launch-template-versions', '--launch-template-id', RESOURCES['launch_template'], '--versions', '1')['LaunchTemplateVersions']
    data = versions[0]['LaunchTemplateData']
    check('Launch Template启用IMDSv2', data['MetadataOptions']['HttpTokens'] == 'required', data['MetadataOptions'])
    asg = aws('autoscaling', 'describe-auto-scaling-groups', '--auto-scaling-group-names', 'gameday-asg')['AutoScalingGroups'][0]
    asg_subnets = set(asg['VPCZoneIdentifier'].split(','))
    check('ASG使用启动模板与私有双AZ', asg.get('LaunchTemplate', {}).get('LaunchTemplateId') == RESOURCES['launch_template'] and asg_subnets == private_ids and asg['MinSize'] == 2 and asg['MaxSize'] == 4, {'lt': asg.get('LaunchTemplate'), 'subnets': list(asg_subnets)})
    policies = aws('autoscaling', 'describe-policies', '--auto-scaling-group-name', 'gameday-asg')['ScalingPolicies']
    policy = next(p for p in policies if p['PolicyName'] == 'gameday-request-target')
    tt = policy['TargetTrackingConfiguration']
    check('ALB请求数目标跟踪策略', policy['PolicyType'] == 'TargetTrackingScaling' and tt['TargetValue'] == 300 and tt['PredefinedMetricSpecification']['PredefinedMetricType'] == 'ALBRequestCountPerTarget' and policy['EstimatedInstanceWarmup'] == 300, {'type': policy['PolicyType'], 'target': tt['TargetValue'], 'warmup': policy['EstimatedInstanceWarmup']})
    REPORT.write_text(json.dumps({'all_pass': True, 'results': RESULTS}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('AWS_ARCH_ACCEPTANCE_ALL_PASS', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        REPORT.write_text(json.dumps({'all_pass': False, 'error': str(exc), 'results': RESULTS}, ensure_ascii=False, indent=2), encoding='utf-8')
        raise
