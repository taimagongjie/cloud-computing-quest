# AWS 考场速查卡（一页纸 · 进考场前背熟）

> 适用：第三届山东省职业技能大赛 · 云计算（AWS / GameDay，6 小时，8:30–14:30）
> 100 分 = **面板 60（排名分）+ 架构 40（绝对分）**；中位名次 = 30 分。
> 配套：`70_一天速通精通·定制作战书.md`（完整版）、`67_一天通杀·五站照抄版.md`（命令块）。

---

## 〇、三条铁律

1. **每建一个资源，立刻打 `Name` 标签。** 没名字 = 没做。
2. **每完成一题，立刻自验**：curl / 控制台状态 / `describe`，对了再往下。
3. **卡住超过 8 分钟就跳过**，记纸上回头再来；别在一道题上死磕。

---

## 一、考场 6 小时脚本

| 时间 | 干什么 | 完工标志 |
|---|---|---|
| 8:30–8:45 | 通读全卷，纸上画拓扑、定 CIDR，三档标记 | 图 + 网段 |
| 8:45–9:30 | VPC / 4 子网跨 2 AZ / IGW / NAT / 路由 / SG | 公有子网能出网 |
| 9:30–10:15 | EC2、传 Server + 配置、起服务、开机自启 | `curl` 200 |
| 10:15–10:45 | RDS 建库建表、放通 3306、Server 连上 | `RdsKillsTest` 存在 |
| 10:45–11:20 | ALB + 目标组 + 健康检查 | 目标组 healthy |
| 11:20–11:40 | EFS 挂日志 | 两机同一日志 |
| 11:40–12:10 | 午餐（脑子过排障树） | — |
| 12:10–12:50 | 启动模板 + ASG 跨 2 子网 + 伸缩策略 + 压测 | CPU 高→机器变多 |
| 12:50–13:40 | 排障：逐条修、逐条复测 | 每条 PASS |
| **13:40–14:10** | **停手做架构分：标签普查 + 拓扑图 + 三行说明** | 清单打勾 |
| 14:10–14:30 | 全链路复验、退出登录、**不关机** | 页面能开 |

---

## 二、通用骨架（背这 8 行，换题只改参数）

| 层 | 建什么 | 换题只改 |
|---|---|---|
| 网络 | 1 个 VPC `10.0.0.0/16` | 网段 |
| 子网 | 公有 ×2 + 私有 ×2，跨 2 AZ | 不变 |
| 出口 | IGW + 公有路由 `0.0.0.0/0` | 不变 |
| 入口 | ALB 挂公有子网，80 转发 | 端口 |
| 计算 | 启动模板 + ASG 跨 2 子网 | min/max、阈值 |
| 数据 | RDS MySQL 放私有子网 | 引擎、库名 |
| 共享 | EFS 挂日志目录 | 挂载点 |
| 交付 | 全资源 Name 标签 + 拓扑图 + 三行说明 | 项目名 |

---

## 三、五站命令骨架（练习场用；考场点控制台）

### 1 VPC
```powershell
aws ec2 create-vpc --cidr-block 10.10.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]'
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
aws ec2 authorize-security-group-ingress --group-id <SG> --protocol tcp --port 443 --cidr 0.0.0.0/0
```

### 2 EC2
```powershell
aws ec2 create-key-pair --key-name app-key --query 'KeyMaterial' --output text > app-key.pem
aws ec2 run-instances --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key `
  --security-group-ids <SG> --subnet-id <PUB1> --user-data "fileb://./userdata-web.sh" `
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=app-web-1}]'
# 第二台换 PUB2，标签 app-web-2
```

### 3 S3 + EFS
```powershell
aws s3 mb s3://app-data
aws s3api put-bucket-versioning --bucket app-data --versioning-configuration Status=Enabled
aws s3api put-bucket-tagging --bucket app-data --tagging 'TagSet=[{Key=Name,Value=app-data},{Key=Env,Value=lab}]'
aws efs create-file-system --creation-token app-efs --tags '[{"Key":"Name","Value":"app-efs"},{"Key":"Env","Value":"lab"}]'
aws efs create-mount-target --file-system-id <FS> --subnet-id <PRIV1> --security-groups <SG>
```

### 4 ELB + ASG
```powershell
aws elbv2 create-target-group --name app-tg-web --protocol HTTP --port 80 --vpc-id <VPC> --health-check-path /
aws elbv2 register-targets --target-group-arn <TG> --targets "Id=<I1>,Port=80" "Id=<I2>,Port=80"
aws elbv2 create-load-balancer --name app-alb --scheme internet-facing --type application --subnets <PUB1> <PUB2> --security-groups <SG>
aws elbv2 create-listener --load-balancer-arn <ALB> --protocol HTTP --port 80 --default-actions "Type=forward,TargetGroupArn=<TG>"
aws autoscaling create-launch-configuration --launch-configuration-name app-lc-web --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key --security-groups <SG>
aws autoscaling create-auto-scaling-group --auto-scaling-group-name app-asg-web --launch-configuration-name app-lc-web --min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier "<PUB1>,<PUB2>" --target-group-arns <TG>
```
> 考场控制台用**启动模板**，不是启动配置；参数一样。ASG 必须选**两个子网**。

### 5 RDS
```powershell
aws rds create-db-instance --db-instance-identifier app-db --engine mysql --db-instance-class db.t3.micro `
  --allocated-storage 20 --master-username admin --master-user-password 'LabPassw0rd!' `
  --tags '[{"Key":"Name","Value":"app-db"},{"Key":"Env","Value":"lab"}]'
```
```sql
create database test;
use test;
create table RdsKillsTest(id varchar(255), value varchar(255));
```

---

## 四、架构分 40 检查单（做完逐条打勾）

- [ ] VPC 跨 2 AZ，公有/私有子网各 2，CIDR 不重叠
- [ ] IGW 已附加，公有路由 `0.0.0.0/0`，子网关联正确
- [ ] 私有子网按题意 NAT 或隔离
- [ ] SG 最小权限：80/443 公开，SSH 仅管理网段，3306 仅应用 SG
- [ ] **所有资源 Name 标签**，命名统一 `<项目>-<类型>-<序号>`
- [ ] EC2 跨 2 AZ，User Data 自动化，密钥可用
- [ ] Server 二进制 + 配置部署，systemd 开机自启
- [ ] ALB 挂 2 公有子网，监听 80，目标组 healthy
- [ ] ASG 跨 2 子网，2/4/2，挂目标组，有伸缩策略
- [ ] RDS MySQL 私有子网，`test.RdsKillsTest` 建出来
- [ ] EFS 挂日志，多机共享
- [ ] CloudWatch 告警（CPU / 状态检查）
- [ ] **拓扑图 + 三行说明**
- [ ] 压测记录（200/503、扩容前后）
- [ ] 清理临时资源，保留题目要求
- [ ] 退出登录，不关机

**三行说明：**
```text
用了什么：VPC(2AZ/4子网)+ALB+ASG(2-4)+EC2(Server)+RDS(MySQL)+EFS(日志)
为什么：ELB 分摊 5 并发，ASG 按 CPU 扩容，RDS 托管数据，EFS 集中日志，双 AZ 防单点
怎么验证：ALB 200；ab -n 200 -c 20 看 503→扩容→200；RDS 有表；两机同日志
```

---

## 五、六条排障树（按顺序打，别乱猜）

1. **访问不了** → SG 放通了吗 → 路由对吗 → 实例有公网 IP 吗
2. **502/504** → 后端服务活着吗（`systemctl status`）→ 端口对吗 → TG 端口对吗
3. **一直 unhealthy** → 健康检查路径对吗 → 返回码 200 吗 → SG 允许 ELB 吗
4. **连不上库** → RDS 在私有子网吗 → 3306 放通给谁 → 账号/库名对吗
5. **压测全 503** → Server 只扛 5 并发是**正常**的 → 要 ASG 扩容 + ELB 分摊
6. **日志看不到** → EFS 挂载点对吗 → 权限对吗 → 多机挂的是同一文件系统吗

**加餐 4 条：**
- 私有子网装不了包 → 没 NAT / NAT 路由缺失
- ASG 扩不起来 → 启动模板 AMI/子网错 / 配额不足
- 能 ping 通但网页打不开 → NACL 拦了高位端口
- S3 403 → 桶策略错 / Block Public Access 开着

---

## 六、最后 10 分钟检查

- [ ] 所有资源都有 `Name` 标签（VPC/子网/IGW/RT/SG/EC2/ALB/TG/ASG/RDS/EFS/S3）
- [ ] 拓扑图 + 三行说明已保存/提交
- [ ] ALB 域名能打开，目标组 healthy
- [ ] RDS 里 `show tables;` 能看到 `RdsKillsTest`
- [ ] 两台 EC2 能看到同一份日志
- [ ] 退出云平台登录，**不关机、不拆线**

---

## 七、别踩的红线

- 只带抽签单、身份证、笔；U 盘/手机/手环/相机一律不带。
- 不用聊天工具、不发论坛求助、**不用任何 AI（含 ChatGPT）**。
- 赛场软件只有：Chrome（Firefox 备用）、WinSCP、Notepad++、PuTTY/Xshell、puTTYGen。别练替代品。
- 结束信号后立即停手；设备保持运行，评分要看状态。
