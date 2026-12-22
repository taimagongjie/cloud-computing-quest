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
