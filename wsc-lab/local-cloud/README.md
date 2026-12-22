# 本地云实验台 · 使用说明

一台机器、不花一分钱、不需要 AWS 账号，练云计算的环境架设与运维。

---

## 一、已经在跑的东西

| 服务 | 本地地址 | 干什么用 | 状态 |
|---|---|---|---|
| 控制台训练器 | 双击桌面「【云计算备赛】从这里开始.html」 | 练 AWS 控制台的操作路径与顺序 | 运行中 |
| LocalStack | http://127.0.0.1:4566 | AWS API 模拟（S3/SQS/DynamoDB/Lambda/IAM） | 健康 |
| MySQL 8 | 127.0.0.1:3306 | 数据库，root / root123，库 test | 运行中 |
| Redis 7 | 127.0.0.1:6379 | 缓存，练持久化与缓存策略 | 运行中 |
| Prometheus | http://127.0.0.1:9090 | 指标采集 | 运行中 |
| Grafana | http://127.0.0.1:3001 | 看板与告警，admin / admin | 运行中 |

Grafana 用 3001 是因为你机器上 3000 被别的程序占了。

---

## 二、日常操作

```powershell
cd D:\Desktop\我的文件\01_云计算\wsc-cloud-lab\local-cloud

docker compose ps                 # 看状态
docker compose up -d              # 全起
docker compose stop               # 全停（不删数据）
docker compose down               # 删容器（数据卷保留在 ./data）
docker logs lc-localstack --tail 50
```

---

## 三、用 aws cli 打 LocalStack

每次开新终端先设这两行，否则 cli 会去找真实的 AWS。

```powershell
$env:AWS_ACCESS_KEY_ID='test'
$env:AWS_SECRET_ACCESS_KEY='test'
$env:AWS_DEFAULT_REGION='us-east-1'
$ep='http://127.0.0.1:4566'
```

常用命令（已实测可用）

```powershell
# S3
aws --endpoint-url $ep s3 mb s3://lab-logs
aws --endpoint-url $ep s3 cp .\a.txt s3://lab-logs/a.txt
aws --endpoint-url $ep s3 ls s3://lab-logs

# DynamoDB
aws --endpoint-url $ep dynamodb create-table --table-name Test `
  --attribute-definitions AttributeName=id,AttributeType=S `
  --key-schema AttributeName=id,KeyType=HASH --billing-mode PAY_PER_REQUEST
aws --endpoint-url $ep dynamodb list-tables

# SQS
aws --endpoint-url $ep sqs create-queue --queue-name jobs
aws --endpoint-url $ep sqs list-queues

# IAM
aws --endpoint-url $ep iam create-user --user-name trainee
aws --endpoint-url $ep iam list-users
```

---

## 四、五个练习，按顺序做

三个已经写成脚本，直接跑就能看到结果；另外两个要自己动手。

### 练习 1 · 对象存储与权限（30 分钟）

建桶 → 传文件 → 生成预签名 URL → 设桶策略只允许某个前缀公开读。

验收：用浏览器打开预签名 URL 能下载，另一条路径返回 403。

### 练习 2 · SQS + Lambda 解耦（1 小时）

建队列 → 写一个 Lambda 消费消息 → 用 cli 发 10 条消息 → 看日志。

验收：`aws logs` 能看到 10 条处理记录，队列积压归零。

这道题对应架构里的"削峰解耦"，比赛和面试都爱问。

### 练习 3 · MySQL 主从复制（2 小时）

起两台 MySQL 容器 → 配 server-id 和 binlog → 建立主从 → 主库写入，从库读到。

验收：`SHOW SLAVE STATUS` 的 `Seconds_Behind_Master` 为 0，从库能查到主库新写的数据。

这一条是"高可用"的地基，会了它才理解 RDS 多可用区在做什么。

### 练习 4 · Nginx 反向代理 + 双后端（1 小时）

起两个 web 容器，内容不同 → Nginx 反代 → 轮询 → 停掉一个看故障转移。

验收：刷新交替出现两台内容；停一台后自动只走存活的那台。

### 练习 5 · 监控与告警（2 小时）

Prometheus 抓指标 → Grafana 建看板 → 设置阈值告警 → 用压测把 CPU 打满 → 观察告警触发。

验收：能解释告警从采集到触发的链路，以及为什么阈值不能设太敏感。

---

## 五、脚本与故障注入

```powershell
cd D:\Desktop\我的文件\01_云计算\wsc-cloud-lab\local-cloud

# 环境体检，19 项全过才算正常
powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1

# Lab 1：对象存储、预签名 URL
powershell -ExecutionPolicy Bypass -File .\scripts\lab1-s3.ps1

# Lab 2：队列、可见性超时、为什么必须幂等
powershell -ExecutionPolicy Bypass -File .\scripts\lab2-sqs.ps1

# Lab 3：轮询 + 停掉一台看故障转移
powershell -ExecutionPolicy Bypass -File .\scripts\lab3-failover.ps1

# 故障注入：随机给你一个坏掉的环境，限时 15 分钟盲修
powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1 -List   # 看有哪些
powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1 -Fix    # 全部恢复
```

**故障答案在 `scripts\fault-answers.md`，先写完自己的四行日记再翻。**

---

## 六、这套环境练不到什么

老实说清楚，免得你以为练完就能比赛。

| 练不到 | 为什么 | 怎么补 |
|---|---|---|
| EC2 / VPC / ELB / ASG 的真实创建 | LocalStack 社区版不提供 EC2 与 VPC | 用控制台训练器练路径，比赛前用真账号练速度 |
| 真实计费与成本优化 | 本地不产生费用 | 只能真环境体会；先用 AWS 定价计算器估算 |
| 多可用区的物理隔离与延迟 | 单机没有真 AZ | 用两个容器模拟，理解逻辑即可 |
| 托管服务的黑盒行为（RDS 自动备份、ASG 健康替换） | 没有托管层 | 手工实现一遍等价逻辑，反而理解更深 |
| 控制台的点选速度 | 训练器只练顺序不练速度 | 真账号练 20 小时以上 |

**一句话**：本地练"原理和手艺"，真环境练"速度和界面"。两边都要。

---

## 六、控制台训练器怎么用

双击桌面的「【云计算备赛】从这里开始.html」

三条流程，对应比赛里 60 分的三条路径：

1. 创建 VPC 与网络（10 步）
2. 启动 EC2 实例（8 步）
3. 配置 Auto Scaling（8 步）

规则：点对进下一步，点错扣 5 分，拿不准点"显示提示"（也扣 2 分）。做完看用时和得分，80 分以下重做。

**它的定位是"背路径"，不是"替代真环境"。**真控制台的字段更多、层级更深，但关键的那几个按钮位置和顺序，这里练完就不会点错。

---

## 八、目录结构

```
local-cloud/
├── index.html              门户（环境入口 + 今日训练打勾）
├── docker-compose.yml      服务编排
├── prometheus.yml          采集配置
├── nginx/default.conf      反向代理与负载均衡
├── web1/ web2/             两台后端页面
├── data/                   各服务持久化数据
├── console-trainer/
│   └── index.html          控制台训练器（四条流程）
├── scripts/
│   ├── verify.ps1          一键体检
│   ├── lab1-s3.ps1         S3 练习
│   ├── lab2-sqs.ps1        队列练习
│   ├── lab3-failover.ps1   负载均衡练习
│   ├── inject-fault.ps1    故障注入
│   └── fault-answers.md    故障答案（别提前看）
└── README.md               本文件
```

## 九、踩过的坑（改配置时别踩回去）

| 坑 | 现象 | 解法 |
|---|---|---|
| LocalStack `latest` 要授权令牌 | 启动即退出，退出码 55 | 用 `localstack/localstack:3.8` |
| Nginx upstream 少了 `zone` | 多核下永远打第一台，不轮询 | `upstream` 里加 `zone backend 64k;` |
| 容器 IP 变了而 Nginx 没重启 | 后端明明活着，Nginx 报 upstream timed out | 后端重启后 `docker restart lc-nginx` |
| PowerShell 读 UTF-8 脚本乱码 | 中文全乱、语法报错 | .ps1 存成 UTF-8 **带 BOM** |