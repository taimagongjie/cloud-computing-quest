# 零基础备赛计划：第三届山东省职业技能大赛「云计算项目」GitHub 深度研究报告

> 研究依据：
> 1. 官方文件《第三届山东省职业技能大赛技术工作文件-云计算项目.pdf》（24 页）
> 2. GitHub 公开仓库检索与逐个 README 验证（API 限流后改用网页检索与直读 README）
> 3. 目标：把零基础选手从「不知道考什么」带到「能按评分表逐项拿分」

---

## 一、赛项画像（先看懂考什么）

| 项目 | 内容 |
|---|---|
| 赛项 | 单人赛，选手须为 2003-01-01 后出生 |
| 平台 | GameDay 平台（ AWS 公有云实操 ） |
| 时长 | 6 小时（8:30–14:30，午餐 11:40–12:10 含在内） |
| 题型 | 1 个模块，四大任务：网络资源划分 → 服务功能搭建 → 集群自动伸缩 → 故障排除 |
| 评分 | 百分制 = GameDay 平台自动评分 60 分 + 架构评分 40 分 |
| 自动分折算 | 第 1 名 60 分，最后 1 名 0 分，中位名次 30 分，区间内线性折算 |
| 架构分 | ≥3 名裁判独立打分取平均，按子项权重给分（0 分=未达行业标准，1 分=达标） |
| 环境 | 赛场提供 PC/显示器；软件：Chrome/Firefox、WinSCP、Notepad++、PuTTY/Xshell、puTTYGen |
| 纪律 | 禁止携带手机/U 盘/任何存储；禁止聊天工具求助；**禁止使用 AI（含生成式大模型）辅助比赛** |

### 1.1 样题任务原文要点（附件 1）

- 场景：A 公司要把本地服务迁移到 AWS，要求快速部署基础设施并完善架构，实现高可用。
- 任务：
  1. 按要求创建 VPC，要求高可用、可扩展；
  2. 用 PuTTY/Xshell 连接云上服务器，把 **Server 可执行二进制 + 配置文件**部署到 EC2；
  3. 部署 **ELB（负载均衡）+ Auto Scaling（自动伸缩）**。
- 技术细节（**关键得分点**）：
  - Server 最多同时处理 **5 个 HTTP 请求**，正常返回 **200**；超过 5 个进入排队队列，队列积压超限时返回 **503**。
  - **MySQL 可去重请求、提高响应时间；请求命中数据库可获得额外得分** → 必须部署 RDS(MySQL) 并让 Server 连上它。
  - 可用 **EFS 集中式文件系统管理 log** → 架构分加分项。
- 数据库初始化 SQL（必背）：

```sql
create database test;
use test;
create table RdsKillsTest(id varchar(255),value varchar(255));
```

- 架构评分表样例（**按这个反向设计作业**）：
  - VPC 至少双可用区：2 分
  - EC2 实例全部创建标签（tag）：1 分
  - 创建并使用负载均衡器：2 分
  - 自动扩缩组使用至少双可用区：2 分
  - 创建 RDS 数据库：2 分

### 1.2 能力权重（决定训练时间分配）

| 能力域 | 权重 | 对应备考重点 |
|---|---|---|
| 工作组织及管理 | 10% | 部署模型、迁移计划、高可用/可扩展/安全设计 |
| 通讯与人机沟通 | 10% | 记录需求、把业务需求映射为云方案（架构分描述题） |
| 解决问题、发明与创造力 | **20%** | 计算/存储/网络/数据库选型，自动化脚本与模板 |
| **安全** | **20%** | IAM、身份验证、审计、网络隔离、责任共担 |
| **可靠性、可扩展性和灵活性** | **20%** | 多 AZ、ASG、ELB、灾难恢复、监控指标 |
| 性能和优化 | 10% | 缓存、EFS、微服务、数据库选型、成本优化 |
| 操作事项 | 10% | CloudWatch 监控、告警、集中指标、持续测试故障 |

**结论：真正决定名次的是「安全 + 可靠性/可扩展 + 解决问题」三块（合计 60%），且都用实操体现。**

---

## 二、GitHub 资源地图（按用途分级）

### ⭐⭐⭐⭐⭐ 核心必用

**1. taimagongjie/cloud-computing-mastery — 云计算全栈学习库（中文，专为技能大赛）**
- 地址：https://github.com/taimagongjie/cloud-computing-mastery
- 在线版：https://taimagongjie.github.io/cloud-computing-mastery/
- 为什么是第一资源：它就是「从零基础到技能大赛」的完整体系，中文、离线可读，且目录与本赛项高度对齐：
  - `01-零基础入门`：人话版云计算概念、7 天入门
  - `02-全领域课程`：60+ 篇系统教程（AWS 环境、核心技术、自动化、安全、运维、竞赛专题）
  - `03-实战实验室`：**本地 AWS 模拟实验（VPC / EC2 / S3 / ELB / RDS 任务书 + 自动评分脚本 + 参考解法）**
  - `04-实验训练器`：**离线云控制台仿真训练器（VPC / EC2 / 弹性伸缩 / 负载均衡 四条流程，自动判分）** ← 零基础最该先玩这个
  - `05-题库与模拟考`：226 道理论题（带错题本）、PVE 模拟考场、**公开赛题归档（世赛/省赛/国赛规程）**
  - `07-备赛与进阶`、`08-赛事情报与资源`、`09-全网资源整合`
- 用法：先打开在线版 `04-实验训练器/console-trainer/index.html` 走一遍四条流程，再按 `学习路线.md` 五阶段推进。

### ⭐⭐⭐⭐ 强相关（世界技能大赛云计算真题/模板）

**2. mariepeachycheeks/Terraform**
- https://github.com/mariepeachycheeks/Terraform
- WorldSkills Cloud Computing Day 1 & Day 2 的 Terraform 项目，技术栈与本赛项几乎一一对应：
  - 自定义 VPC（公有/私有子网）、EC2 Auto Scaling Groups、Application Load Balancer
  - Aurora Serverless (MySQL) → 对应本赛项的 RDS(MySQL)
  - 通过 VPC Endpoint 安全访问 S3、IAM 用户/角色/策略、CloudWatch 日志监控
  - 遵循 AWS Well-Architected Framework（安全、可扩展、成本效率）
- 用法：作为「标准答案架构」模板学习，把它的 VPC/ASG/ALB/RDS 配置抄到自己的练习账号里跑通。

**3. ninejuan/2025_day1_gyeongbuk（及 gyeonggi / gwangju）**
- https://github.com/ninejuan/2025_day1_gyeongbuk
- 2025 韩国世赛选拔赛 Cloud Computing Day1 的 Terraform 实现，README 是一份**完整的赛前/赛后检查清单**：
  - VPC Endpoint 数量核对、EKS 私有模式、Bastion 工具链（argocli/gh/awscli）
  - ALB Ingress Controller、Helm 打包推送 S3、ArgoCD 部署
  - **判分前检查清单**：VPC Endpoint 数量、集群是否 private、ELB 配置、日志 index-pattern、Container Insights
- 用法：学会「按评分表逐项自检」的赛制思维——这正是架构分 40 分的拿分方式。

**4. susumutomita/TenkaCloud**
- https://github.com/susumutomita/TenkaCloud
- 开源的云上实操竞赛平台（GameDay 式对战 + CTF 式 flag），可本地跑（无需 AWS 账号）也可部署到 AWS。
- 用途：**自建模拟赛场**。自带 Simulator、题目目录 TenkaCloudChallenge、MCP 接口。适合教练/自己组织限时 6 小时模拟赛。
- 注意：本地模式需要 Bun 1.4.4、Docker、Make；官方 AWS 实操题需要独立的 competitor 账号。

### ⭐⭐⭐ 辅助与拓展

| 仓库 | 地址 | 价值 |
|---|---|---|
| ArcoKim/worldskills-korea | https://github.com/ArcoKim/worldskills-korea | 韩国国赛云计算备赛资料 |
| ProfiTrend/cloud-skills-study | https://github.com/ProfiTrend/cloud-skills-study | WorldSkills 云计算 Week1–4 + OS 系统学习路径 |
| cxzczxzc/cloud-competition-repo | https://github.com/cxzczxzc/cloud-competition-repo | Skills Ontario 云计算竞赛 IaC 模板 |
| Jennas-Lee/cloud-skills-monitoring-{client,server} | https://github.com/Jennas-Lee/cloud-skills-monitoring-client | 世赛韩国监控客户端/服务端，理解监控与告警类评分 |
| gabrielsilvao/eks-training | https://github.com/gabrielsilvao/eks-training | 2023 世赛国赛 EKS 训练 |
| Erick-Fanka/cloud-computing | https://github.com/Erick-Fanka/cloud-computing | 世赛备赛：模拟场景、架构图、User Data/Bash/AWS CLI 自动化、IAM 策略 |
| rumd3x/aws-gameday-unicorn | https://github.com/rumd3x/aws-gameday-unicorn | AWS GameDay Ep.6 解法（Terraform+Docker+CloudFront+扩容）。**作者明确要求勿用于作弊，仅作学习对照** |

> 检索结果中 `DeRuiChen258/2026_MCM_ICM`（数学建模）、`lillee1126/Algorithm`（算法/蓝桥杯）、`landawang-star/cubec...`（数据智能体）与本赛项无关，已排除。

### 官方免费资源（补充）

- AWS Skill Builder 免费数字培训：https://skillbuilder.aws/ （Cloud Practitioner / SAA 课程）
- AWS Well-Architected Framework（五大支柱，正是赛题要求）：https://aws.amazon.com/architecture/well-architected/
- AWS 免费套餐（练习账号）：https://aws.amazon.com/free/
- AWS CloudQuest / AWS Jam（GameDay 类实战）

---

## 三、零基础 8 周备赛计划

> 原则：**先按评分表做题，再补理论**。每周都要在 AWS 免费账号或本地训练器上动手，不做「只看不练」。

### 第 0 周：看懂规则 + 搭环境（2–3 天）
- 精读 PDF，把上面「赛项画像」和「架构评分表样例」抄到笔记本首页。
- 注册 AWS 免费账号，熟悉控制台；安装 AWS CLI、PuTTY/Xshell、WinSCP、Notepad++。
- 打开 `cloud-computing-mastery` 在线训练器，把 VPC/EC2/弹性伸缩/负载均衡 四条流程各点一遍，建立直觉。
- 目标：能说出 VPC/子网/可用区/EC2/ELB/ASG/RDS/EFS 各自是干什么的。

### 第 1–2 周：网络与计算基础（VPC + EC2）
- 理论：CIDR 与子网划分、公有/私有子网、路由表、IGW、NAT、安全组 vs NACL。
- 实操：
  - 手建一个 VPC（至少 **2 个可用区**，Public + Private 子网），给所有资源打 **Tag**（架构分 1 分）。
  - 启动 EC2，用 PuTTY/Xshell 通过密钥登录，上传「Server 二进制 + 配置文件」并启动。
  - 用 `cloud-computing-mastery` 的 VPC/EC2 实验任务书 + 自动评分脚本自检。
- 验收：能在 30 分钟内从零搭出双 AZ VPC 并成功 SSH 登录 EC2。

### 第 3–4 周：高可用与自动伸缩（ELB + ASG）★ 核心
- 理论：ELB（ALB/NLB）原理、Target Group、健康检查、ASG 启动配置/模板、扩缩容指标（CPU/请求数）。
- 实操：
  - 在双 AZ 的私有子网部署多台 EC2，挂到 ALB 后面，配置健康检查。
  - 创建 ASG（**至少双 AZ**），设置最小/最大/期望容量，按 CPU 或请求数做扩展策略。
  - 压测：用并发请求打 Server，观察 **5 并发上限 → 200 / 排队 → 503** 的行为，并让 ASG 自动扩容消解队列。
  - 对照 `mariepeachycheeks/Terraform` 的 ALB + ASG 写法。
- 验收：能解释「为什么 ASG 要跨可用区」「健康检查失败会发生什么」「队列积压为何返回 503」。

### 第 5 周：数据库与日志（RDS + EFS）★ 额外得分
- 理论：RDS MySQL 与 EFS 的作用、数据库去重如何提升响应时间。
- 实操：
  - 创建 RDS(MySQL)，执行附录 SQL 初始化，把 Server 配置指向 RDS。
  - 创建 EFS，挂载到所有 EC2，把 Server 日志写到 EFS。
  - 验证「命中数据库返回额外得分」的逻辑。
- 验收：Server 能通过 RDS 去重请求，日志集中到 EFS，能说出 RDS/EFS 分别对应哪些架构分。

### 第 6 周：安全 + 监控 + 故障排除 ★ 20%+20%+10%
- 理论：IAM 最小权限、安全组/网络隔离、审计；CloudWatch 指标/告警；五大支柱。
- 实操：
  - 给 EC2 配 IAM Role（而非硬编码密钥），收紧安全组。
  - 配置 CloudWatch 监控 CPU/网络/ELB 请求数，设置告警。
  - **故障注入练习**：故意关掉一台 EC2、改错安全组、让 RDS 不可达，然后按「发现→定位→修复」流程恢复。
  - 对照 `ninejuan/2025_day1_*` 的赛前检查清单做自检。
- 验收：遇到服务中断/性能下降能在 20 分钟内定位并修复。

### 第 7 周：全真模拟（6 小时限时）
- 用 `TenkaCloud` 或自设计时，严格按 8:30–14:30 做一套完整模拟。
- 按真实评分表给自己打分（平台功能 + 架构项逐项核对）。
- 整理「6 小时 SOP 卡片」（见第五节），把常用命令和配置固化成肌肉记忆。
- 目标：6 小时内独立完成全部四项任务，架构项自检全绿。

---

## 四、逐考点训练清单（反向对齐评分表）

| 编号 | 考点 | 对应动作 | 分值参考 | 自检 |
|---|---|---|---|---|
| V1 | VPC 双可用区 | 至少 2 个 AZ，各建公有/私有子网 | 2 | 控制台确认 subnet 跨 AZ |
| V2 | 网络划分 | CIDR 不重叠、路由表/IGW/NAT 正确 | — | 子网互通、公网可达 |
| E1 | EC2 标签 | 所有 EC2 打规范 Tag | 1 | 逐实例检查 Tags |
| E2 | Server 部署 | 二进制 + 配置文件，SSH 登录启动 | — | 请求返回 200 |
| L1 | 负载均衡 | 创建 ALB + Target Group + 健康检查 | 2 | 访问 ELB DNS 正常 |
| A1 | ASG 双可用区 | ASG 跨 ≥2 AZ，配扩展策略 | 2 | 压测自动扩容 |
| D1 | RDS MySQL | 建库建表，Server 连接去重 | 2(+额外) | 命中库有额外得分 |
| F1 | EFS 日志 | 挂载 EFS，日志集中 | 架构加分 | 多实例日志可见 |
| S1 | 安全 | IAM Role、最小权限安全组、网络隔离 | 20% | 无明文密钥 |
| R1 | 可靠/可扩展 | 多 AZ、ASG、ELB、健康检查 | 20% | 单点故障可自愈 |
| M1 | 监控 | CloudWatch 指标 + 告警 + 集中日志 | 10% | 有 dashboard/告警 |
| T1 | 故障排除 | 中断/性能/安全问题修复 | 综合 | 有修复记录 |

---

## 五、6 小时比赛日 SOP（建议时间盒）

| 时段 | 动作 |
|---|---|
| 0:00–0:30 | 通读赛题，画网络拓扑草图，列出评分点清单，先建 VPC + 子网 + Tag |
| 0:30–1:30 | 启动 EC2，部署 Server 二进制 + 配置，验证 200 |
| 1:30–2:30 | 建 ALB + Target Group + 健康检查 |
| 2:30–3:30 | 建 ASG（双 AZ）+ 扩展策略，压测 5 并发/503 行为 |
| 3:30–4:20 | RDS 初始化 + Server 连库；EFS 挂日志 |
| 4:20–5:00 | IAM/安全组收紧、CloudWatch 监控 + 告警 |
| 5:00–5:40 | 按架构评分表逐项自检，补 Tag/双 AZ/漏项，做故障排除演练 |
| 5:40–6:00 | 最终核对、退出登录账号（赛题要求）、保持电脑运行不关机 |

> 提醒：午餐 11:40–12:10 计入比赛时间；机器非本人原因故障可申请补时；不得携带手机/U 盘；不可用 AI 辅助。

---

## 六、资源使用路线（把仓库真正用起来）

1. **第 0 天**：打开 https://taimagongjie.github.io/cloud-computing-mastery/ → 训练器四条流程各跑一遍。
2. **每周Lab**：用 `03-实战实验室` 的任务书 + 自动评分脚本，做 VPC/EC2/S3/ELB/RDS，脚本判分=模拟 GameDay 自动分。
3. **架构模板**：把 `mariepeachycheeks/Terraform` 的 VPC + ALB + ASG + Aurora(RDS) 改造成本赛项配置，在免费账号上 `terraform apply` 跑通。
4. **自检思维**：照抄 `ninejuan/2025_day1_*` 的「채점 전 체크리스트（判分前检查清单）」，做成自己的打印版，比赛最后 20 分钟逐条打勾。
5. **模拟赛**：用 `TenkaCloud` 本地模式或教练账号组织限时模拟；没有队友也能自己计时做完整套。
6. **理论查漏**：226 道理论题 + 公开赛题归档，每天 20 题保持手感。

---

## 七、风险与注意事项

- **比赛现场禁用 AI**：本次研究用的 AI 只能用于**赛前学习**，比赛当天不得使用任何生成式大模型/聊天工具求助，否则按违规处理。
- **不要依赖现成 GameDay 答案**：`rumd3x/aws-gameday-unicorn` 作者明确反对用于比赛作弊；只作赛后复盘对照。
- **AWS 免费账号会超出免费额度**：做 ASG/RDS/ALB 实验可能产生费用，练完及时清理资源，或用本地训练器。
- **双 AZ 是硬性得分点**：VPC 和 ASG 都要跨 ≥2 可用区，这是最容易被忽略的 4 分。
- **Tag 是 1 分但最易拿**：所有 EC2 打 Tag，别漏。
- **RDS 命中数据库有额外得分**：务必让 Server 真正连上 RDS 并完成建表初始化。

---

## 附：关键速查

```bash
# AWS CLI 常用
aws ec2 describe-subnets --query 'Subnets[*].[SubnetId,AvailabilityZone,CidrBlock]'
aws autoscaling describe-auto-scaling-groups
aws elbv2 describe-load-balancers
aws rds describe-db-instances

# SSH 登录（PuTTY 用 .ppk，Xshell 可直接用 .pem）
ssh -i key.pem ec2-user@<public-ip>

# EFS 挂载
sudo mount -t nfs4 -o nfsvers=4.1 <efs-dns>:/ /mnt/efs
```

```sql
-- RDS 初始化（必背）
create database test;
use test;
create table RdsKillsTest(id varchar(255),value varchar(255));
```

---

### 一句话结论

**零基础最短路 = `cloud-computing-mastery` 训练器入门 → 按本报告的 8 周计划逐周实操 → 用 `mariepeachycheeks/Terraform` 学标准架构 → 照 `ninejuan` 清单自检 → `TenkaCloud` 全真模拟；所有练习紧扣「双 AZ + Tag + ELB + ASG + RDS + EFS + 监控 + 排障」这张评分表。**
