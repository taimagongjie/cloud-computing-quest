from __future__ import annotations
import json
import os
import subprocess
import socket
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'http://127.0.0.1:8766'
ALB = 'http://127.0.0.1:18085'
REPORT = ROOT / 'runtime' / 'data' / 'acceptance.json'
RESULTS = []


def req(url, timeout=40):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')


def status():
    code, body = req(BASE + '/api/status', 90)
    assert code == 200, body
    return json.loads(body)


def action(name, **extra):
    data = json.dumps({'action': name, **extra}).encode()
    request = urllib.request.Request(BASE + '/api/action', data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=300) as r:
        result = json.load(r)
    assert result.get('ok'), result
    return result


def record(name, ok, detail):
    RESULTS.append({'name': name, 'pass': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ' — ' + str(detail), flush=True)
    assert ok, name + ': ' + str(detail)


def wait_until(fn, seconds=120, interval=3):
    end = time.time() + seconds
    last = None
    while time.time() < end:
        try:
            last = fn()
            if last:
                return last
        except Exception as exc:
            last = str(exc)
        time.sleep(interval)
    raise AssertionError(f'等待超时：{last}')


def main():
    action('full')
    s = wait_until(lambda: (lambda x: x if len([i for i in x['instances'] if i['healthy']]) >= 2 and x['rds']['table'] else None)(status()), 180)
    record('弗吉尼亚北部与双AZ', s['region'] == 'us-east-1' and len({i['az'] for i in s['instances'] if i['running']}) >= 2, s['region'])
    record('两台EC2真实健康', len([i for i in s['instances'] if i['healthy']]) >= 2, [(i['name'], i['healthy']) for i in s['instances']])
    record('RDS初始化表', s['rds']['running'] and s['rds']['table'], s['rds'])
    record('EFS真实NFSv4挂载', s['efs']['shared'] and any('nfs' in p.lower() for p in s['efs'].get('protocols', [])), s['efs'])

    req(ALB + '/?key=acceptance-cache')
    code, body = req(ALB + '/?key=acceptance-cache')
    record('MySQL第二次缓存命中', code == 200 and 'cache=HIT' in body, body[-300:])
    s = status()
    record('缓存指标增长', s['metrics']['cache_hit'] > 0, s['metrics']['cache_hit'])

    action('fault', fault='health-path')
    wait_until(lambda: (lambda x: x if all(i['target_state'] == 'unhealthy' for i in x['instances'] if i['running']) else None)(status()), 60)
    code, _ = req(ALB + '/?key=health-fault')
    record('全部unhealthy时ALB执行fail-open', code == 200, code)
    action('fault', fault='health-path', fix=True)
    wait_until(lambda: len([i for i in status()['instances'] if i['healthy']]) >= 2, 90)
    record('连续健康检查后恢复healthy', True, '双目标 healthy')

    action('fault', fault='az-a')
    time.sleep(2)
    code, body = req(ALB + '/?key=az-fault')
    s = status()
    record('A区故障后B区继续服务', code == 200 and any(i['running'] and i['az'] == 'us-east-1b' for i in s['instances']), {'http': code, 'body': body[-180:]})
    action('fault', fault='az-a', fix=True)
    wait_until(lambda: len([i for i in status()['instances'] if i['healthy']]) >= 2, 150)
    record('A区修复恢复双AZ', True, '双AZ健康')

    action('fault', fault='rds')
    time.sleep(2)
    code, body = req(ALB + '/?key=rds-down-proof')
    record('RDS停止时Server降级响应', code == 200 and 'cache=BYPASS' in body, body[-250:])
    action('fault', fault='rds', fix=True)
    wait_until(lambda: status()['rds']['table'], 120)
    record('RDS修复与数据保留', True, 'RdsKillsTest 可查询')

    action('fault', fault='efs')
    s = status()
    record('EFS脱载故障生效', not s['efs']['shared'], s['efs'])
    action('fault', fault='efs', fix=True)
    wait_until(lambda: (lambda x: x['efs']['shared'] and len([i for i in x['instances'] if i['healthy']]) >= 2)(status()), 150)
    record('EFS重挂载与双机健康', True, '共享日志目录恢复')

    action('fault', fault='stop-a1')
    s = status()
    code, _ = req(ALB + '/?key=stop-a1-proof')
    record('主实例停止后B区接管', not s['instances'][0]['running'] and code == 200, {'a1_running': s['instances'][0]['running'], 'alb': code})
    action('fault', fault='stop-a1', fix=True)
    wait_until(lambda: len([i for i in status()['instances'] if i['healthy']]) >= 2, 150)
    record('主实例修复恢复', True, 'A1 健康')

    with socket.create_connection(('127.0.0.1', 22222), timeout=8) as sock:
        banner = sock.recv(100).decode('ascii', 'replace').strip()
    record('SSH端口与OpenSSH服务', banner.startswith('SSH-'), banner)
    for path in ('/', '/console', '/learn'):
        code, _ = req(BASE + path)
        record('集成页面 ' + path, code == 200, code)

    action('timing-real')
    s = status()
    record('真实等待参数可切换', s['timing']['health_interval'] == 30 and s['timing']['warmup_sec'] == 300, s['timing'])
    action('timing-fast')
    s = status()
    record('训练加速参数可恢复', s['timing']['health_interval'] == 2 and s['timing']['warmup_sec'] == 10, s['timing'])
    action('blind-toggle')
    record('盲测模式开启', status()['blind'] is True, True)
    action('blind-toggle')
    record('盲测模式退出', status()['blind'] is False, False)

    action('pressure')
    end = time.time() + 150
    pressure = None
    while time.time() < end:
        s = status()
        pressure = s['pressure']
        if not pressure.get('running') and pressure.get('after') is not None:
            break
        time.sleep(3)
    record('压测报告完成', pressure and pressure.get('after') is not None, pressure)
    record('自动扩容真实发生', pressure['after'] > pressure['before'], {'before': pressure['before'], 'after': pressure['after']})
    record('压测出现有限队列保护', int(pressure['status'].get('503', 0)) > 0, pressure['status'])
    record('压测后缓存仍命中', 'cache=HIT' in pressure.get('cache_body', ''), pressure.get('cache_body', '')[-250:])

    action('full')
    s = wait_until(lambda: (lambda x: x if len([i for i in x['instances'] if i['healthy']]) >= 2 and x['rds']['table'] else None)(status()), 180)
    record('本地运行检查60点', s['scores']['panel_score'] == 60, s['scores']['panel_score'])
    record('AWS API可查询', s['api']['ok'], s['api']['detail'])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'all_pass': True, 'results': RESULTS, 'final': s}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('GAMEDAY_ACCEPTANCE_ALL_PASS', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps({'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'all_pass': False, 'error': str(exc), 'results': RESULTS}, ensure_ascii=False, indent=2), encoding='utf-8')
        raise
