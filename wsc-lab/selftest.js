#!/usr/bin/env node
/**
 * 自测脚本：把 index.html 里的脚本抽出来，用 DOM 桩在 Node 里跑一遍核心逻辑。
 * 用法： node selftest.js
 * 退出码 0 = 全过，1 = 有失败。
 */
const fs = require("fs");
const path = require("path");

const htmlPath = path.join(__dirname, "index.html");
const html = fs.readFileSync(htmlPath, "utf8");
const m = html.match(/<script>([\s\S]*)<\/script>/);
if (!m) { console.error("找不到内联脚本"); process.exit(1); }
const script = m[1];

/* ---------- 最小 DOM 桩 ---------- */
const vals = {};
function makeEl(sel) {
  return {
    _sel: sel,
    get value() { return vals[sel] !== undefined ? vals[sel] : ""; },
    set value(v) { vals[sel] = v; },
    innerHTML: "", textContent: "", className: "", id: "",
    classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
    appendChild(){}, removeChild(){}, focus(){}, setAttribute(){}, insertAdjacentHTML(){}, scrollIntoView(){},
    style: {}, options: [], dataset: {}, onclick: null, onkeydown: null,
    scrollTop: 0, scrollHeight: 0,
    get selectedOptions() { return vals[sel + "__sel"] || []; }
  };
}
const cache = {};
const q = s => cache[s] || (cache[s] = makeEl(s));

global.document = {
  querySelector: q,
  querySelectorAll: () => [],
  getElementById: id => q("#" + id),
  createElement: () => makeEl("created"),
  addEventListener(){}
};
global.window = global;
global.localStorage = {
  _d: {},
  getItem(k){ return this._d[k] || null; },
  setItem(k, v){ this._d[k] = v; },
  removeItem(k){ delete this._d[k]; }
};
global.confirm = () => true;
global.location = { hash: "" };

/* ---------- 载入 ---------- */
const api = new Function(script + "\n;return {LX, AWS, K8S, KC, TASKS, store, uid, SCENS, AMIS, ITYPES, EXAM, VIDEO, MAP};")();
const { LX, AWS, K8S, KC, TASKS, store, EXAM, VIDEO, MAP } = api;

let fails = 0, total = 0;
function ok(cond, label, extra) {
  total++;
  if (!cond) fails++;
  console.log((cond ? "  PASS " : "  FAIL ") + label + (extra && !cond ? "  → " + extra : ""));
}

/* ---------- 1. 知识库 ---------- */
console.log("\n[1] 知识公式库");
ok(Array.isArray(KC) && KC.length >= 30, "公式条数 ≥30", "实际 " + KC.length);
ok(KC.every(k => k.cat && k.t && k.f && k.d), "每条都有 cat/t/f/d");
const jumps = KC.filter(k => k.jump);
ok(jumps.length >= 10, "带跳转的公式 ≥10", "实际 " + jumps.length);
ok(jumps.every(k => ["aws", "linux", "k8s", "exam"].includes(k.jump[0])), "跳转目标都是合法视图");

/* ---------- 2. 任务定义 ---------- */
console.log("\n[2] 任务定义");
const tk = Object.keys(TASKS);
ok(tk.length === 15, "15 关", "实际 " + tk.length);
ok(tk.every(k => ["aws", "linux", "k8s", "exam"].includes(TASKS[k].view)), "任务视图合法");

/* ---------- 3. Linux 六步 ---------- */
console.log("\n[3] Linux 六步建站");
LX.reset("six");
[
  "vi /etc/sysconfig/network-scripts/ifcfg-eth1",
  "TYPE=Ethernet","BOOTPROTO=static","NAME=eth1","DEVICE=eth1","ONBOOT=yes",
  "IPADDR=10.23.16.91","PREFIX=24","GATEWAY=10.23.16.1",":wq",
  "systemctl restart network",
  "mkdir -p /mnt/cdrom","mount /dev/cdrom /mnt/cdrom",
  "cat > /etc/yum.repos.d/local.repo","[local]","name=local","baseurl=file:///mnt/cdrom","enabled=1","gpgcheck=0","EOF",
  "yum install -y httpd",
  "systemctl enable httpd","systemctl start httpd",
  "firewall-cmd --permanent --add-service=http","firewall-cmd --reload",
  "echo '<h1>Welcome to WebServerB</h1>' > /var/www/html/index.html",
  "curl -I http://10.23.16.91/"
].forEach(c => LX.exec(c));
let chk = LX.checks();
ok(chk.every(x => x[1]), "六步全过（" + chk.filter(x=>x[1]).length + "/" + chk.length + "）",
   JSON.stringify(chk.filter(x => !x[1]).map(x => x[0])));
ok(LX.net.ip === "10.23.16.91", "IP 生效", LX.net.ip);
ok(LX.net.gw === "10.23.16.1", "网关生效", LX.net.gw);
ok(LX.repos.length === 1 && /file:\/\/\/mnt\/cdrom/.test(LX.repos[0].baseurl), "yum 源解析", JSON.stringify(LX.repos));
ok(!!LX._curlOk, "curl 返回 200");

/* ---------- 4. 依赖校验 ---------- */
console.log("\n[4] yum 依赖链校验");
LX.reset("six");
LX.exec("yum install -y httpd");
ok(!LX.svc.httpd.installed, "没挂光盘时 yum install 应失败");
LX.exec("mkdir -p /mnt/cdrom"); LX.exec("mount /dev/cdrom /mnt/cdrom");
LX.exec("yum install -y httpd");
ok(!LX.svc.httpd.installed, "挂了盘但没配源仍应失败");
LX.exec("echo 'baseurl=file:///nope' > /etc/yum.repos.d/bad.repo");
LX.exec("yum install -y httpd");
ok(!LX.svc.httpd.installed, "源地址不对仍应失败");
LX.exec("cat > /etc/yum.repos.d/local.repo");
["[local]","name=local","baseurl=file:///mnt/cdrom","EOF"].forEach(c => LX.exec(c));
LX.exec("yum install -y httpd");
ok(LX.svc.httpd.installed, "源正确后能安装");

/* ---------- 5. 防火墙成对 ---------- */
console.log("\n[5] firewall-cmd --permanent / --reload");
LX.reset("six");
LX.exec("firewall-cmd --permanent --add-service=http");
ok(LX.fw.services.includes("http") && !LX.fw.reloaded, "只做 permanent 时尚未生效");
LX.exec("firewall-cmd --reload");
ok(LX.fw.reloaded === true, "reload 后生效");

/* ---------- 6. curl 逐层拦截 ---------- */
console.log("\n[6] curl 逐层拦截");
LX.reset("six");
LX.exec("echo hi > /var/www/html/index.html");
LX.exec("firewall-cmd --permanent --add-service=http"); LX.exec("firewall-cmd --reload");
LX.exec("curl -I http://10.23.16.91/");
ok(!LX._curlOk, "httpd 没跑时连不上");
LX.exec("mkdir -p /mnt/cdrom"); LX.exec("mount /dev/cdrom /mnt/cdrom");
LX.exec("cat > /etc/yum.repos.d/local.repo"); ["[local]","baseurl=file:///mnt/cdrom","EOF"].forEach(c=>LX.exec(c));
LX.exec("yum install -y httpd"); LX.exec("systemctl start httpd");
LX.exec("curl -I http://10.23.16.91/");
ok(!!LX._curlOk, "服务起来且放行后 200");

/* ---------- 7. 故障场景可修复 ---------- */
console.log("\n[7] Linux 随机故障可修复");
let fixable = 0;
for (let i = 0; i < 20; i++) {
  LX.reset("fault");
  LX.svc.httpd.running = true;
  LX.fw.services = ["http"]; LX.fw.reloaded = true;
  LX.fs["/var/www/html/index.html"] = { t: "f", c: "<h1>x</h1>\n" };
  LX.fs["/etc/sysconfig/network-scripts/ifcfg-eth1"].c =
    "TYPE=Ethernet\nBOOTPROTO=static\nNAME=eth1\nDEVICE=eth1\nONBOOT=yes\nIPADDR=10.23.16.91\nPREFIX=24\nGATEWAY=10.23.16.1\n";
  LX._curlOk = true;
  if (LX.checks().every(x => x[1])) fixable++;
}
ok(fixable === 20, "20 次随机故障都能修满", fixable + "/20");

/* ---------- 8. AWS：VPC 判分递进 ---------- */
console.log("\n[8] AWS 建 VPC 判分");
AWS.load("vpc");
let j = AWS.judgeList();
ok(j.length === 7 && j.every(x => x[1] === false), "初始全未通过");
AWS.s.vpcs.push({ id:"vpc-1", name:"a", cidr:"10.0.0.0/16" });
AWS.s.subnets.push({ id:"subnet-1", vpc:"vpc-1", cidr:"10.0.1.0/24", az:"a", pub:true, autoPublicIp:true });
AWS.s.subnets.push({ id:"subnet-2", vpc:"vpc-1", cidr:"10.0.2.0/24", az:"b", pub:true, autoPublicIp:true });
AWS.s.igws.push({ id:"igw-1", name:"g", vpc:null });
ok(AWS.judgeList().find(x => x[0].includes("附加"))[1] === false, "IGW 未附加判否");
AWS.s.igws[0].vpc = "vpc-1";
AWS.s.rts.push({ id:"rtb-1", vpc:"vpc-1", routes:[], assoc:[] });
ok(AWS.judgeList().find(x => x[0].includes("默认路由"))[1] === false, "无默认路由判否");
AWS.s.rts[0].routes.push({ dest:"0.0.0.0/0", target:"igw-1", type:"igw" });
AWS.s.rts[0].assoc.push("subnet-1");
ok(AWS.judgeList().find(x => x[0].includes("路由表已关联"))[1] === false, "只关联 1 个子网判否");
AWS.s.rts[0].assoc.push("subnet-2");
ok(AWS.judgeList().every(x => x[1]), "全部建好 100%");

/* ---------- 9. AWS：故障场景 ---------- */
console.log("\n[9] AWS 故障场景");
AWS.load("fault");
ok(AWS.s.igws[0].vpc === null, "故障① IGW 未附加");
ok(AWS.s.rts[0].assoc.length === 0, "故障② 路由表未关联");
ok(!AWS.s.sgs.find(g=>g.name==="web-sg").ingress.some(r=>r.port==="80"), "故障③ 没放行 80");
ok(AWS.s.tgs[0].hcPath === "/health", "故障④ 健康检查路径错");
AWS.s.igws.forEach(g => g.vpc = AWS.s.vpcs[0].id);
AWS.s.rts.forEach(rt => { rt.assoc = AWS.s.subnets.map(s=>s.id); rt.routes=[{dest:"0.0.0.0/0",target:AWS.s.igws[0].id,type:"igw"}]; });
AWS.s.sgs.find(g=>g.name==="web-sg").ingress.push({type:"HTTP",proto:"TCP",port:"80",src:"0.0.0.0/0"});
AWS.s.tgs[0].hcPath = "/";
ok(AWS.judgeList().every(x => x[1]), "四处故障修好后 100%");

/* ---------- 10. AWS：VPC 等向导 ---------- */
console.log("\n[10] AWS「VPC 等」向导");
AWS.load("vpc");
AWS.ui.form = { mode:"vpcandmore", cidr:"10.0.0.0/16", name:"wiz", azN:2, pubN:2, priN:2, nat:"one" };
AWS.doCreateVpc();
ok(AWS.s.vpcs.length === 1, "创建 VPC");
ok(AWS.s.subnets.length === 4, "自动建 4 个子网", "实际 " + AWS.s.subnets.length);
ok(new Set(AWS.s.subnets.map(x=>x.az)).size === 2, "跨 2 个 AZ");
ok(JSON.stringify(AWS.s.subnets.map(x=>x.cidr)) ===
   JSON.stringify(["10.0.1.0/24","10.0.2.0/24","10.0.11.0/24","10.0.12.0/24"]),
   "子网 CIDR 计算正确", JSON.stringify(AWS.s.subnets.map(x=>x.cidr)));
ok(AWS.s.igws[0].vpc === AWS.s.vpcs[0].id, "IGW 自动附加");
ok(AWS.s.rts.some(rt => rt.assoc.length >= 2), "公有路由表关联 2 个子网");
ok(AWS.s.rts.some(rt => rt.routes.some(r=>r.type==="nat")), "NAT 路由写入私有路由表");
ok(AWS.judgeList().every(x => x[1]), "向导建完后 vpc 场景 100%");

AWS.load("vpc");
AWS.ui.form = { mode:"vpconly", cidr:"10.9.0.0/16", name:"only" };
AWS.doCreateVpc();
ok(AWS.s.subnets.length === 0 && AWS.s.igws.length === 0, "「仅 VPC」模式不自动建资源");

/* ---------- 11. AWS：依赖校验 ---------- */
console.log("\n[11] AWS 依赖校验");
AWS.ui.form = { vpc: AWS.s.vpcs[0].id, cidr:"10.9.1.0/24", name:"s1", az:"a", pub:"1" };
AWS.doCreateSubnet();
ok(AWS.s.subnets.length === 1, "子网创建成功");
AWS.ui.form = { vpc: AWS.s.vpcs[0].id, cidr:"10.9.1.0/24", name:"dup" };
AWS.doCreateSubnet();
ok(AWS.s.subnets.length === 1, "重复 CIDR 被拒");
AWS.ui.form = { vpc: AWS.s.vpcs[0].id, cidr:"192.168.1.0/24", name:"outside" };
AWS.doCreateSubnet();
ok(AWS.s.subnets.length === 1, "VPC 范围外的 CIDR 被拒");
AWS.ui.form = { vpc: AWS.s.vpcs[0].id, cidr:"not-cidr" };
AWS.doCreateSubnet();
ok(AWS.s.subnets.length === 1, "非法 CIDR 被拒");

AWS.ui.form = { vpc: AWS.s.vpcs[0].id, name:"rt1" };
AWS.doCreateRt();
const rtid = AWS.s.rts[0].id;
AWS.addDefaultRoute(rtid);
ok(AWS.s.rts[0].routes.length === 0, "无已附加 IGW 时拒绝加默认路由");
AWS.s.igws.push({ id:"igw-x", name:"x", vpc: AWS.s.vpcs[0].id });
AWS.addDefaultRoute(rtid);
ok(AWS.s.rts[0].routes.length === 1, "有 IGW 后可加默认路由");

/* ---------- 12. AWS：启动实例与生命周期 ---------- */
console.log("\n[12] AWS 启动实例 / 生命周期 / ID 格式");
AWS.load("ec2");
const inst = AWS.s.instances[0];
ok(inst.state === "running", "预置实例运行中");
ok(!!inst.publicIp, "公有子网有公网 IP");
ok(inst.statusChecks.system === "2/2 已通过", "状态检查 2/2");
ok(/^i-0[0-9a-f]{16}$/.test(inst.id), "实例 ID 格式 i-0 + 16 hex", inst.id);
ok(/^vpc-0[0-9a-f]{16}$/.test(AWS.s.vpcs[0].id), "VPC ID 格式", AWS.s.vpcs[0].id);
ok(/^sg-0[0-9a-f]{16}$/.test(AWS.s.sgs[0].id), "安全组 ID 格式", AWS.s.sgs[0].id);
AWS.instAction(inst.id, "stop");
ok(inst.state === "stopping", "停止时先进入 stopping");

AWS.load("ec2");
const priv = AWS.s.subnets.find(s => !s.autoPublicIp);
const pinst = AWS.spawnInstance({ name:"priv", ami:"ami-x", amiName:"x", type:"t3.micro",
  subnet: priv.id, sgs:[AWS.s.sgs[0].id], key:"wsc-key", instant:true });
ok(pinst.publicIp === null, "私有子网实例无公网 IP");

AWS.load("ec2");
const pub = AWS.s.subnets.find(s => s.autoPublicIp);
AWS.ui.form = { type:"t3.small", vpc: AWS.s.vpcs[0].id, subnet: pub.id,
  sg: AWS.s.sgs[0].id, key:"wsc-key", monitoring:true, protect:true };
vals["#w_name"] = "new-web";
vals["#w_ud"] = "#!/bin/bash\nyum install -y httpd";
const cnt0 = AWS.s.instances.length;
AWS.doLaunch();
ok(AWS.s.instances.length === cnt0 + 1, "doLaunch 创建实例");
const ni = AWS.s.instances[AWS.s.instances.length - 1];
ok(ni.name === "new-web", "名称写入");
ok(ni.type === "t3.small", "类型生效");
ok(ni.state === "pending", "新实例初始 pending（真实行为）", ni.state);
ok(/httpd/.test(ni.userData), "user-data 保存");
ok(ni.monitoring && ni.protect, "高级选项生效");
ok(AWS.ui.open === null, "提交后表单关闭");

AWS.load("vpc");
let threw = false;
try { AWS.doLaunch(); } catch (e) { threw = true; }
ok(!threw, "无子网时 doLaunch 不抛异常");

/* ---------- 13. AWS：安全组类型自动填充 ---------- */
console.log("\n[13] 安全组规则自动填充");
AWS.load("ec2");
AWS.ui.form = { rules: [{ type:"SSH", proto:"TCP", port:"22", src:"0.0.0.0/0" }] };
AWS.setRule(0, "type", "HTTPS");
ok(AWS.ui.form.rules[0].port === "443", "选 HTTPS 自动填 443");
AWS.setRule(0, "type", "MySQL/Aurora");
ok(AWS.ui.form.rules[0].port === "3306", "选 MySQL 自动填 3306");
AWS.setRule(0, "type", "全部 ICMP");
ok(AWS.ui.form.rules[0].proto === "ICMP", "选 ICMP 自动改协议");

/* ---------- 14. AWS：ELB / ASG / RDS ---------- */
console.log("\n[14] 负载均衡 / ASG / RDS 依赖校验");
AWS.load("elb");
AWS.ui.form = { name:"lb", scheme:"internet-facing", vpc: AWS.s.vpcs[0].id, sg: AWS.s.sgs[0].id, port:"80", tg:"tg", hc:"/" };
vals["#lb_subs__sel"] = [{ value: AWS.s.subnets[0].id }];
AWS.doCreateLb();
ok(AWS.s.lbs.length === 0, "只选 1 个子网被拒");
vals["#lb_subs__sel"] = [{ value: AWS.s.subnets[0].id }, { value: AWS.s.subnets[0].id }];
AWS.doCreateLb();
ok(AWS.s.lbs.length === 0, "两子网同 AZ 被拒");
vals["#lb_subs__sel"] = [{ value: AWS.s.subnets[0].id }, { value: AWS.s.subnets[1].id }];
AWS.doCreateLb();
ok(AWS.s.lbs.length === 1 && AWS.s.tgs.length === 1, "跨 AZ 创建成功");
ok(AWS.s.tgs[0].targets.length >= 1, "目标组自动带上实例");
ok(AWS.judgeList().every(x => x[1]), "elb 场景 100%");

AWS.load("asg");
AWS.s.tgs.push({ id:"tg-a", name:"tg", proto:"HTTP", port:"80", vpc: AWS.s.vpcs[0].id,
  hcPath:"/", targets:[AWS.s.instances[0].id] });
AWS.ui.form = { name:"asg1", lt:"lt1", type:"t3.micro", tg:"tg-a", min:"1", des:"2", max:"4" };
vals["#asg_min"]="1"; vals["#asg_des"]="2"; vals["#asg_max"]="4";
AWS.doCreateAsg();
ok(AWS.s.asgs.length === 1, "ASG 创建成功");
vals["#asg_min"]="5"; vals["#asg_des"]="2"; vals["#asg_max"]="4";
AWS.doCreateAsg();
ok(AWS.s.asgs.length === 1, "容量非法被拒");
ok(AWS.judgeList().every(x => x[1]), "asg 场景 100%");

AWS.load("rds");
AWS.ui.form = { ident:"db1", engine:"MySQL 8.0", cls:"db.t3.micro", sg: AWS.s.sgs[0].id, pub:"0" };
vals["#db_subs__sel"] = [{ value: AWS.s.subnets[0].id }];
AWS.doCreateDb();
ok(AWS.s.dbs.length === 0, "子网组只有 1 个子网被拒");
vals["#db_subs__sel"] = [{ value: AWS.s.subnets[0].id }, { value: AWS.s.subnets[1].id }];
AWS.doCreateDb();
ok(AWS.s.dbs.length === 1 && AWS.s.dbs[0].azCount === 2, "跨 AZ 子网组创建成功");
ok(AWS.judgeList().every(x => x[1]), "rds 场景 100%");

/* ---------- 15. 区域切换 ---------- */
console.log("\n[15] 区域切换");
AWS.load("ec2");
AWS.setRegion("us-east-1");
ok(AWS.s.region === "us-east-1", "区域已切换");
ok(AWS.s.subnets.every(s => s.az.startsWith("us-east-1")), "子网可用区跟随区域");
AWS.setRegion("cn-northwest-1");

/* ---------- 15b. S3 / IAM / CloudWatch / CloudFormation ---------- */
console.log("\n[15b] 安全与存储扩展");
const svcKeys = AWS.SERVICES().map(x => x.k);
ok(["s3","iam","cw","cfn"].every(k => svcKeys.includes(k)), "侧栏新增 S3/IAM/CloudWatch/CloudFormation", svcKeys.join(","));

AWS.load("sec");
ok(AWS.scen === "sec", "sec 场景已加载", AWS.scen);
ok(AWS.s.vpcs.length === 1, "sec 场景预置了 VPC");
ok(AWS.s.snsTopics.length === 1, "预置了 SNS 主题");
ok(AWS.judgeList().length === 10 && AWS.judgeList().every(x => !x[1]), "sec 初始全未通过");

/* S3 */
AWS.ui.form = { name: "Bad_Bucket" };
AWS.doCreateBucket();
ok(AWS.s.s3buckets.length === 0, "非法桶名被拒");
AWS.ui.form = { name: "wsc-bucket" };
AWS.doCreateBucket();
ok(AWS.s.s3buckets.length === 1, "创建桶成功");
AWS.doCreateBucket();
ok(AWS.s.s3buckets.length === 1, "重名桶被拒（BucketAlreadyExists）");
ok(AWS.s.s3buckets[0].blockPublic === true, "新桶默认阻止公共访问");
AWS.toggleVersioning("wsc-bucket");
ok(AWS.s.s3buckets[0].versioning === true, "版本控制已开启");
AWS.togglePublic("wsc-bucket");
ok(AWS.s.s3buckets[0].blockPublic === false, "可取消阻止公共访问（可用于演示风险）");
AWS.togglePublic("wsc-bucket");
ok(AWS.s.s3buckets[0].blockPublic === true, "再次切回阻止");
AWS.addObject("wsc-bucket");
ok(AWS.s.s3objects.length === 1, "上传对象成功");
AWS.delBucket("wsc-bucket");
ok(AWS.s.s3buckets.length === 1, "非空桶不能删（BucketNotEmpty）");

/* IAM */
AWS.ui.form = { name: "deploy-bot", policy: "AmazonS3ReadOnlyAccess" };
AWS.doCreateUser();
ok(AWS.s.iamUsers.length === 1, "创建 IAM 用户");
AWS.doCreateUser();
ok(AWS.s.iamUsers.length === 1, "重名用户被拒");
ok(AWS.s.iamUsers[0].policies.includes("AmazonS3ReadOnlyAccess"), "策略已附加");
AWS.createAccessKey("deploy-bot");
ok(/^AKIA[0-9A-F]{16}$/.test(AWS.s.iamUsers[0].accessKey), "访问密钥格式正确", AWS.s.iamUsers[0].accessKey);
ok(/^arn:aws:iam::\d{12}:user\/deploy-bot$/.test(AWS.s.iamUsers[0].arn), "IAM ARN 无区域且有账号", AWS.s.iamUsers[0].arn);

/* CloudWatch */
AWS.ui.form = { name: "high-cpu", metric: "CPUUtilization", threshold: "abc" };
AWS.doCreateAlarm();
ok(AWS.s.alarms.length === 0, "非数字阈值被拒");
AWS.ui.form = { name: "high-cpu", metric: "CPUUtilization", threshold: "80", period: "300", evalN: "2", topic: AWS.s.snsTopics[0].arn };
AWS.doCreateAlarm();
ok(AWS.s.alarms.length === 1, "创建告警成功");
ok(AWS.s.alarms[0].ns === "AWS/EC2", "命名空间自动带出 AWS/EC2");
ok(!!AWS.s.alarms[0].topic, "告警绑定了 SNS");

/* CloudFormation */
AWS.page = "cfn";
AWS.ui.form = { tpl: "network", stackName: "net-stack" };
AWS._cfnText = undefined;
AWS.doValidateCfn();
ok(AWS._cfnErr === false && /校验通过/.test(AWS._cfnMsg), "network 模板校验通过", AWS._cfnMsg);
const parseN = AWS._cfnParse(AWS.CFN_TEMPLATES.network.yaml);
ok(parseN.resources.length === 5, "解析出 5 个资源", String(parseN.resources.length));
ok(parseN.resources.some(r => r.type === "AWS::EC2::VPC"), "识别出 VPC 类型");
const vpc0 = AWS.s.vpcs.length, sub0 = AWS.s.subnets.length, sg0 = AWS.s.sgs.length;
AWS.doCreateStack();
ok(AWS.s.stacks.length === 1, "堆栈已创建");
ok(AWS.s.stacks[0].status === "CREATE_COMPLETE", "状态 CREATE_COMPLETE");
ok(AWS.s.vpcs.length === vpc0 + 1, "堆栈真的建出了 VPC");
ok(AWS.s.subnets.length === sub0 + 2, "堆栈真的建出了 2 个子网", String(AWS.s.subnets.length - sub0));
ok(AWS.s.sgs.length === sg0 + 1, "堆栈真的建出了安全组");
AWS.doCreateStack();
ok(AWS.s.stacks.length === 1, "同名堆栈被拒");

AWS.ui.form = { tpl: "broken", stackName: "bad-stack" };
AWS._cfnText = undefined;
const parseB = AWS._cfnParse(AWS.CFN_TEMPLATES.broken.yaml);
ok(parseB.errors.length >= 2, "坏模板能报出多条错误", String(parseB.errors.length));
ok(parseB.errors.some(e => /缺少 VpcId/.test(e)), "报出 Subnet 缺 VpcId");
ok(parseB.errors.some(e => /不支持的类型/.test(e)), "报出不支持的类型");
AWS.doCreateStack();
ok(AWS.s.stacks.length === 1, "坏模板不会创建堆栈");

/* sec 场景做满 */
AWS.page = "s3";
const secJ = AWS.judgeList();
ok(secJ.every(x => x[1]), "sec 场景可 100%", JSON.stringify(secJ.filter(x => !x[1]).map(x => x[0])));
/* ---------- 15c. AWS CLI 沙盒 ---------- */
console.log("\n[15c] AWS CLI 沙盒");
AWS.load("vpc");
AWS.cliLines = [];
AWS.cliRun("aws sts get-caller-identity");
ok(AWS.cliLines.some(l => /arn:aws:iam::\d{12}:user\//.test(l.s || "")), "get-caller-identity 返回身份");
AWS.cliRun("aws help");
ok(AWS.cliLines.some(l => /支持的 aws 命令/.test(l.s || "")), "aws help 可用");
AWS.cliRun("ls -l");
ok(AWS.cliLines.some(l => /只能敲 aws 命令/.test(l.s || "")), "非 aws 命令被拦截");

/* CLI 与控制台共用状态 */
const v0 = AWS.s.vpcs.length;
AWS.cliRun("aws ec2 create-vpc --cidr-block 10.50.0.0/16");
ok(AWS.s.vpcs.length === v0 + 1, "CLI create-vpc 改了同一份状态", String(AWS.s.vpcs.length));
const vpcId = AWS.s.vpcs[AWS.s.vpcs.length - 1].id;
ok(/^vpc-0[0-9a-f]{16}$/.test(vpcId), "CLI 生成的 VPC ID 格式正确");
AWS.cliRun("aws ec2 describe-vpcs");
ok(AWS.cliLines.some(l => /10\.50\.0\.0\/16/.test(l.s || "")), "describe-vpcs 能列出刚建的");

/* 子网校验 */
const sn0 = AWS.s.subnets.length;
AWS.cliRun("aws ec2 create-subnet --vpc-id " + vpcId + " --cidr-block 192.168.9.0/24");
ok(AWS.s.subnets.length === sn0, "VPC 范围外 CIDR 被 CLI 拒绝");
AWS.cliRun("aws ec2 create-subnet --vpc-id " + vpcId + " --cidr-block 10.50.1.0/24 --availability-zone cn-northwest-1a");
ok(AWS.s.subnets.length === sn0 + 1, "CLI 建子网成功");
AWS.cliRun("aws ec2 create-subnet --vpc-id " + vpcId + " --cidr-block 10.50.2.0/24 --availability-zone cn-northwest-1b");
ok(AWS.s.subnets.length === sn0 + 2, "第二个子网跨 AZ 成功");

/* 网关 + 路由 */
AWS.cliRun("aws ec2 create-internet-gateway");
const igwId = AWS.s.igws[AWS.s.igws.length - 1].id;
AWS.cliRun("aws ec2 create-route-table --vpc-id " + vpcId);
const rtId = AWS.s.rts[AWS.s.rts.length - 1].id;
AWS.cliRun("aws ec2 create-route --route-table-id " + rtId + " --destination-cidr-block 0.0.0.0/0 --gateway-id " + igwId);
ok(AWS.s.rts.find(r => r.id === rtId).routes.length === 0, "网关未附加时拒绝加默认路由");
AWS.cliRun("aws ec2 attach-internet-gateway --internet-gateway-id " + igwId + " --vpc-id " + vpcId);
AWS.cliRun("aws ec2 create-route --route-table-id " + rtId + " --destination-cidr-block 0.0.0.0/0 --gateway-id " + igwId);
ok(AWS.s.rts.find(r => r.id === rtId).routes.length === 1, "附加后能加默认路由");

/* 安全组 + 实例 */
AWS.cliRun("aws ec2 create-security-group --group-name cli-sg --description cli --vpc-id " + vpcId);
const sgId = AWS.s.sgs[AWS.s.sgs.length - 1].id;
AWS.cliRun("aws ec2 authorize-security-group-ingress --group-id " + sgId + " --protocol tcp --port 80 --cidr 0.0.0.0/0");
ok(AWS.s.sgs.find(g => g.id === sgId).ingress.some(r => r.port === "80"), "CLI 放行 80 成功");
const sub1 = AWS.s.subnets.find(s => s.cidr === "10.50.1.0/24");
const i0 = AWS.s.instances.length;
AWS.cliRun("aws ec2 run-instances --image-id ami-0a1b2c3d4e5f60001 --instance-type t3.micro --subnet-id " + sub1.id);
ok(AWS.s.instances.length === i0, "没有安全组时拒绝创建实例");
AWS.cliRun("aws ec2 run-instances --image-id ami-0a1b2c3d4e5f60001 --instance-type t3.micro --subnet-id " + sub1.id + " --security-group-ids " + sgId);
ok(AWS.s.instances.length === i0 + 1, "带安全组时创建成功");
AWS.cliRun("aws ec2 describe-instances");
ok(AWS.cliLines.some(l => /INSTANCEID/.test(l.s || "")), "describe-instances 有表头");

/* ELB 校验 */
const sub2 = AWS.s.subnets.find(s => s.cidr === "10.50.2.0/24");
const lb0 = AWS.s.lbs.length;
AWS.cliRun("aws elbv2 create-load-balancer --name cli-alb --subnets " + sub1.id);
ok(AWS.s.lbs.length === lb0, "只给 1 个子网被拒");
AWS.cliRun("aws elbv2 create-load-balancer --name cli-alb --subnets " + sub1.id + "," + sub1.id + " --security-groups " + sgId);
ok(AWS.s.lbs.length === lb0, "两个同 AZ 子网被拒");
AWS.cliRun("aws elbv2 create-load-balancer --name cli-alb --subnets " + sub1.id + "," + sub2.id + " --security-groups " + sgId);
ok(AWS.s.lbs.length === lb0 + 1, "跨 AZ 创建成功");

/* S3 / IAM / CloudWatch 校验 */
AWS.cliRun("aws s3api create-bucket --bucket Bad_Bucket");
ok(!AWS.s.s3buckets.some(b => b.name === "Bad_Bucket"), "非法桶名被 CLI 拒绝");
AWS.cliRun("aws s3api create-bucket --bucket cli-bucket");
ok(AWS.s.s3buckets.some(b => b.name === "cli-bucket"), "CLI 建桶成功");
AWS.cliRun("aws iam create-user --user-name cli-user");
ok(AWS.s.iamUsers.some(u => u.name === "cli-user"), "CLI 建 IAM 用户成功");
AWS.cliRun("aws cloudwatch put-metric-alarm --alarm-name cli-alarm --threshold abc");
ok(!AWS.s.alarms.some(a => a.name === "cli-alarm"), "非数字阈值被拒");
AWS.cliRun("aws cloudwatch put-metric-alarm --alarm-name cli-alarm --metric-name CPUUtilization --threshold 80 --period 300");
ok(AWS.s.alarms.some(a => a.name === "cli-alarm"), "CLI 建告警成功");

/* ---------- 15d. WSOS 加权评分 ---------- */
console.log("\n[15d] WSOS 加权评分引擎");
AWS.load("ec2");
const wscores = AWS.wsosScore();
ok(wscores.rows.length === 8, "八模块齐全", String(wscores.rows.length));
ok(wscores.rows.reduce((a, r) => a + r.w, 0) === 100, "权重合计 100%", String(wscores.rows.reduce((a,r)=>a+r.w,0)));
ok(wscores.rows.every(r => r.score >= 0 && r.score <= 100), "每项得分在 0-100");
ok(wscores.total >= 0 && wscores.total <= 100, "加权总分在 0-100", String(wscores.total));
const weightMap = Object.fromEntries(wscores.rows.map(r => [r.name, r.w]));
ok(weightMap["问题解决与创新"] === 20 && weightMap["网络安全"] === 20, "问题解决/云安全各 20%");
ok(weightMap["沟通"] === 5, "沟通 5%");
// SSH 对全网开放应拉低安全分
const beforeSec = AWS.wsosScore().rows.find(r => r.name === "网络安全").score;
AWS.s.sgs.forEach(g => { g.ingress = g.ingress.filter(r => !(r.port === "22" && r.src === "0.0.0.0/0")); });
const afterSec = AWS.wsosScore().rows.find(r => r.name === "网络安全").score;
ok(afterSec > beforeSec, "收窄 SSH 来源后安全分提高", beforeSec + " → " + afterSec);

/* ---------- 15e. 综合运维场景 ---------- */
console.log("\n[15e] 综合运维故障沙盒");
AWS.load("ops");
const opsJ = AWS.judgeList();
ok(opsJ.length === 8, "八项检查", String(opsJ.length));
ok(opsJ.filter(x => x[1]).length < opsJ.length, "初始有故障未通过", opsJ.filter(x=>x[1]).length + "/" + opsJ.length);
const pubRt = AWS.s.rts.find(r => r.name === "public-rt");
const privRt = AWS.s.rts.find(r => r.name === "private-rt");
const webSg = AWS.s.sgs.find(g => g.name === "web-sg");
ok(pubRt && pubRt.routes.length === 0, "故障① 公有路由表无默认路由");
ok(privRt && privRt.assoc.length === 0, "故障② 私有路由表未关联");
ok(webSg.ingress.some(r => r.port === "22" && r.src === "0.0.0.0/0"), "故障③ SSH 对全网开放");
ok(AWS.s.asgs[0].des === 1, "故障④ ASG 期望容量 1");
ok(AWS.s.instances.some(i => i.type === "m5.large"), "故障④ 存在超配实例");
ok(AWS.s.alarms.length === 0, "故障⑤ 没有告警");
ok(AWS.s.s3buckets.some(b => !b.blockPublic), "故障⑤ 桶未阻止公共访问");
// 修
const igwOps = AWS.s.igws[0];
pubRt.routes.push({ dest:"0.0.0.0/0", target: igwOps.id, type:"igw" });
privRt.assoc.push(AWS.s.subnets.find(s => !s.autoPublicIp).id);
webSg.ingress = webSg.ingress.filter(r => r.port !== "22");
webSg.ingress.push({ type:"SSH", proto:"TCP", port:"22", src:"10.30.0.0/16" });
webSg.ingress.push({ type:"HTTP", proto:"TCP", port:"80", src:"0.0.0.0/0" });
AWS.s.asgs[0].des = 2;
AWS.s.instances.forEach(i => { if (i.type === "m5.large") i.type = "t3.micro"; });
AWS.s.alarms.push({ name:"ops-cpu", metric:"CPUUtilization", ns:"AWS/EC2", op:">", threshold:"80", period:"300", evalN:"2", topic:"" });
AWS.s.s3buckets.forEach(b => b.blockPublic = true);
const opsJ2 = AWS.judgeList();
ok(opsJ2.every(x => x[1]), "五处故障修完后全部通过", JSON.stringify(opsJ2.filter(x=>!x[1]).map(x=>x[0])));
AWS.load("vpc");
/* ---------- 15f. 限时模拟考 ---------- */
console.log("\n[15f] 限时模拟考");
ok(EXAM.MODS.length === 3, "三个模块", String(EXAM.MODS.length));
ok(EXAM.MODS.reduce((a, m) => a + m.weight, 0) === 100, "模块权重合计 100", String(EXAM.MODS.reduce((a,m)=>a+m.weight,0)));
ok(EXAM.MODS.reduce((a, m) => a + m.minutes, 0) === 110, "总时长 110 分钟", String(EXAM.MODS.reduce((a,m)=>a+m.minutes,0)));

EXAM.start();
ok(EXAM.state.running === true, "考试已开始");
ok(EXAM.state.idx === 0, "从模块一开始");
ok(AWS.scen === "vpc", "模块一对应 vpc 场景", AWS.scen);
ok(EXAM.state.left === 40 * 60, "倒计时初始 2400 秒", String(EXAM.state.left));

// 模块一：把 VPC 建全再交卷
AWS.ui.form = { mode:"vpcandmore", cidr:"10.0.0.0/16", name:"exam-vpc", azN:2, pubN:2, priN:2, nat:"none" };
AWS.doCreateVpc();
const m1 = AWS.judgeList().filter(x => x[1]).length;
ok(m1 === AWS.judgeList().length, "模块一可做满", m1 + "/" + AWS.judgeList().length);
EXAM.submitModule(false);
ok(EXAM.state.results.length === 1, "模块一已记录");
ok(EXAM.state.results[0].score === 100, "模块一满分", String(EXAM.state.results[0].score));
ok(EXAM.state.idx === 1, "自动进入模块二");
ok(AWS.scen === "elb", "模块二对应 elb 场景", AWS.scen);

// 模块二：建目标组 + ALB + ASG + RDS
AWS.ui.form = { name:"exam-alb", scheme:"internet-facing", vpc: AWS.s.vpcs[0].id, sg: AWS.s.sgs[0].id, port:"80", tg:"exam-tg", hc:"/" };
vals["#lb_subs__sel"] = [{ value: AWS.s.subnets[0].id }, { value: AWS.s.subnets[1].id }];
AWS.doCreateLb();
AWS.ui.form = { name:"exam-asg", lt:"lt", type:"t3.micro", tg: AWS.s.tgs[0].id, min:"1", des:"2", max:"4" };
vals["#asg_min"]="1"; vals["#asg_des"]="2"; vals["#asg_max"]="4";
AWS.doCreateAsg();
AWS.ui.form = { ident:"examdb", engine:"MySQL 8.0", cls:"db.t3.micro", sg: AWS.s.sgs[0].id, pub:"0" };
vals["#db_subs__sel"] = [{ value: AWS.s.subnets[0].id }, { value: AWS.s.subnets[1].id }];
AWS.doCreateDb();
const m2 = AWS.judgeList().filter(x => x[1]).length;
ok(m2 === AWS.judgeList().length, "模块二可做满", m2 + "/" + AWS.judgeList().length);
EXAM.submitModule(false);
ok(EXAM.state.results.length === 2, "模块二已记录");
ok(AWS.scen === "ops", "模块三对应 ops 场景", AWS.scen);
ok(EXAM.state.idx === 2, "已进入模块三");

// 模块三：修五处故障
const pubRtE = AWS.s.rts.find(r => r.name === "public-rt");
const privRtE = AWS.s.rts.find(r => r.name === "private-rt");
pubRtE.routes.push({ dest:"0.0.0.0/0", target: AWS.s.igws[0].id, type:"igw" });
privRtE.assoc.push(AWS.s.subnets.find(s => !s.autoPublicIp).id);
const webSgE = AWS.s.sgs.find(g => g.name === "web-sg");
webSgE.ingress = webSgE.ingress.filter(r => r.port !== "22");
webSgE.ingress.push({ type:"SSH", proto:"TCP", port:"22", src:"10.30.0.0/16" });
webSgE.ingress.push({ type:"HTTP", proto:"TCP", port:"80", src:"0.0.0.0/0" });
AWS.s.asgs[0].des = 2;
AWS.s.instances.forEach(i => { if (i.type === "m5.large") i.type = "t3.micro"; });
AWS.s.alarms.push({ name:"exam-cpu", metric:"CPUUtilization", ns:"AWS/EC2", op:">", threshold:"80", period:"300", evalN:"2", topic:"" });
AWS.s.s3buckets.forEach(b => b.blockPublic = true);
EXAM.submitModule(false);
ok(EXAM.state.running === false, "交完三模块后考试结束");
ok(EXAM.state.results.length === 3, "三个模块都有记录", String(EXAM.state.results.length));
ok(typeof EXAM.state.total === "number" && EXAM.state.total >= 0 && EXAM.state.total <= 100, "总分在 0-100", String(EXAM.state.total));
ok(EXAM.state.total === 100, "三模块满分则总分 100", String(EXAM.state.total));
ok(Array.isArray(EXAM.state.wsos) && EXAM.state.wsos.length === 8, "成绩单含 8 项 WSOS");
ok(EXAM.timer === null, "结束后定时器已清理");

// 历史成绩持久化
ok(Array.isArray(store.data.exams) && store.data.exams.length >= 1, "历史成绩已写入");
const lastExam = store.data.exams[store.data.exams.length - 1];
ok(lastExam.total === 100 && lastExam.modules.length === 3, "历史记录内容正确", JSON.stringify(lastExam));
const raw = localStorage.getItem("wsc-cloud-lab-v1") || "";
ok(raw.includes("exams"), "localStorage 里确有 exams 字段");

// 超时自动交卷
EXAM.start();
EXAM.state.left = 1;
EXAM.submitModule(true);
ok(EXAM.state.results.length === 1 && EXAM.state.results[0].auto === true, "标记为超时自动交卷");
EXAM.stopTimer();
EXAM.reset();
EXAM.render();
/* ---------- 15g. 学习地图与视频 ---------- */
console.log("\n[15g] 学习地图与视频教程");
ok(MAP.AREAS.length === 8, "八个知识域", String(MAP.AREAS.length));
ok(MAP.total() >= 50, "节点数 >= 50", String(MAP.total()));
ok(MAP.AREAS.every(a => a.items.every(i => i.t && i.d && typeof i.p === "number")), "每个节点都有标题/说明/优先级");
ok(MAP.AREAS.every(a => a.items.every(i => i.p >= 0 && i.p <= 2)), "优先级只有 P0/P1/P2");
ok(MAP.AREAS.every(a => a.items.every(i => !i.j || ["aws","linux","k8s","knowledge","exam","map"].includes(i.j[0]))), "跳转目标合法");
const p0 = MAP.AREAS.reduce((s,a) => s + a.items.filter(i => i.p === 0).length, 0);
ok(p0 >= 20, "P0 考试必会节点数 >= 20", String(p0));
ok(MAP.total() - p0 >= 20, "P1/P2 也有足够覆盖", String(MAP.total() - p0));

/* 勾选持久化 */
ok(MAP.done() === 0, "初始进度为 0", String(MAP.done()));
MAP.toggle("concept", 0);
ok(MAP.done() === 1 && MAP.isDone("concept", 0), "勾选生效");
MAP.toggle("concept", 0);
ok(MAP.done() === 0, "再点取消勾选");
MAP.toggle("network", 1);
ok((store.data.mapdone || []).includes("network:1"), "进度写入 store");
MAP.clearDone();
ok(MAP.done() === 0, "清空进度生效");

ok(VIDEO.CLIPS.length === 11, "11 段视频", String(VIDEO.CLIPS.length));
ok(VIDEO.CLIPS.every(c => /^\d{2}$/.test(c.n) && c.t && c.sec), "视频条目齐全");
ok(VIDEO.CLIPS.every(c => ["home","knowledge","aws","linux","k8s","exam"].includes(c.sec)), "视频跳转目标合法");

/* ---------- 16. K8s ---------- */
console.log("\n[16] Kubernetes 模拟器");
K8S.reset("crash");
ok(K8S.pods.length === 2 && K8S.pods.every(p => p.status === "CrashLoopBackOff"), "两个 Pod 都崩");
K8S.reset("svc");
K8S.exec("kubectl get pods");
K8S.exec("kubectl get svc");
K8S.exec("kubectl get endpoints");
ok(K8S.judge().every(x => x[1]), "svc 场景可达成",
   JSON.stringify(K8S.judge().filter(x=>!x[1]).map(x=>x[0])));
K8S.reset("scale");
K8S.exec("kubectl get pods");
K8S.exec("kubectl scale deployment/frontend --replicas=4");
K8S.exec("kubectl get pods");
ok(K8S.pods.length === 4, "扩到 4 个 Pod", "实际 " + K8S.pods.length);
ok(K8S.judge().every(x => x[1]), "scale 场景可达成");

/* ---------- 17. uid 唯一性 ---------- */
console.log("\n[17] 资源 ID 唯一性");
const ids = new Set();
for (let i = 0; i < 50; i++) ids.add(api.uid("vpc"));
ok(ids.size === 50, "50 个 ID 不重复", "唯一 " + ids.size);

console.log("\n================ " + total + " 项断言，" + (fails === 0 ? "全部通过" : fails + " 项失败") + " ================");
process.exit(fails === 0 ? 0 : 1);
