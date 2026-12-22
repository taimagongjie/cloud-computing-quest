

'use strict';

const LS = 'aws_exam_sim_v1';

const S = {
  vpc: { name: 'app-vpc', cidr: '10.10.0.0/16' },
  subnets: [
    { name: 'app-public-1', cidr: '10.10.1.0/24', az: 'us-east-1a', public: true },
    { name: 'app-public-2', cidr: '10.10.2.0/24', az: 'us-east-1b', public: true },
    { name: 'app-private-1', cidr: '10.10.11.0/24', az: 'us-east-1a', public: false },
    { name: 'app-private-2', cidr: '10.10.12.0/24', az: 'us-east-1b', public: false }
  ],
  sg: 'app-sg-web',
  key: 'app-key',
  bucket: 'app-data',
  efs: 'app-efs',
  tg: 'app-tg-web',
  alb: 'app-alb',
  lt: 'app-lt-web',
  asg: 'app-asg-web',
  rds: 'app-db'
};

function blank() {
  return {
    vpcs: [], subnets: [], igws: [], rts: [], sgs: [], keys: [], instances: [],
    buckets: [], efs: [], tgs: [], albs: [], lts: [], asgs: [], rds: [], cw: [],
    deliverables: { server: false, efsLogs: false, topology: false, pressure: false, cleanup: false, logout: false },
    faults: {}, tutorial: true, examStart: null, lastResult: null, activeTab: 'exam'
  };
}

function load() {
  try {
    const raw = localStorage.getItem(LS);
    if (!raw) return blank();
    const p = JSON.parse(raw);
    const b = blank();
    return Object.assign(b, p, {
      deliverables: Object.assign(b.deliverables, p.deliverables || {}),
      faults: p.faults || {}
    });
  } catch (e) { return blank(); }
}

let state = load();

function save() {
  try { localStorage.setItem(LS, JSON.stringify(state)); } catch (e) {}
}

const $ = s => document.querySelector(s);
const $$ = s => Array.prototype.slice.call(document.querySelectorAll(s));
const uid = p => p + '-' + Math.random().toString(16).slice(2, 10);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function toast(msg, type) {
  const box = $('#toast');
  if (!box) return;
  const el = document.createElement('div');
  el.className = 'toast ' + (type || 'ok');
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => el.remove(), 2800);
}

function fmtHMS(sec) {
  sec = Math.max(0, Math.floor(sec));
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  return [h, m, s].map(n => String(n).padStart(2, '0')).join(':');
}

const byName = (arr, name) => arr.find(x => x.name === name);
const getVpc = s => s.vpcs.find(v => v.name === S.vpc.name);
const getSub = (s, n) => s.subnets.find(x => x.name === n);
const getSg = (s, n) => s.sgs.find(x => x.name === n);
const getTg = s => byName(s.tgs, S.tg);
const getAlb = s => byName(s.albs, S.alb);
const getAsg = s => byName(s.asgs, S.asg);
const getDb = s => byName(s.rds, S.rds);

function instOk(s, name, subName) {
  const i = byName(s.instances, name);
  const sub = getSub(s, subName);
  const sg = getSg(s, S.sg);
  return !!i && i.type === 't3.micro' && !!sub && i.subnetId === sub.id &&
    !!sg && i.sgId === sg.id && i.keyName === S.key && !!i.userData;
}

const allNamed = s => s.vpcs.length > 0 && s.subnets.length >= 4 && s.instances.length >= 2 &&
  s.tgs.length > 0 && s.albs.length > 0 && s.asgs.length > 0 && s.rds.length > 0 &&
  [s.vpcs, s.subnets, s.igws, s.rts, s.sgs, s.instances, s.buckets, s.efs, s.tgs, s.albs, s.lts, s.asgs, s.rds]
    .every(arr => arr.every(x => x.name));

const checkDefs = {
  vpc: [
    { id: 'v1', label: 'VPC app-vpc / 10.10.0.0/16', pts: 2, hint: 'VPC → Create VPC：Name=app-vpc，CIDR=10.10.0.0/16', test: s => { const v = getVpc(s); return !!v && v.cidr === S.vpc.cidr; } },
    { id: 'v2', label: '公有子网 app-public-1 / 10.10.1.0/24 / 1a', pts: 1, hint: 'Subnets → Create subnet：10.10.1.0/24，us-east-1a，勾“公有子网”', test: s => { const x = getSub(s, 'app-public-1'); return !!x && x.cidr === '10.10.1.0/24' && x.az === 'us-east-1a' && x.public; } },
    { id: 'v3', label: '公有子网 app-public-2 / 10.10.2.0/24 / 1b', pts: 1, hint: '10.10.2.0/24，us-east-1b，勾“公有子网”', test: s => { const x = getSub(s, 'app-public-2'); return !!x && x.cidr === '10.10.2.0/24' && x.az === 'us-east-1b' && x.public; } },
    { id: 'v4', label: '私有子网 app-private-1 / 10.10.11.0/24', pts: 1, hint: '10.10.11.0/24，us-east-1a，不勾公有', test: s => { const x = getSub(s, 'app-private-1'); return !!x && x.cidr === '10.10.11.0/24' && x.az === 'us-east-1a' && !x.public; } },
    { id: 'v5', label: '私有子网 app-private-2 / 10.10.12.0/24', pts: 1, hint: '10.10.12.0/24，us-east-1b，不勾公有', test: s => { const x = getSub(s, 'app-private-2'); return !!x && x.cidr === '10.10.12.0/24' && x.az === 'us-east-1b' && !x.public; } },
    { id: 'v6', label: '公有子网跨 2 AZ', pts: 1, hint: 'app-public-1 在 1a，app-public-2 在 1b', test: s => { const a = getSub(s, 'app-public-1'), b = getSub(s, 'app-public-2'); return !!a && !!b && a.az !== b.az; } },
    { id: 'v7', label: 'IGW app-igw 已附加到 VPC', pts: 1, hint: 'Internet gateways → Create：app-igw；Actions → Attach to VPC', test: s => { const v = getVpc(s), g = byName(s.igws, 'app-igw'); return !!v && !!g && g.vpcId === v.id; } },
    { id: 'v8', label: '路由表 app-rt-public 有 0.0.0.0/0 → IGW', pts: 1, hint: 'Route tables → Create：app-rt-public；Routes → Edit：0.0.0.0/0 指向 app-igw', test: s => { const rt = byName(s.rts, 'app-rt-public'), g = byName(s.igws, 'app-igw'); return !!rt && !!g && rt.routes.some(r => r.dest === '0.0.0.0/0' && r.target === g.id); } },
    { id: 'v9', label: '路由表已关联两个公有子网', pts: 1, hint: 'Subnet associations → Edit：勾 app-public-1 和 app-public-2', test: s => { const rt = byName(s.rts, 'app-rt-public'), a = getSub(s, 'app-public-1'), b = getSub(s, 'app-public-2'); return !!rt && !!a && !!b && rt.associations.includes(a.id) && rt.associations.includes(b.id); } },
    { id: 'v10', label: '安全组 app-sg-web 放行 80 和 443', pts: 2, hint: 'Security groups → Create：app-sg-web；入站加 HTTP 80、HTTPS 443', test: s => { const g = getSg(s, S.sg); return !!g && g.ingress.some(r => r.port === 80) && g.ingress.some(r => r.port === 443); } }
  ],
  ec2: [
    { id: 'e1', label: '密钥对 app-key', pts: 2, hint: 'EC2 → Key pairs → Create key pair：app-key（记得下载 .pem）', test: s => s.keys.some(k => k.name === S.key) },
    { id: 'e2', label: '实例 app-web-1（t3.micro / 公有子网1 / app-sg-web / app-key / User-Data）', pts: 3, hint: 'Launch instance：t3.micro，app-public-1，app-sg-web，app-key，User data 粘脚本', test: s => instOk(s, 'app-web-1', 'app-public-1') },
    { id: 'e3', label: '实例 app-web-2（t3.micro / 公有子网2 / app-sg-web / app-key / User-Data）', pts: 3, hint: '同上，子网换 app-public-2，Name 换 app-web-2', test: s => instOk(s, 'app-web-2', 'app-public-2') },
    { id: 'e4', label: '两台实例跨 2 AZ', pts: 2, hint: '一台在 1a，一台在 1b', test: s => { const a = byName(s.instances, 'app-web-1'), b = byName(s.instances, 'app-web-2'); const sa = s.subnets.find(x => x.id === a?.subnetId), sb = s.subnets.find(x => x.id === b?.subnetId); return !!sa && !!sb && sa.az !== sb.az; } },
    { id: 'e5', label: '两台实例都有 Name 标签', pts: 2, hint: '创建时 Name 填 app-web-1 / app-web-2', test: s => { const a = byName(s.instances, 'app-web-1'), b = byName(s.instances, 'app-web-2'); return !!a && !!b && a.tags?.Name === 'app-web-1' && b.tags?.Name === 'app-web-2'; } }
  ],
  storage: [
    { id: 's1', label: 'S3 桶 app-data', pts: 2, hint: 'S3 → Create bucket：app-data（真实 AWS 要加后缀）', test: s => !!byName(s.buckets, S.bucket) },
    { id: 's2', label: 'S3 版本控制已开启', pts: 2, hint: '桶 → Properties → Bucket Versioning → Enable', test: s => !!byName(s.buckets, S.bucket)?.versioning },
    { id: 's3', label: 'S3 标签 Name=app-data / Env=lab', pts: 2, hint: '桶 → Properties → Tags：Name=app-data，Env=lab', test: s => { const b = byName(s.buckets, S.bucket); return !!b && b.tags?.Name === S.bucket && b.tags?.Env === 'lab'; } },
    { id: 's4', label: '桶里有对象（index.html）', pts: 2, hint: '桶 → Upload → 传 site-index.html，Key 写 index.html', test: s => (byName(s.buckets, S.bucket)?.objects.length || 0) > 0 },
    { id: 's5', label: 'EFS 文件系统 app-efs', pts: 2, hint: 'EFS → Create file system：app-efs', test: s => !!byName(s.efs, S.efs) },
    { id: 's6', label: 'EFS 标签 Name=app-efs / Env=lab', pts: 1, hint: 'EFS → Tags：Name=app-efs，Env=lab', test: s => { const e = byName(s.efs, S.efs); return !!e && e.tags?.Name === S.efs && e.tags?.Env === 'lab'; } },
    { id: 's7', label: 'EFS 挂载点在两个私有子网', pts: 1, hint: 'EFS → File system → Network → Manage：挂 app-private-1/2', test: s => { const e = byName(s.efs, S.efs); if (!e || e.mounts.length < 2) return false; return e.mounts.every(m => { const sub = s.subnets.find(x => x.id === m.subnetId); return !!sub && !sub.public; }); } }
  ],
  elb: [
    { id: 'l1', label: '目标组 app-tg-web（HTTP:80，健康检查 /）', pts: 2, hint: 'EC2 → Target groups → Create：HTTP，80，VPC 选 app-vpc，健康检查路径 /', test: s => { const t = getTg(s); return !!t && t.protocol === 'HTTP' && t.port === 80 && t.healthPath === '/'; } },
    { id: 'l2', label: '目标组注册 ≥2 台实例', pts: 2, hint: 'Target group → Targets → Register：app-web-1、app-web-2', test: s => (getTg(s)?.targets.length || 0) >= 2 },
    { id: 'l3', label: 'ALB app-alb（internet-facing / application / 2 公有子网）', pts: 2, hint: 'Load balancers → Create：Application，internet-facing，挂 app-public-1/2，SG 选 app-sg-web', test: s => { const a = getAlb(s); return !!a && a.scheme === 'internet-facing' && a.type === 'application' && a.subnetIds.length >= 2 && a.subnetIds.every(id => s.subnets.find(x => x.id === id)?.public); } },
    { id: 'l4', label: '监听器 80 默认转发到 app-tg-web', pts: 2, hint: 'ALB → Listeners → Add listener：HTTP 80 → Forward to app-tg-web', test: s => { const a = getAlb(s), t = getTg(s); return !!a && !!t && a.listener?.port === 80 && a.listener?.tgId === t.id; } },
    { id: 'l5', label: '启动模板 app-lt-web（t3.micro / app-key / app-sg-web）', pts: 1, hint: 'EC2 → Launch templates → Create：t3.micro，app-key，app-sg-web，User data 同 EC2', test: s => { const l = byName(s.lts, S.lt); return !!l && l.type === 't3.micro' && l.keyName === S.key && l.sgId === getSg(s, S.sg)?.id; } },
    { id: 'l6', label: 'ASG app-asg-web（min2 / max4 / desired2）', pts: 2, hint: 'Auto Scaling groups → Create：2 / 4 / 2', test: s => { const a = getAsg(s); return !!a && a.min === 2 && a.max === 4 && a.desired === 2; } },
    { id: 'l7', label: 'ASG 跨 2 子网、挂目标组、有伸缩策略', pts: 1, hint: 'ASG 选 app-public-1/2；Target groups 挂 app-tg-web；加 Target tracking CPU 60%', test: s => { const a = getAsg(s), t = getTg(s); return !!a && !!t && a.subnetIds.length >= 2 && a.tgId === t.id && !!a.policy; } }
  ],
  rds: [
    { id: 'r1', label: 'RDS 实例 app-db', pts: 2, hint: 'RDS → Create database：app-db', test: s => !!getDb(s) },
    { id: 'r2', label: '引擎 MySQL', pts: 1, hint: 'Engine type：MySQL', test: s => getDb(s)?.engine === 'mysql' },
    { id: 'r3', label: '规格 db.t3.micro', pts: 1, hint: 'Instance class：db.t3.micro', test: s => getDb(s)?.class === 'db.t3.micro' },
    { id: 'r4', label: '存储 20GB', pts: 1, hint: 'Allocated storage：20 GiB', test: s => getDb(s)?.storage === 20 },
    { id: 'r5', label: '主账号 admin', pts: 1, hint: 'Master username：admin', test: s => getDb(s)?.user === 'admin' },
    { id: 'r6', label: '标签 Name=app-db / Env=lab', pts: 2, hint: 'Tags：Name=app-db，Env=lab', test: s => { const d = getDb(s); return !!d && d.tags?.Name === S.rds && d.tags?.Env === 'lab'; } },
    { id: 'r7', label: '不开 Public access', pts: 2, hint: 'Connectivity：Public access 选 No', test: s => getDb(s)?.public === false },
    { id: 'r8', label: '安全组放行 3306', pts: 1, hint: '新建 app-sg-db，入站 MySQL 3306，源选 app-sg-web', test: s => { const d = getDb(s); if (!d) return false; const g = s.sgs.find(x => x.id === d.sgId); return !!g && g.ingress.some(r => r.port === 3306); } },
    { id: 'r9', label: 'test.RdsKillsTest 表已建', pts: 1, hint: '在 SQL 控制台执行：create database test; use test; create table RdsKillsTest(...)', test: s => { const d = getDb(s); return !!d && d.dbCreated === true && d.table === true; } }
  ]
};

const archDefs = [
  { id: 'a1', label: 'VPC 跨 2 AZ，公有/私有子网各 2，CIDR 不重叠', auto: true, test: s => { const subs = ['app-public-1', 'app-public-2', 'app-private-1', 'app-private-2'].map(n => getSub(s, n)); return !!getVpc(s) && subs.every(Boolean) && new Set(subs.map(x => x.cidr)).size === 4 && new Set([subs[0].az, subs[1].az]).size === 2 && new Set([subs[2].az, subs[3].az]).size === 2; } },
  { id: 'a2', label: 'IGW 已附加，公有路由 0.0.0.0/0，子网关联正确', auto: true, test: s => { const v = getVpc(s), g = byName(s.igws, 'app-igw'), rt = byName(s.rts, 'app-rt-public'); return !!v && !!g && g.vpcId === v.id && !!rt && rt.routes.some(r => r.dest === '0.0.0.0/0' && r.target === g.id) && rt.associations.length >= 2; } },
  { id: 'a3', label: '私有子网按题意 NAT 或隔离', auto: true, test: s => s.subnets.filter(x => !x.public).length >= 2 },
  { id: 'a4', label: '安全组最小权限：Web 80/443，SSH 仅管理网段，DB 3306 仅应用 SG', auto: true, test: s => { const web = getSg(s, S.sg); const db = s.sgs.find(g => g.ingress.some(r => r.port === 3306 && r.source === S.sg)); return !!web && web.ingress.some(r => r.port === 80) && web.ingress.some(r => r.port === 443) && !!db; } },
  { id: 'a5', label: '所有资源 Name 标签，命名统一', auto: true, test: s => allNamed(s) },
  { id: 'a6', label: 'EC2 跨 2 AZ，User Data 自动化，密钥可用', auto: true, test: s => { const a = byName(s.instances, 'app-web-1'), b = byName(s.instances, 'app-web-2'); return !!a && !!b && !!a.userData && !!b.userData && a.keyName === S.key && b.keyName === S.key && getSub(s, 'app-public-1')?.id === a.subnetId && getSub(s, 'app-public-2')?.id === b.subnetId; } },
  { id: 'a7', label: 'Server 二进制 + 配置文件部署，systemd 开机自启', auto: false, key: 'server' },
  { id: 'a8', label: 'ALB 挂 2 个公有子网，监听 80，目标组健康', auto: true, test: s => { const a = getAlb(s), t = getTg(s); return !!a && !!t && a.subnetIds.length >= 2 && a.listener?.tgId === t.id && t.targets.length >= 2; } },
  { id: 'a9', label: 'ASG 跨 2 子网，min/max/desired 合理，挂目标组，有伸缩策略', auto: true, test: s => { const a = getAsg(s); return !!a && a.min === 2 && a.max === 4 && a.desired === 2 && a.subnetIds.length >= 2 && !!a.tgId && !!a.policy; } },
  { id: 'a10', label: 'RDS MySQL 私有子网，初始化 test.RdsKillsTest', auto: true, test: s => { const d = getDb(s); return !!d && d.public === false && d.dbCreated === true && d.table === true; } },
  { id: 'a11', label: 'EFS 挂日志目录，多机共享', auto: false, key: 'efsLogs' },
  { id: 'a12', label: 'CloudWatch 告警：CPU / 状态检查', auto: true, test: s => s.cw.length > 0 },
  { id: 'a13', label: '拓扑图 + 三行说明', auto: false, key: 'topology' },
  { id: 'a14', label: '压测记录：200/503 比例、扩容前后对比', auto: false, key: 'pressure' },
  { id: 'a15', label: '清理临时资源，保留题目要求', auto: false, key: 'cleanup' },
  { id: 'a16', label: '退出登录，不关机', auto: false, key: 'logout' }
];

const faultDefs = [
  { q: '浏览器打开 ALB 域名一直转圈，第一反应查什么？', opts: ['安全组 → 路由 → 公网 IP', '直接重装系统', '先删 RDS'], a: 0, why: '先查入口三层：SG 有没有放 80、公有路由有没有指 IGW、实例有没有公网 IP。' },
  { q: 'ALB 返回 502 Bad Gateway，先看哪里？', opts: ['后端服务活着吗、端口对吗、目标组端口对吗', 'S3 桶策略', 'RDS 存储够不够'], a: 0, why: '502 是网关连不上后端：systemctl status 看服务，ss -ltn 看端口，再对目标组端口。' },
  { q: '目标组一直 unhealthy，最可能是什么？', opts: ['健康检查路径错 / 返回码不是 200 / SG 没放行 ELB', 'EC2 没打标签', 'S3 版本控制没开'], a: 0, why: '健康检查打的是 /：路径、返回码、安全组三道门，逐条对。' },
  { q: 'EC2 连不上 RDS，先查什么？', opts: ['RDS 子网组 / 3306 放通给谁 / 账号库名', 'ALB 监听器', 'CloudWatch 告警'], a: 0, why: '先看 RDS 在不在私有子网组、SG 有没有放 3306、再用 mysql 客户端试账号。' },
  { q: '压测全是 503，是故障吗？', opts: ['不是，Server 只扛 5 并发是正常的，要 ELB + ASG', '是，先重装 Server', '是，先把 RDS 删了'], a: 0, why: '样题明确：超过 5 个请求排队，积压过多返回 503。这是逼你用 ELB 分摊、ASG 扩容。' },
  { q: '两台 EC2 看不到同一份日志，先查什么？', opts: ['EFS 挂载点 / 权限 / 是不是同一个文件系统', 'ALB 健康检查', 'S3 桶名'], a: 0, why: 'EFS 要挂同一个文件系统到同一个目录；挂载点、权限、文件系统 ID 三项对一遍。' }
];

const examPlan = [
  { time: '8:30–8:45', min: 15, task: '通读全卷，纸上画拓扑、定 CIDR，三档标记', done: '图 + 网段' },
  { time: '8:45–9:30', min: 45, task: 'VPC / 4 子网跨 2 AZ / IGW / NAT / 路由 / SG', done: '公有子网能出网' },
  { time: '9:30–10:15', min: 45, task: 'EC2、传 Server + 配置、起服务、开机自启', done: 'curl 200' },
  { time: '10:15–10:45', min: 30, task: 'RDS 建库建表、放通 3306、Server 连上', done: 'RdsKillsTest 存在' },
  { time: '10:45–11:20', min: 35, task: 'ALB + 目标组 + 健康检查', done: '目标组 healthy' },
  { time: '11:20–11:40', min: 20, task: 'EFS 挂日志', done: '两机同一日志' },
  { time: '11:40–12:10', min: 30, task: '午餐（脑子过排障树）', done: '—' },
  { time: '12:10–12:50', min: 40, task: '启动模板 + ASG 跨 2 子网 + 伸缩策略 + 压测', done: 'CPU 高→机器变多' },
  { time: '12:50–13:40', min: 50, task: '排障：逐条修、逐条复测', done: '每条 PASS' },
  { time: '13:40–14:10', min: 30, task: '停手做架构分：标签普查 + 拓扑图 + 三行说明', done: '清单打勾' },
  { time: '14:10–14:30', min: 20, task: '全链路复验、退出登录、不关机', done: '页面能开' }
];

const stationMeta = {
  vpc: { n: '01', title: 'VPC 网络', sub: '双 AZ、4 子网、IGW、路由表、安全组' },
  ec2: { n: '02', title: 'EC2 主机', sub: '密钥、两台实例、User-Data、标签' },
  storage: { n: '03', title: 'S3 + EFS', sub: '桶、版本控制、共享文件系统' },
  elb: { n: '04', title: 'ELB + ASG', sub: '目标组、ALB、启动模板、自动扩缩' },
  rds: { n: '05', title: 'RDS 数据库', sub: 'MySQL、私有子网、初始化 SQL' }
};

function fieldHtml(f) {
  const hint = state.tutorial && f.hint ? `<div class="hint">标准值：${esc(f.hint)}</div>` : '';
  if (f.type === 'select') {
    const opts = (f.options ? f.options(state) : []).map(o =>
      `<option value="${esc(o.value)}" ${o.value === f.def ? 'selected' : ''}>${esc(o.label)}</option>`
    ).join('');
    return `<label class="field"><span>${esc(f.label)}</span><select data-k="${f.k}"><option value="">— 请选择 —</option>${opts}</select>${hint}</label>`;
  }
  if (f.type === 'checks') {
    const opts = (f.options ? f.options(state) : []).map(o =>
      `<label class="chk"><input type="checkbox" data-k="${f.k}" data-multi="1" value="${esc(o.value)}"> ${esc(o.label)}</label>`
    ).join('');
    return `<div class="field"><span>${esc(f.label)}</span><div class="chks">${opts || '<span class="empty" style="padding:0">先创建上游资源</span>'}</div>${hint}</div>`;
  }
  if (f.type === 'checkbox') {
    return `<label class="chk" style="margin-top:7px"><input type="checkbox" data-k="${f.k}"> ${esc(f.label)}</label>${hint}`;
  }
  if (f.type === 'textarea') {
    return `<label class="field" style="grid-column:1/-1"><span>${esc(f.label)}</span><textarea data-k="${f.k}" rows="3" placeholder="${esc(f.placeholder || '')}"></textarea>${hint}</label>`;
  }
  return `<label class="field"><span>${esc(f.label)}</span><input type="${f.type || 'text'}" data-k="${f.k}" placeholder="${esc(f.placeholder || '')}">${hint}</label>`;
}

function renderForm(def) {
  return `<form class="card form" data-form="${def.id}">
    <div class="card-head"><div><h3>${esc(def.title)}</h3><div class="path">${esc(def.path)}</div></div></div>
    <div class="fields">${def.fields.map(fieldHtml).join('')}</div>
    <div class="form-actions"><button class="btn primary" type="submit">${esc(def.action || '创建')}</button></div>
  </form>`;
}

const formDefs = {
  vpc: [
    {
      id: 'f-vpc', title: '创建 VPC', path: 'VPC → Your VPCs → Create VPC',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-vpc', placeholder: 'app-vpc' },
        { k: 'cidr', label: 'IPv4 CIDR', hint: '10.10.0.0/16', placeholder: '10.10.0.0/16' }
      ],
      submit(v, s) {
        if (!v.name || !v.cidr) return { ok: false, msg: 'Name 和 CIDR 都要填' };
        if (!/^\d+\.\d+\.\d+\.\d+\/\d+$/.test(v.cidr)) return { ok: false, msg: 'CIDR 格式不对，例如 10.10.0.0/16' };
        if (s.vpcs.some(x => x.name === v.name)) return { ok: false, msg: 'VPC 名字重复' };
        s.vpcs.push({ id: uid('vpc'), name: v.name, cidr: v.cidr });
        return { ok: true, msg: `VPC ${v.name} 已创建` };
      }
    },
    {
      id: 'f-subnet', title: '创建子网', path: 'VPC → Subnets → Create subnet',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-public-1', placeholder: 'app-public-1' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: `${v.name} (${v.cidr})` })), hint: 'app-vpc' },
        { k: 'cidr', label: 'IPv4 CIDR', hint: '10.10.1.0/24', placeholder: '10.10.1.0/24' },
        { k: 'az', label: '可用区', type: 'select', def: 'us-east-1a', options: () => ['us-east-1a', 'us-east-1b', 'us-east-1c'].map(x => ({ value: x, label: x })), hint: 'us-east-1a' },
        { k: 'public', label: '这是公有子网（稍后关联公有路由表）', type: 'checkbox' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId || !v.cidr || !v.az) return { ok: false, msg: '名字、VPC、CIDR、AZ 都要填' };
        if (s.subnets.some(x => x.name === v.name)) return { ok: false, msg: '子网名字重复' };
        s.subnets.push({ id: uid('subnet'), name: v.name, vpcId: v.vpcId, cidr: v.cidr, az: v.az, public: !!v.public });
        return { ok: true, msg: `子网 ${v.name} 已创建` };
      }
    },
    {
      id: 'f-igw', title: '创建并附加互联网网关', path: 'VPC → Internet gateways → Create → Attach to VPC',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-igw', placeholder: 'app-igw' },
        { k: 'vpcId', label: '附加到 VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
        s.igws.push({ id: uid('igw'), name: v.name, vpcId: v.vpcId });
        return { ok: true, msg: `IGW ${v.name} 已创建并附加` };
      }
    },
    {
      id: 'f-rt', title: '创建公有路由表', path: 'VPC → Route tables → Create route table → Routes / Subnet associations',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-rt-public', placeholder: 'app-rt-public' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
        { k: 'target', label: '0.0.0.0/0 指向', type: 'select', options: s => s.igws.map(g => ({ value: g.id, label: g.name })), hint: 'app-igw' },
        { k: 'subnetIds', label: '关联公有子网（可多选）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId || !v.target) return { ok: false, msg: 'Name、VPC、IGW 都要选' };
        const subs = v.subnetIds || [];
        if (!subs.length) return { ok: false, msg: '至少关联一个公有子网' };
        s.rts.push({ id: uid('rtb'), name: v.name, vpcId: v.vpcId, routes: [{ dest: '0.0.0.0/0', target: v.target }], associations: subs });
        return { ok: true, msg: `路由表 ${v.name} 已创建，关联 ${subs.length} 个子网` };
      }
    },
    {
      id: 'f-sg', title: '创建安全组', path: 'VPC → Security groups → Create security group → Inbound rules',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-sg-web（Web）/ app-sg-db（数据库）', placeholder: 'app-sg-web' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
        { k: 'p80', label: '入站 HTTP 80（0.0.0.0/0）', type: 'checkbox' },
        { k: 'p443', label: '入站 HTTPS 443（0.0.0.0/0）', type: 'checkbox' },
        { k: 'p22', label: '入站 SSH 22（管理网段）', type: 'checkbox' },
        { k: 'p3306', label: '入站 MySQL 3306（源 = app-sg-web）', type: 'checkbox' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
        const ingress = [];
        if (v.p80) ingress.push({ port: 80, source: '0.0.0.0/0' });
        if (v.p443) ingress.push({ port: 443, source: '0.0.0.0/0' });
        if (v.p22) ingress.push({ port: 22, source: '管理网段' });
        if (v.p3306) ingress.push({ port: 3306, source: S.sg });
        if (!ingress.length) return { ok: false, msg: '至少放行一个端口' };
        s.sgs.push({ id: uid('sg'), name: v.name, vpcId: v.vpcId, ingress });
        return { ok: true, msg: `安全组 ${v.name} 已创建` };
      }
    }
  ],
  ec2: [
    {
      id: 'f-key', title: '创建密钥对', path: 'EC2 → Key pairs → Create key pair',
      fields: [{ k: 'name', label: '密钥对名称', hint: 'app-key', placeholder: 'app-key' }],
      submit(v, s) {
        if (!v.name) return { ok: false, msg: '密钥名不能为空' };
        s.keys.push({ id: uid('key'), name: v.name });
        return { ok: true, msg: `密钥 ${v.name} 已创建（真实考场记得下载 .pem）` };
      }
    },
    {
      id: 'f-instance', title: '启动 EC2 实例', path: 'EC2 → Instances → Launch instance',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-web-1 / app-web-2', placeholder: 'app-web-1' },
        { k: 'type', label: '实例类型', type: 'select', def: 't3.micro', options: () => ['t3.micro', 't3.small', 't2.micro'].map(x => ({ value: x, label: x })), hint: 't3.micro' },
        { k: 'subnetId', label: '子网', type: 'select', options: s => s.subnets.map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 / app-public-2' },
        { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' },
        { k: 'keyName', label: '密钥对', type: 'select', options: s => s.keys.map(x => ({ value: x.name, label: x.name })), hint: 'app-key' },
        { k: 'userData', label: 'User data（开机脚本）', type: 'textarea', placeholder: '#!/bin/bash\nyum install -y httpd\nsystemctl enable --now httpd', hint: '粘一段启动 Web 服务的脚本' }
      ],
      submit(v, s) {
        if (!v.name || !v.subnetId || !v.sgId || !v.keyName) return { ok: false, msg: 'Name、子网、SG、密钥都要选' };
        if (!v.userData) return { ok: false, msg: 'User data 不能为空（开机自启就靠它）' };
        s.instances.push({ id: uid('i'), name: v.name, type: v.type || 't3.micro', subnetId: v.subnetId, sgId: v.sgId, keyName: v.keyName, userData: v.userData, tags: { Name: v.name } });
        return { ok: true, msg: `实例 ${v.name} 已启动` };
      }
    }
  ]
};

formDefs.storage = [
  {
    id: 'f-bucket', title: '创建 S3 桶', path: 'S3 → Create bucket → Properties / Tags / Upload',
    fields: [
      { k: 'name', label: '桶名', hint: 'app-data（真实 AWS 加后缀）', placeholder: 'app-data' },
      { k: 'versioning', label: '开启版本控制', type: 'checkbox' },
      { k: 'tagName', label: '标签 Name', hint: 'app-data', placeholder: 'app-data' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' },
      { k: 'objectKey', label: '上传对象 Key', hint: 'index.html', placeholder: 'index.html' }
    ],
    submit(v, s) {
      if (!v.name) return { ok: false, msg: '桶名不能为空' };
      if (s.buckets.some(x => x.name === v.name)) return { ok: false, msg: '桶名重复' };
      s.buckets.push({
        id: uid('s3'), name: v.name, versioning: !!v.versioning,
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' },
        objects: v.objectKey ? [v.objectKey] : []
      });
      return { ok: true, msg: `S3 桶 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-efs', title: '创建 EFS 文件系统', path: 'EFS → Create file system → Network → Mount targets',
    fields: [
      { k: 'name', label: 'Name 标签', hint: 'app-efs', placeholder: 'app-efs' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'subnetIds', label: '挂载点（私有子网，可多选）', type: 'checks', options: s => s.subnets.filter(x => !x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-private-1 + app-private-2' },
      { k: 'sgId', label: '安全组（放行 NFS 2049）', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web 或新建 app-sg-efs' },
      { k: 'tagName', label: '标签 Name', hint: 'app-efs', placeholder: 'app-efs' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
      const subs = v.subnetIds || [];
      if (!subs.length) return { ok: false, msg: '至少选一个挂载子网' };
      s.efs.push({
        id: uid('fs'), name: v.name, vpcId: v.vpcId,
        mounts: subs.map(id => ({ subnetId: id, sgId: v.sgId })),
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' }
      });
      return { ok: true, msg: `EFS ${v.name} 已创建` };
    }
  }
];

formDefs.elb = [
  {
    id: 'f-tg', title: '创建目标组', path: 'EC2 → Target groups → Create target group',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-tg-web', placeholder: 'app-tg-web' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'protocol', label: '协议', type: 'select', def: 'HTTP', options: () => ['HTTP', 'HTTPS', 'TCP'].map(x => ({ value: x, label: x })), hint: 'HTTP' },
      { k: 'port', label: '端口', type: 'number', hint: '80', placeholder: '80' },
      { k: 'healthPath', label: '健康检查路径', hint: '/', placeholder: '/' },
      { k: 'targets', label: '注册实例（可多选）', type: 'checks', options: s => s.instances.map(x => ({ value: x.id, label: `${x.name} (${x.type})` })), hint: 'app-web-1 + app-web-2' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
      const targets = v.targets || [];
      if (!targets.length) return { ok: false, msg: '至少注册一台实例' };
      s.tgs.push({ id: uid('tg'), name: v.name, vpcId: v.vpcId, protocol: v.protocol || 'HTTP', port: +v.port || 80, healthPath: v.healthPath || '/', targets });
      return { ok: true, msg: `目标组 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-alb', title: '创建 Application Load Balancer', path: 'EC2 → Load balancers → Create load balancer → Application',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-alb', placeholder: 'app-alb' },
      { k: 'scheme', label: 'Scheme', type: 'select', def: 'internet-facing', options: () => ['internet-facing', 'internal'].map(x => ({ value: x, label: x })), hint: 'internet-facing' },
      { k: 'type', label: '类型', type: 'select', def: 'application', options: () => ['application', 'network'].map(x => ({ value: x, label: x })), hint: 'application' },
      { k: 'subnetIds', label: '挂载公有子网（可多选）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' },
      { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' },
      { k: 'port', label: '监听器端口', type: 'number', hint: '80', placeholder: '80' },
      { k: 'tgId', label: '默认转发到目标组', type: 'select', options: s => s.tgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-tg-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.tgId) return { ok: false, msg: 'Name 和目标组都要选' };
      const subs = v.subnetIds || [];
      if (!subs.length) return { ok: false, msg: '至少挂一个公有子网' };
      s.albs.push({ id: uid('alb'), name: v.name, scheme: v.scheme || 'internet-facing', type: v.type || 'application', subnetIds: subs, sgId: v.sgId, listener: { port: +v.port || 80, tgId: v.tgId } });
      return { ok: true, msg: `ALB ${v.name} 已创建` };
    }
  },
  {
    id: 'f-lt', title: '创建启动模板', path: 'EC2 → Launch templates → Create launch template',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-lt-web', placeholder: 'app-lt-web' },
      { k: 'ami', label: 'AMI', hint: 'ami-0abcdef1234567890（考场选 Amazon Linux）', placeholder: 'ami-0abcdef1234567890' },
      { k: 'type', label: '实例类型', type: 'select', def: 't3.micro', options: () => ['t3.micro', 't3.small', 't2.micro'].map(x => ({ value: x, label: x })), hint: 't3.micro' },
      { k: 'keyName', label: '密钥对', type: 'select', options: s => s.keys.map(x => ({ value: x.name, label: x.name })), hint: 'app-key' },
      { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.keyName || !v.sgId) return { ok: false, msg: 'Name、密钥、SG 都要选' };
      s.lts.push({ id: uid('lt'), name: v.name, ami: v.ami || 'ami-0abcdef1234567890', type: v.type || 't3.micro', keyName: v.keyName, sgId: v.sgId });
      return { ok: true, msg: `启动模板 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-asg', title: '创建 Auto Scaling 组', path: 'EC2 → Auto Scaling groups → Create Auto Scaling group',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-asg-web', placeholder: 'app-asg-web' },
      { k: 'subnetIds', label: '子网（必须选 2 个）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' },
      { k: 'min', label: 'Minimum capacity', type: 'number', hint: '2', placeholder: '2' },
      { k: 'max', label: 'Maximum capacity', type: 'number', hint: '4', placeholder: '4' },
      { k: 'desired', label: 'Desired capacity', type: 'number', hint: '2', placeholder: '2' },
      { k: 'tgId', label: '目标组', type: 'select', options: s => s.tgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-tg-web' },
      { k: 'ltId', label: '启动模板', type: 'select', options: s => s.lts.map(x => ({ value: x.id, label: x.name })), hint: 'app-lt-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.tgId || !v.ltId) return { ok: false, msg: 'Name、目标组、启动模板都要选' };
      const subs = v.subnetIds || [];
      if (subs.length < 2) return { ok: false, msg: 'ASG 必须选两个子网（双 AZ）' };
      s.asgs.push({ id: uid('asg'), name: v.name, subnetIds: subs, min: +v.min || 0, max: +v.max || 0, desired: +v.desired || 0, tgId: v.tgId, ltId: v.ltId, policy: null });
      return { ok: true, msg: `ASG ${v.name} 已创建` };
    }
  },
  {
    id: 'f-policy', title: '添加伸缩策略', path: 'Auto Scaling group → Automatic scaling → Create dynamic scaling policy',
    fields: [
      { k: 'asgId', label: 'ASG', type: 'select', options: s => s.asgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-asg-web' },
      { k: 'metric', label: '指标', type: 'select', def: 'CPUUtilization', options: () => [{ value: 'CPUUtilization', label: '平均 CPU' }, { value: 'NetworkIn', label: 'NetworkIn' }], hint: 'CPUUtilization' },
      { k: 'target', label: '目标值', type: 'number', hint: '60', placeholder: '60' }
    ],
    submit(v, s) {
      const asg = s.asgs.find(x => x.id === v.asgId);
      if (!asg) return { ok: false, msg: '先创建 ASG' };
      asg.policy = { metric: v.metric || 'CPUUtilization', target: +v.target || 60 };
      return { ok: true, msg: `${asg.name} 已添加伸缩策略` };
    }
  }
];

formDefs.rds = [
  {
    id: 'f-rds', title: '创建 RDS MySQL 实例', path: 'RDS → Create database → MySQL → Connectivity / Tags',
    fields: [
      { k: 'name', label: 'DB identifier', hint: 'app-db', placeholder: 'app-db' },
      { k: 'engine', label: '引擎', type: 'select', def: 'mysql', options: () => ['mysql', 'mariadb', 'postgres'].map(x => ({ value: x, label: x })), hint: 'mysql' },
      { k: 'class', label: '实例规格', type: 'select', def: 'db.t3.micro', options: () => ['db.t3.micro', 'db.t3.small'].map(x => ({ value: x, label: x })), hint: 'db.t3.micro' },
      { k: 'storage', label: '存储 GB', type: 'number', hint: '20', placeholder: '20' },
      { k: 'user', label: '主账号', hint: 'admin', placeholder: 'admin' },
      { k: 'password', label: '密码', type: 'password', hint: '自己定，记牢', placeholder: '至少 8 位' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'subnetIds', label: '子网组（私有子网，选 2 个）', type: 'checks', options: s => s.subnets.filter(x => !x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-private-1 + app-private-2' },
      { k: 'sgId', label: '安全组（放行 3306）', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-db' },
      { k: 'public', label: 'Public access（不要勾）', type: 'checkbox' },
      { k: 'tagName', label: '标签 Name', hint: 'app-db', placeholder: 'app-db' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'DB 名字和 VPC 都要选' };
      const subs = v.subnetIds || [];
      if (subs.length < 2) return { ok: false, msg: '至少选两个私有子网' };
      s.rds.push({
        id: uid('db'), name: v.name, engine: v.engine || 'mysql', class: v.class || 'db.t3.micro',
        storage: +v.storage || 20, user: v.user || 'admin', password: v.password || '',
        vpcId: v.vpcId, subnetIds: subs, sgId: v.sgId, public: !!v.public,
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' }, sql: '', dbCreated: false, table: false
      });
      return { ok: true, msg: `RDS ${v.name} 已创建` };
    }
  },
  {
    id: 'f-sql', title: '执行初始化 SQL', path: 'EC2 上 mysql -h <RDS端点> -u admin -p → 执行 SQL',
    fields: [
      { k: 'rdsId', label: '选择 RDS', type: 'select', options: s => s.rds.map(x => ({ value: x.id, label: x.name })), hint: 'app-db' },
      { k: 'sql', label: 'SQL', type: 'textarea', placeholder: 'create database test;\nuse test;\ncreate table RdsKillsTest(id varchar(255), value varchar(255));', hint: '照抄三行，表名大小写别改' }
    ],
    submit(v, s) {
      const db = s.rds.find(x => x.id === v.rdsId);
      if (!db) return { ok: false, msg: '先创建 RDS' };
      if (!v.sql) return { ok: false, msg: 'SQL 不能为空' };
      db.sql = v.sql;
      const low = v.sql.toLowerCase();
      db.dbCreated = /create\s+database\s+test/.test(low);
      db.table = /create\s+table\s+rdskillstest/.test(low);
      return { ok: true, msg: db.table ? 'RdsKillsTest 表已创建' : 'SQL 已执行，但没检测到 RdsKillsTest 表' };
    }
  },
  {
    id: 'f-alarm', title: '创建 CloudWatch 告警', path: 'CloudWatch → Alarms → Create alarm',
    fields: [
      { k: 'name', label: '告警名称', hint: 'app-cpu-high', placeholder: 'app-cpu-high' },
      { k: 'metric', label: '指标', type: 'select', def: 'CPUUtilization', options: () => [{ value: 'CPUUtilization', label: 'CPUUtilization' }, { value: 'StatusCheckFailed', label: 'StatusCheckFailed' }], hint: 'CPUUtilization' },
      { k: 'threshold', label: '阈值', type: 'number', hint: '60', placeholder: '60' }
    ],
    submit(v, s) {
      if (!v.name) return { ok: false, msg: '告警名称不能为空' };
      s.cw.push({ id: uid('alarm'), name: v.name, metric: v.metric || 'CPUUtilization', threshold: +v.threshold || 60 });
      return { ok: true, msg: `告警 ${v.name} 已创建` };
    }
  }
];

function delBtn(coll, id) {
  return `<button class="mini danger" data-del="${coll}:${id}">删</button>`;
}

function tbl(title, cols, rows, empty) {
  return `<div class="card"><h3>${esc(title)}</h3>${rows.length
    ? `<div class="table-wrap"><table><thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
    : `<div class="empty">${esc(empty)}</div>`}</div>`;
}

function stationTables(key) {
  const s = state;
  if (key === 'vpc') {
    return tbl('VPC', ['Name', 'CIDR', '操作'], s.vpcs.map(v => [esc(v.name), esc(v.cidr), delBtn('vpcs', v.id)]), '还没有 VPC')
      + tbl('子网', ['Name', 'CIDR', 'AZ', '类型', '操作'], s.subnets.map(x => [esc(x.name), esc(x.cidr), esc(x.az), x.public ? '公有' : '私有', delBtn('subnets', x.id)]), '还没有子网')
      + tbl('互联网网关', ['Name', 'VPC', '操作'], s.igws.map(g => [esc(g.name), esc(s.vpcs.find(v => v.id === g.vpcId)?.name || '-'), delBtn('igws', g.id)]), '还没有 IGW')
      + tbl('路由表', ['Name', '路由', '关联子网', '操作'], s.rts.map(r => [esc(r.name), r.routes.map(x => `${esc(x.dest)} → ${esc(s.igws.find(g => g.id === x.target)?.name || x.target)}`).join('<br>'), r.associations.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), delBtn('rts', r.id)]), '还没有路由表')
      + tbl('安全组', ['Name', '入站规则', '操作'], s.sgs.map(g => [esc(g.name), g.ingress.map(r => `${r.port} ← ${esc(r.source)}`).join('<br>'), delBtn('sgs', g.id)]), '还没有安全组');
  }
  if (key === 'ec2') {
    return tbl('密钥对', ['Name', '操作'], s.keys.map(k => [esc(k.name), delBtn('keys', k.id)]), '还没有密钥对')
      + tbl('EC2 实例', ['Name', '类型', '子网', 'AZ', 'SG', '密钥', 'User-Data', '操作'], s.instances.map(i => {
        const sub = s.subnets.find(x => x.id === i.subnetId);
        const sg = s.sgs.find(x => x.id === i.sgId);
        return [esc(i.name), esc(i.type), esc(sub?.name || '-'), esc(sub?.az || '-'), esc(sg?.name || '-'), esc(i.keyName), i.userData ? '有' : '无', delBtn('instances', i.id)];
      }), '还没有实例');
  }
  if (key === 'storage') {
    return tbl('S3 桶', ['Name', '版本控制', '标签', '对象', '操作'], s.buckets.map(b => [esc(b.name), b.versioning ? '开' : '关', `Name=${esc(b.tags?.Name || '-')}<br>Env=${esc(b.tags?.Env || '-')}`, b.objects.map(esc).join('<br>') || '-', delBtn('buckets', b.id)]), '还没有 S3 桶')
      + tbl('EFS', ['Name', '挂载点', '标签', '操作'], s.efs.map(e => [esc(e.name), e.mounts.map(m => esc(s.subnets.find(x => x.id === m.subnetId)?.name || m.subnetId)).join('<br>'), `Name=${esc(e.tags?.Name || '-')}<br>Env=${esc(e.tags?.Env || '-')}`, delBtn('efs', e.id)]), '还没有 EFS');
  }
  if (key === 'elb') {
    return tbl('目标组', ['Name', '协议:端口', '健康检查', '已注册', '操作'], s.tgs.map(t => [esc(t.name), `${esc(t.protocol)}:${t.port}`, esc(t.healthPath), t.targets.map(id => esc(s.instances.find(x => x.id === id)?.name || id)).join('<br>') || '-', delBtn('tgs', t.id)]), '还没有目标组')
      + tbl('ALB', ['Name', 'Scheme', '类型', '子网', '监听器', '操作'], s.albs.map(a => [esc(a.name), esc(a.scheme), esc(a.type), a.subnetIds.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), `${a.listener?.port} → ${esc(s.tgs.find(x => x.id === a.listener?.tgId)?.name || '-')}`, delBtn('albs', a.id)]), '还没有 ALB')
      + tbl('启动模板', ['Name', '类型', '密钥', 'SG', '操作'], s.lts.map(l => [esc(l.name), esc(l.type), esc(l.keyName), esc(s.sgs.find(x => x.id === l.sgId)?.name || '-'), delBtn('lts', l.id)]), '还没有启动模板')
      + tbl('Auto Scaling 组', ['Name', 'min/max/desired', '子网', '目标组', '策略', '操作'], s.asgs.map(a => [esc(a.name), `${a.min}/${a.max}/${a.desired}`, a.subnetIds.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), esc(s.tgs.find(x => x.id === a.tgId)?.name || '-'), a.policy ? `${esc(a.policy.metric)} ${a.policy.target}` : '无', delBtn('asgs', a.id)]), '还没有 ASG');
  }
  if (key === 'rds') {
    return tbl('RDS 实例', ['Name', '引擎', '规格', '存储', 'Public', 'SG', '表', '操作'], s.rds.map(d => [esc(d.name), esc(d.engine), esc(d.class), d.storage + 'GB', d.public ? '是' : '否', esc(s.sgs.find(x => x.id === d.sgId)?.name || '-'), d.table ? 'RdsKillsTest' : (d.dbCreated ? '有库无表' : '未初始化'), delBtn('rds', d.id)]), '还没有 RDS')
      + tbl('CloudWatch 告警', ['Name', '指标', '阈值', '操作'], s.cw.map(a => [esc(a.name), esc(a.metric), a.threshold, delBtn('cw', a.id)]), '还没有告警');
  }
  return '';
}

const stationTips = {
  vpc: '顺序：VPC → 4 个子网 → IGW（创建并附加）→ 路由表（加 0.0.0.0/0 + 关联公有子网）→ 安全组。',
  ec2: '顺序：密钥对 → 两台实例。实例要选对子网、SG、密钥，User data 必须填。',
  storage: '顺序：S3 桶（版本控制 + 标签 + 对象）→ EFS（私有子网挂载点 + 标签）。',
  elb: '顺序：目标组（注册实例）→ ALB（两个公有子网 + 监听器）→ 启动模板 → ASG（两个子网 + 目标组）→ 伸缩策略。',
  rds: '顺序：RDS（私有子网 + 标签 + 不开 Public）→ SQL 初始化 → CloudWatch 告警。'
};

function renderStation(key) {
  const m = stationMeta[key];
  const checks = checkDefs[key].map(d => Object.assign({}, d, { pass: d.test(state) }));
  const score = checks.reduce((a, c) => a + (c.pass ? c.pts : 0), 0);
  const max = checks.reduce((a, c) => a + c.pts, 0);
  $('#panel-' + key).innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">STATION ${m.n}</div><h2>${m.title}</h2><p>${m.sub}</p></div>
      <div class="score-ring"><b>${score}</b><span>/ ${max}</span></div>
    </div>
    <div class="check-strip">${checks.map(c => `<span class="pill ${c.pass ? 'ok' : 'bad'}">${c.pass ? 'PASS' : 'FAIL'} ${esc(c.label)}</span>`).join('')}</div>
    <div class="warn">${esc(stationTips[key])}</div>
    <div class="cols" style="margin-top:14px">
      <div class="col">${formDefs[key].map(renderForm).join('')}</div>
      <div class="col">${stationTables(key)}</div>
    </div>`;
}

function panelScore() {
  return Object.keys(checkDefs).reduce((total, key) =>
    total + checkDefs[key].reduce((sum, d) => sum + (d.test(state) ? d.pts : 0), 0), 0);
}

function archChecked(d) {
  return d.auto ? !!d.test(state) : !!state.deliverables[d.key];
}

function archScore() {
  return archDefs.reduce((sum, d) => sum + (archChecked(d) ? 2.5 : 0), 0);
}

function updateHUD() {
  const p = panelScore(), a = archScore(), t = Math.round(p + a);
  const hs = $('#hudScore'); if (hs) hs.textContent = t;
  const et = $('#examTotal'); if (et) et.textContent = t;
  const ps = $('#panelScore'); if (ps) ps.textContent = p;
  const as = $('#archScore'); if (as) as.textContent = a.toFixed(1);
}

function currentPlanIndex(elapsedSec) {
  if (elapsedSec == null || elapsedSec < 0) return -1;
  let cum = 0;
  for (let i = 0; i < examPlan.length; i++) {
    const start = cum * 60, end = (cum + examPlan[i].min) * 60;
    if (elapsedSec >= start && elapsedSec < end) return i;
    cum += examPlan[i].min;
  }
  return elapsedSec >= 360 * 60 ? examPlan.length : -1;
}

function examResultHtml() {
  const r = state.lastResult;
  if (!r) return '<div class="empty">还没交卷。建完五站、打完架构清单，点“交卷判分”结算。</div>';
  const rows = Object.keys(checkDefs).map(k => {
    const st = r.stations[k] || { got: 0, max: 0 };
    return `<span class="pill ${st.got === st.max ? 'ok' : 'bad'}">${esc(stationMeta[k].title)} ${st.got}/${st.max}</span>`;
  }).join('');
  const advice = r.total >= 90 ? '稳了。闭卷再打一遍，目标 90 分钟内五站全绿。'
    : r.total >= 60 ? '及格线以上。去架构 40 把手工交付补齐，再刷一遍排障。'
    : '先回站 1 把 FAIL 项逐条补齐，别急着交卷。';
  return `<div class="stats" style="margin:6px 0 12px">
      <div class="stat"><b>${r.total}</b><span>总分 /100</span></div>
      <div class="stat"><b>${r.panel}</b><span>面板 /60</span></div>
      <div class="stat"><b>${r.arch.toFixed(1)}</b><span>架构 /40</span></div>
      <div class="stat"><b>${fmtHMS(r.elapsed)}</b><span>已用时间</span></div>
    </div>
    <div class="check-strip">${rows}</div>
    <p style="color:var(--muted);font-size:12.5px;margin:8px 0 0">${advice}</p>`;
}

function renderExam() {
  const total = Math.round(panelScore() + archScore());
  $('#panel-exam').innerHTML = `
    <div class="hero">
      <div class="eyebrow">第三届山东省职业技能大赛 · 云计算项目 · 济南</div>
      <h1>AWS 全真考场 · 五站通关模拟器</h1>
      <p>还原控制台流程、字段、命名、标签和判分逻辑。真实开机 / SSH / 服务 / 日志请用本机 <code>cloudlab</code> 虚机补——模拟器不模拟真实网络和计费。</p>
      <div class="stats">
        <div class="stat"><b>60</b><span>面板分 · 五站</span></div>
        <div class="stat"><b>40</b><span>架构分 · 16 条</span></div>
        <div class="stat"><b id="examTotal">${total}</b><span>当前总分</span></div>
        <div class="stat"><b id="examTimer">06:00:00</b><span>模拟倒计时</span></div>
      </div>
      <div class="actions">
        <button class="btn primary" id="startExamBtn">开始 6 小时模拟考</button>
        <button class="btn" id="resetExamBtn">重置计时</button>
        <button class="btn danger" id="submitExamBtn">交卷判分</button>
      </div>
      <div id="examStatus" class="status"></div>
    </div>
    <div class="card">
      <h3>考场 6 小时脚本（8:30–14:30）</h3>
      <div class="table-wrap"><table><thead><tr><th>时间</th><th>干什么</th><th>完工标志</th></tr></thead><tbody>
        ${examPlan.map((p, i) => `<tr data-i="${i}"><td>${p.time}</td><td>${p.task}</td><td>${p.done}</td></tr>`).join('')}
      </tbody></table></div>
      <div class="warn"><b>13:40 必须停手做交付：</b>标签普查 + 拓扑图 + 三行说明。这 30 分钟决定架构分里最便宜的那一截。</div>
    </div>
    <div class="card">
      <h3>怎么用</h3>
      <ol class="howto">
        <li><b>教程模式</b>开着：每个表单下面会显示标准值，照着填。</li>
        <li>按 <b>站 1 → 站 5</b> 顺序建；每建完一组，点右侧“检查本站”。</li>
        <li>五站全绿后，去 <b>架构 40</b> 把手工交付项打勾。</li>
        <li>想模拟考场：点“开始 6 小时模拟考”，按表推进，13:40 停手。</li>
        <li>练完一轮点“重置”，闭卷再来一遍。</li>
        <li>进度自动存在浏览器里；换浏览器或清缓存会丢，练完截个图。</li>
      </ol>
    </div>
    <div class="card">
      <h3>交卷判分</h3>
      <div id="examResult">${examResultHtml()}</div>
      <p style="color:var(--muted);font-size:12px;margin:10px 0 0">交卷只结算，不锁资源；补完可以再交一次。</p>
    </div>`;
  updateTimer();
}

function updateTimer() {
  const hud = $('#hudTimer');
  if (!hud) return;
  if (!state.examStart) {
    hud.textContent = '06:00:00';
    const et = $('#examTimer'); if (et) et.textContent = '06:00:00';
    const st = $('#examStatus'); if (st) st.textContent = '还没开始。点“开始 6 小时模拟考”进入考场节奏。';
    return;
  }
  const elapsed = Math.floor((Date.now() - state.examStart) / 1000);
  const remain = Math.max(0, 6 * 3600 - elapsed);
  const t = fmtHMS(remain);
  hud.textContent = t;
  const et = $('#examTimer'); if (et) et.textContent = t;
  const st = $('#examStatus');
  if (st) {
    if (elapsed >= 6 * 3600) st.innerHTML = '<b class="red">考试结束。</b> 停手，等裁判。';
    else if (elapsed >= 5 * 3600 + 10 * 60) st.innerHTML = '<b class="red">13:40 到了：停手做交付！</b> 标签普查 + 拓扑图 + 三行说明。';
    else {
      const idx = currentPlanIndex(elapsed);
      st.innerHTML = `已用 ${fmtHMS(elapsed)} · 现在应做：<b>${idx >= 0 && idx < examPlan.length ? examPlan[idx].task : '按表推进'}</b>`;
    }
  }
  const idx = currentPlanIndex(elapsed);
  $$('#panel-exam tr[data-i]').forEach(tr => tr.classList.toggle('now', +tr.dataset.i === idx));
}

function renderArch() {
  const n = archDefs.filter(archChecked).length;
  $('#panel-arch').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">ARCHITECTURE</div><h2>架构分 40 交付清单</h2><p>官方样例 5 条合计 9 分；其余按“达到行业标准”判。这里按 16 条 × 2.5 训练，正式评分以裁判为准。</p></div>
      <div class="score-ring"><b>${(n * 2.5).toFixed(1)}</b><span>/ 40</span></div>
    </div>
    <div class="card">
      ${archDefs.map((d, i) => {
        const checked = archChecked(d);
        return `<div class="arch-row">
          <div class="arch-mark">${d.auto ? '<span class="auto">自动</span>' : `<input type="checkbox" data-arch-manual="${d.key}" ${checked ? 'checked' : ''}>`}</div>
          <div class="arch-body"><b>${i + 1}. ${esc(d.label)}</b><small>${d.auto ? '由当前资源自动判定' : (checked ? '已确认' : '交付时手动确认')}</small></div>
          <div class="arch-state">${checked ? '<span class="ok-text">✓ 达成</span>' : '<span class="bad-text">✕ 未达成</span>'}</div>
        </div>`;
      }).join('')}
    </div>
    <div class="card">
      <h3>三行说明模板</h3>
      <pre id="threeLines">用了什么：VPC(2AZ/4子网) + ALB + ASG(2-4) + EC2(Server) + RDS(MySQL) + EFS(日志)
为什么：ELB 分摊 5 并发限制，ASG 按 CPU 扩容，RDS 托管数据，EFS 集中日志，双 AZ 防单点
怎么验证：ALB 域名 200；ab -n 200 -c 20 观察 503→扩容→200；RDS 有 RdsKillsTest 表；两台 EC2 看到同一日志</pre>
      <button class="btn" data-copy="threeLines">复制模板</button>
    </div>`;
}

const cheatBlocks = [
  {
    title: '站 1 · VPC',
    code: `aws ec2 create-vpc --cidr-block 10.10.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]'
aws ec2 create-internet-gateway --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=app-igw}]'
aws ec2 attach-internet-gateway --internet-gateway-id <IGW> --vpc-id <VPC>
aws ec2 create-subnet --vpc-id <VPC> --cidr-block 10.10.1.0/24 --availability-zone us-east-1a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-public-1}]'
# 10.10.2.0/24 us-east-1b app-public-2；10.10.11.0/24 app-private-1；10.10.12.0/24 app-private-2
aws ec2 create-route-table --vpc-id <VPC> --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=app-rt-public}]'
aws ec2 create-route --route-table-id <RT> --destination-cidr-block 0.0.0.0/0 --gateway-id <IGW>
aws ec2 associate-route-table --route-table-id <RT> --subnet-id <PUB1>
aws ec2 associate-route-table --route-table-id <RT> --subnet-id <PUB2>
aws ec2 create-security-group --group-name app-sg-web --description 'web' --vpc-id <VPC>
aws ec2 authorize-security-group-ingress --group-id <SG> --protocol tcp --port 80 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id <SG> --protocol tcp --port 443 --cidr 0.0.0.0/0`
  },
  {
    title: '站 2 · EC2',
    code: `aws ec2 create-key-pair --key-name app-key --query 'KeyMaterial' --output text > app-key.pem
aws ec2 run-instances --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key ^
  --security-group-ids <SG> --subnet-id <PUB1> --user-data "fileb://./userdata-web.sh" ^
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=app-web-1}]'
# 第二台换 --subnet-id <PUB2>，标签 app-web-2`
  },
  {
    title: '站 3 · S3 + EFS',
    code: `aws s3 mb s3://app-data
aws s3api put-bucket-versioning --bucket app-data --versioning-configuration Status=Enabled
aws s3api put-bucket-tagging --bucket app-data --tagging 'TagSet=[{Key=Name,Value=app-data},{Key=Env,Value=lab}]'
aws s3 cp ./site-index.html s3://app-data/index.html
aws efs create-file-system --creation-token app-efs --tags '[{"Key":"Name","Value":"app-efs"},{"Key":"Env","Value":"lab"}]'
aws efs create-mount-target --file-system-id <FS> --subnet-id <PRIV1> --security-groups <SG>`
  },
  {
    title: '站 4 · ELB + ASG',
    code: `aws elbv2 create-target-group --name app-tg-web --protocol HTTP --port 80 --vpc-id <VPC> --health-check-path /
aws elbv2 register-targets --target-group-arn <TG> --targets "Id=<I1>,Port=80" "Id=<I2>,Port=80"
aws elbv2 create-load-balancer --name app-alb --scheme internet-facing --type application --subnets <PUB1> <PUB2> --security-groups <SG>
aws elbv2 create-listener --load-balancer-arn <ALB> --protocol HTTP --port 80 --default-actions "Type=forward,TargetGroupArn=<TG>"
aws autoscaling create-launch-configuration --launch-configuration-name app-lc-web --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key --security-groups <SG>
aws autoscaling create-auto-scaling-group --auto-scaling-group-name app-asg-web --launch-configuration-name app-lc-web --min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier "<PUB1>,<PUB2>" --target-group-arns <TG>`
  },
  {
    title: '站 5 · RDS',
    code: `aws rds create-db-instance --db-instance-identifier app-db --engine mysql --db-instance-class db.t3.micro ^
  --allocated-storage 20 --master-username admin --master-user-password 'LabPassw0rd!' ^
  --tags '[{"Key":"Name","Value":"app-db"},{"Key":"Env","Value":"lab"}]'

# 建完连上去执行：
create database test;
use test;
create table RdsKillsTest(id varchar(255), value varchar(255));`
  }
];

function renderFaults() {
  const correct = faultDefs.filter((f, i) => state.faults[i] === f.a).length;
  $('#panel-faults').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">TROUBLESHOOTING</div><h2>排障 6 树 · 选择第一反应</h2><p>先选，再看解释。六题全对，排障骨架就有了。</p></div>
      <div class="score-ring"><b>${correct}</b><span>/ ${faultDefs.length}</span></div>
    </div>
    ${faultDefs.map((f, i) => {
      const sel = state.faults[i];
      return `<div class="card fault">
        <div class="q">${i + 1}. ${esc(f.q)}</div>
        <div class="opts">${f.opts.map((o, j) => {
          const cls = sel === undefined ? '' : j === f.a ? 'right' : j === sel ? 'wrong' : '';
          return `<button class="opt ${cls}" data-fault="${i}" data-opt="${j}" ${sel !== undefined ? 'disabled' : ''}>${String.fromCharCode(65 + j)}. ${esc(o)}</button>`;
        }).join('')}</div>
        ${sel !== undefined ? `<div class="why ${sel === f.a ? 'ok' : 'bad'}"><b>${sel === f.a ? '对。' : '不对。'}</b> ${esc(f.why)}</div>` : ''}
      </div>`;
    }).join('')}
    <div class="card"><button class="btn" id="resetFaultsBtn">重做六题</button></div>`;
}

function renderCheat() {
  $('#panel-cheat').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">CHEAT SHEET</div><h2>五站命令速查</h2><p>练习场用；考场点控制台，结构一样。Windows PowerShell 里换行用反引号，CMD 里用 ^。</p></div>
    </div>
    <div class="card">
      <h3>五个词</h3>
      <p style="color:var(--muted);font-size:13px;margin:0">VPC = 小区 · 子网 = 楼 · 安全组 = 门禁 · EC2 = 电脑 · Name 标签 = 门牌号</p>
    </div>
    ${cheatBlocks.map((b, i) => `<div class="card">
      <div class="card-head"><h3>${esc(b.title)}</h3><button class="btn" data-copy="cheat-${i}">复制</button></div>
      <pre id="cheat-${i}"><code>${esc(b.code)}</code></pre>
    </div>`).join('')}`;
}

function renderTaskPanel() {
  const tab = state.activeTab;
  const names = { vpc: '站 1 · VPC', ec2: '站 2 · EC2', storage: '站 3 · 存储', elb: '站 4 · ELB/ASG', rds: '站 5 · RDS', arch: '架构 40', faults: '排障训练', exam: '考场总览', cheat: '速查' };
  const station = $('#taskStation'), scoreEl = $('#taskScore'), checksEl = $('#taskChecks'), hintEl = $('#taskHint');
  if (!station) return;
  station.textContent = names[tab] || '考场';

  if (checkDefs[tab]) {
    const results = checkDefs[tab].map(d => Object.assign({}, d, { pass: d.test(state) }));
    const score = results.reduce((a, r) => a + (r.pass ? r.pts : 0), 0);
    const max = results.reduce((a, r) => a + r.pts, 0);
    scoreEl.textContent = `${score} / ${max}`;
    checksEl.innerHTML = results.map(r => `<div class="check ${r.pass ? 'ok' : 'bad'}">
      <span class="ico">${r.pass ? '✓' : '✕'}</span>
      <div><b>${esc(r.label)}</b><small>${r.pass ? '已达成' : esc(r.hint)}</small></div>
      <em>${r.pts}</em></div>`).join('');
    hintEl.textContent = results.every(r => r.pass) ? '本站满分。去下一站，或重置后闭卷再来。' : '按 FAIL 项逐条补；别急着往下走。';
    return;
  }

  if (tab === 'arch') {
    const n = archDefs.filter(archChecked).length;
    scoreEl.textContent = `${(n * 2.5).toFixed(1)} / 40`;
    checksEl.innerHTML = `<div class="check ${n === 16 ? 'ok' : 'bad'}"><span class="ico">${n === 16 ? '✓' : '✕'}</span><div><b>${n} / 16 条达成</b><small>自动项由资源判定；手工项在页面里打勾。</small></div><em>2.5</em></div>`;
    hintEl.textContent = '官方样例 5 条合计 9 分；本模拟器按 16 条 × 2.5 训练，正式评分以裁判为准。';
    return;
  }

  if (tab === 'faults') {
    const correct = faultDefs.filter((f, i) => state.faults[i] === f.a).length;
    scoreEl.textContent = `${correct} / ${faultDefs.length}`;
    checksEl.innerHTML = faultDefs.map((f, i) => {
      const sel = state.faults[i];
      const ok = sel === f.a;
      return `<div class="check ${sel === undefined ? '' : ok ? 'ok' : 'bad'}">
        <span class="ico">${sel === undefined ? '?' : ok ? '✓' : '✕'}</span>
        <div><b>${esc(f.q)}</b><small>${sel === undefined ? '未作答' : ok ? '答对' : esc(f.why)}</small></div></div>`;
    }).join('');
    hintEl.textContent = '先选第一反应；选完看解释。六题全对，排障骨架就有了。';
    return;
  }

  scoreEl.textContent = `${Math.round(panelScore() + archScore())} / 100`;
  checksEl.innerHTML = `<div class="check"><span class="ico">i</span><div><b>面板 ${panelScore()} / 60</b><small>五站按项给分</small></div></div>
    <div class="check"><span class="ico">i</span><div><b>架构 ${archScore().toFixed(1)} / 40</b><small>16 条交付清单</small></div></div>`;
  hintEl.textContent = '从站 1 开始；每站先照抄，再闭卷。';
}

function updateModeBtn() {
  const b = $('#modeBtn');
  if (b) b.textContent = '教程模式：' + (state.tutorial ? '开' : '关');
}

function collect(form) {
  const v = {};
  form.querySelectorAll('[data-k]').forEach(el => {
    const k = el.dataset.k;
    if (el.type === 'checkbox') {
      if (el.dataset.multi) (v[k] = v[k] || []).push(el.value);
      else v[k] = el.checked;
    } else {
      v[k] = el.value.trim();
    }
  });
  return v;
}

const formMap = {};
Object.keys(formDefs).forEach(k => formDefs[k].forEach(d => { d.station = k; formMap[d.id] = d; }));

function refreshStation() {
  Object.keys(checkDefs).forEach(renderStation);
  renderTaskPanel();
  updateHUD();
  const et = $('#examTotal'); if (et) et.textContent = Math.round(panelScore() + archScore());
}

function switchTab(name, scroll) {
  const changed = state.activeTab !== name;
  state.activeTab = name;
  save();
  $$('#tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
  $$('.tab-panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + name));
  if (changed && checkDefs[name]) renderStation(name);
  if (changed && name === 'arch') renderArch();
  const btn = $('#checkBtn');
  if (btn) btn.textContent = checkDefs[name] ? '检查本站' : '查看总分';
  renderTaskPanel();
  updateHUD();
  if (scroll !== false) window.scrollTo({ top: 0, behavior: 'smooth' });
}

function renderAll() {
  renderExam();
  Object.keys(checkDefs).forEach(renderStation);
  renderArch();
  renderFaults();
  renderCheat();
  renderTaskPanel();
  updateHUD();
  updateModeBtn();
  switchTab(state.activeTab, false);
}

function fallbackCopy(text) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (e) {}
  ta.remove();
  return ok;
}

function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text).then(() => true).catch(() => fallbackCopy(text));
  }
  return Promise.resolve(fallbackCopy(text));
}

document.addEventListener('submit', e => {
  const form = e.target.closest('form[data-form]');
  if (!form) return;
  e.preventDefault();
  const def = formMap[form.dataset.form];
  if (!def) return;
  const res = def.submit(collect(form), state);
  if (res.ok) {
    save();
    refreshStation(def.station);
    toast(res.msg, 'ok');
  } else {
    toast(res.msg, 'err');
  }
});

document.addEventListener('click', e => {
  const tabBtn = e.target.closest('#tabs button[data-tab]');
  if (tabBtn) { switchTab(tabBtn.dataset.tab); return; }

  const del = e.target.closest('[data-del]');
  if (del) {
    const parts = del.dataset.del.split(':');
    const coll = parts[0], id = parts[1];
    if (Array.isArray(state[coll])) state[coll] = state[coll].filter(x => x.id !== id);
    save();
    renderAll();
    toast('已删除');
    return;
  }

  const opt = e.target.closest('[data-fault]');
  if (opt && !opt.disabled) {
    state.faults[opt.dataset.fault] = +opt.dataset.opt;
    save();
    renderFaults();
    renderTaskPanel();
    return;
  }

  const copy = e.target.closest('[data-copy]');
  if (copy) {
    const el = document.getElementById(copy.dataset.copy);
    if (el) copyText(el.innerText || el.textContent || '').then(ok => toast(ok ? '已复制' : '复制失败，请手动选中', ok ? 'ok' : 'err'));
    return;
  }

  if (e.target.id === 'resetFaultsBtn') {
    state.faults = {};
    save();
    renderFaults();
    renderTaskPanel();
    return;
  }
  if (e.target.id === 'startExamBtn') {
    state.examStart = Date.now();
    save();
    renderExam();
    toast('6 小时模拟考开始，按表推进', 'ok');
    return;
  }
  if (e.target.id === 'submitExamBtn') {
    const elapsed = state.examStart ? Math.floor((Date.now() - state.examStart) / 1000) : 0;
    const panel = panelScore(), arch = archScore();
    const stations = {};
    Object.keys(checkDefs).forEach(k => {
      const got = checkDefs[k].reduce((sum, d) => sum + (d.test(state) ? d.pts : 0), 0);
      const max = checkDefs[k].reduce((sum, d) => sum + d.pts, 0);
      stations[k] = { got, max };
    });
    state.lastResult = { at: Date.now(), elapsed, panel, arch, total: Math.round(panel + arch), stations };
    save();
    renderExam();
    toast(`交卷：${state.lastResult.total} / 100`, state.lastResult.total >= 60 ? 'ok' : 'warn');
    return;
  }
  if (e.target.id === 'resetExamBtn') {
    state.examStart = null;
    save();
    renderExam();
    toast('计时已重置', 'warn');
    return;
  }
});

document.addEventListener('change', e => {
  const cb = e.target.closest('[data-arch-manual]');
  if (cb) {
    state.deliverables[cb.dataset.archManual] = cb.checked;
    save();
    renderArch();
    updateHUD();
    renderTaskPanel();
  }
});

$('#checkBtn').addEventListener('click', () => {
  const tab = state.activeTab;
  if (checkDefs[tab]) {
    const results = checkDefs[tab].map(d => Object.assign({}, d, { pass: d.test(state) }));
    const score = results.reduce((a, r) => a + (r.pass ? r.pts : 0), 0);
    const max = results.reduce((a, r) => a + r.pts, 0);
    toast(`本站 ${score} / ${max}`, score === max ? 'ok' : 'warn');
    renderStation(tab);
    renderTaskPanel();
    updateHUD();
  } else {
    toast(`当前总分 ${Math.round(panelScore() + archScore())} / 100`, 'ok');
    updateHUD();
    renderTaskPanel();
  }
});

$('#modeBtn').addEventListener('click', () => {
  state.tutorial = !state.tutorial;
  save();
  updateModeBtn();
  renderAll();
  toast(state.tutorial ? '教程模式：显示标准值' : '闭卷模式：标准值已隐藏', 'warn');
});

$('#resetBtn').addEventListener('click', () => {
  if (!confirm('清空所有资源和进度？')) return;
  state = blank();
  save();
  renderAll();
  toast('已重置，回到干净环境', 'ok');
});

renderAll();
setInterval(updateTimer, 1000);


