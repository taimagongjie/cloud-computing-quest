# AWS 环境与第三届山东省职业技能大赛云计算项目・深度研究报告

研究日期：2026-12-21

研究对象：用户提供的《第三届山东省职业技能大赛技术工作文件 — 云计算项目》、AWS 官方文档、当前 `AWS_GAMEDAY_US_EAST_1` 本地赛场代码与验收记录。



***

## 一、先说结论



1. **比赛主线已经确认**：个人赛、1 个 GameDay 模块、6 小时，核心是把一个最多同时处理 5 个 HTTP 请求的 Server，迁移并改造成高可用、可扩展、安全、松耦合的 AWS 架构。

2. **最重要的技术路线**：双 AZ 网络 → EC2 跑 Server → RDS 存重复请求结果 → ALB 分流 → ASG 按指标扩缩 → EFS 集中日志 → 压测与排障。

3. **正式面板 60 分不是固定 checklist 得分**，而是 GameDay 原始分结合名次进行分段线性折算；中位名次固定 30 分。

4. **架构 40 分不是本地 16 项打勾得分**，而是至少 3 名裁判按现场评分表独立评分。官方只公开了样例行，真实评分表赛前保密。

5. **当前本地赛场能练核心操作，但不是完全复刻**。Server、MySQL、扩缩和故障是真实运行；AWS 控制面、Nginx、扩缩计时、共享卷和故障模型存在简化。

6. **Docker 已升级为必修**。用户确认主办方明确要求 Docker 与 Docker 命令，因此与 AWS 主线并行；本地已提供 25 项真实 Docker 实操与状态判分（实测 100/100）。



***

## 二、证据等级与研究边界

### A 级：本届技术文件，优先级最高

以下事实直接来自用户提供的 PDF：



* 正文第 6–9 页：考核四部分、6 小时、60＋40、面板排名折算和架构裁判评分。

* 附件第 19–21 页（PDF 文件页 22–24）：个人赛、工具清单、Server、RDS、EFS、数据库初始化、初始拓扑和离场要求。

### B 级：AWS 官方文档，用于核对真实云行为

用于核对区域、ALB 健康检查、ASG 指标与预热、启动模板、RDS 故障转移、EFS／NFS、安全组和 IMDSv2。

### C 级：本地备赛资料，作为辅助，不覆盖原文

`62_官方技术文件解读`、`65_官方样题逐条通关单` 等可帮助理解，但其中出现的固定分值、清理动作或工具建议，若与原文或真实 AWS 行为冲突，应以 A／B 级证据为准。

### 公开资料的限制

公开检索未找到可验证的官方 `RdsKillsTest` 专用 Server、配置文件、原始 GameDay 评分脚本或本届保密评分表。因此：



* 不能声称当前 Go Server 就是官方二进制。

* 不能声称本地 60＋40 就是正式得分。

* 不能从公开 AWS GameDay 页面推断本届一定是 Unicorn.Rentals 剧情；本届是个人参赛的定制技能实操模块。



***

## 三、本届比赛到底考什么

### 1. 时间与形式



* 个人参赛，1 个模块。

* **8:30–14:30，6 小时**。

* 午餐 **11:40–12:10**，包含在比赛时间内。

* 四部分：网络资源划分、服务功能搭建、集群自动伸缩、故障排除。

### 2. 样题的技术任务

A 公司要把本地服务迁到 AWS 公有云，要求快速部署基础设施并提升高可用性。

必须理解的三条核心任务：



1. 创建满足高可用、可扩展要求的 VPC。

2. 把需要配置文件配合启动的可执行 Server 部署到 EC2。

3. 根据需要部署 ELB 与 Auto Scaling。

技术钩子：



* Server 同时最多处理 **5 个 HTTP 请求**。

* 正常返回 **200**。

* 超过 5 个进入队列；积压超过限度返回 **503**。

* MySQL 存储数据并处理重复请求，提高响应速度；命中数据库可获额外分。

* 可使用 EFS 集中管理日志。

* 架构必须体现：**高可用、可扩展、安全、松散耦合**。

### 3. 数据库必须精确初始化



```
create database test;
use test;
create table RdsKillsTest(id varchar(255), value varchar(255));
```

当前本地 SQL 的字段名、类型和表名与样题一致；`CREATE TABLE IF NOT EXISTS` 是本地幂等启动所需的工程处理。

### 4. 工具清单

官方样题列出：



* Google Chrome（Firefox 备用）

* WinSCP

* Notepad++

* PuTTY 或 Xshell

* puTTYgen

* Xshell

因此正式赛前应至少用 PuTTY／Xshell 和 WinSCP 完整练一遍。VS Code 可以继续用于本地 Python 学习，但不是这份样题指定的主要比赛工具。

### 5. 区域信息的来源

用户已明确确认：**美国东部（弗吉尼亚北部），**`us-east-1`。本地下垫可用区采用 `us-east-1a`、`us-east-1b`。

注意：这一区域来自用户的进一步明确，不是附件样题中公开写出的区域要求。

### 6. 离场与纪律



* 完成测试离开时退出登录账号，**不要关闭电脑**。

* 结束信号后立即停止操作，设备保持运行，避免影响评分。

* 禁止 AIGC 求助、聊天工具、论坛求助和未经许可的设备／材料。

* 本地 AI 只能用于赛前训练，正式比赛不能使用。



***

## 四、正式评分公式：必须和本地训练点值分开

### 1. 面板 60 分

设：



* $x$：选手 GameDay 平台原始分。

* $y$：折算后的面板分，满分 60。

* 中位名次选手固定为 30 分。

* 总人数为偶数时，中位名次为 $\frac{æ»äººæ°}{2}+1$。

高于中位名次：

$ 
y=30+\frac{30}{ç¬¬ä¸ååå§å-ä¸­ä½åæ¬¡åå§å}\times(x-ä¸­ä½åæ¬¡åå§å)
 $

低于中位名次：

$ 
y=\frac{30}{ä¸­ä½åæ¬¡åå§å-æåä¸ååå§å}\times(x-æåä¸ååå§å)
 $

例：16 人时中位名次为第 9 名。假设第一名 100、中位 60、最后 20：



| 情况         | 折算结果 |
| ---------- | ---- |
| 第一名，原始 100 | 60   |
| 中位名次，原始 60 | 30   |
| 高于中位，原始 80 | 45   |
| 低于中位，原始 40 | 15   |
| 最后一名，原始 20 | 0    |

**本地运行检查 60 点只代表环境健康，不代表正式排名折算 60 分。** 页面已加入按此公式计算的独立折算器。

### 2. 架构 40 分



* 至少 3 名裁判独立评分，计算平均权重，再乘子项分值。

* 权重样例只有两档：0＝低于行业标准／未尝试；1＝达到行业标准。

* 官方样例行：



| 官方样例考核点       | 样例分值 |
| ------------- | ---- |
| VPC 至少双可用区创建  | 2    |
| EC2 实例全部创建标签  | 1    |
| 创建并使用负载均衡器    | 2    |
| 自动扩展组使用至少双可用区 | 2    |
| 创建 RDS 数据库    | 2    |

这些行合计 9 分只是**评分表样例**，不能外推成完整 40 分，更不能把本地自编的 16×2.5 当成官方评分。



***

## 五、真实 AWS 机制与本地训练的差异

### 1. Region 与 AZ

`us-east-1` 对应 US East (N. Virginia)。AZ 名称形如 `us-east-1a`，但不同 AWS 账户的 AZ 字母与物理位置映射可能不同；跨账户对齐位置应使用 AZ ID，例如 `use1-az1`。

**训练要求**：不仅会选择区域，还要会在控制台确认当前区域、子网 AZ 和 AZ ID。

### 2. ALB 健康检查

真实 Application Load Balancer：



* 默认健康检查路径 `/`，Matcher 默认 200。

* 默认间隔 30 秒、超时 5 秒。

* 默认连续 2 次失败转为 unhealthy。

* 默认连续 5 次成功恢复 healthy。

* 目标状态包括 initial、healthy、unhealthy、draining 等。

* **如果所有目标都不健康，ALB 默认可能 fail-open，继续把流量发往所有目标，而不是必然像本地 Nginx 那样直接 502。**

当前本地 “健康检查故障 → Nginx 空后端 → 502” 适合训练故障现象，但不是 AWS ALB 全部行为。正式排障要看 Target Health、Reason Code、路径、端口、安全组和实际响应，不能只背 “错误路径＝502”。

### 3. Auto Scaling

真实 ASG 推荐目标跟踪策略，可使用：



* `ASGAverageCPUUtilization`

* `ASGAverageNetworkIn`

* `ASGAverageNetworkOut`

* `ALBRequestCountPerTarget`

其中 `ALBRequestCountPerTarget` 与本题 Server 的 HTTP 并发限制特别贴合。目标跟踪通过 CloudWatch 告警驱动扩容；新实例存在预热期，扩容期间会阻止不必要的缩容，避免抖动。

真实默认冷却时间常见为 300 秒；本地为了快速演示采用秒级检查、8 秒扩容间隔和 60 秒缩容间隔，属于**训练加速参数**。

**启动配置已经过时**：2024-10-01 之后创建的新账户不能用任何方式创建新的 Launch Configuration。当前本地 API seed 仍使用 Launch Configuration，必须迁移到 **Launch Template**。

### 4. RDS



* RDS 应放私有子网，安全组只允许应用层访问 3306。

* Multi-AZ DB Instance 可在主库故障时切换到另一 AZ 的备用实例。

* 常见故障转移时间约 **60–120 秒**，长事务或恢复过程可能更久。

* DNS 会切换，但已有连接通常需要重新建立，应用必须有超时和重连机制。

当前本地 RDS 停止／恢复能练降级与重连，但没有真实 Multi-AZ、DNS 切换和 60–120 秒故障转移过程。

### 5. EFS



* EFS mount target 安全组入站：允许 EC2 安全组访问 **TCP 2049**。

* EC2 出站：允许访问 mount target 的 TCP 2049。

* 多 AZ 使用时应为相关 AZ 建立 mount target。

* Regional EFS 跨同区域多个 AZ 冗余存储。

当前本地 Docker volume 能验证多机共享日志语义，但不是 NFSv4.1、mount target、2049 安全组和挂载参数的完整训练。

### 6. 网络与安全组

更贴近真实比赛的结构应为：



```
用户
  │
  ▼
互联网-facing ALB（公有子网 A／B；ALB-SG 放行 80）
  │
  ▼
ASG 管理的 EC2（私有子网 A／B；EC2-SG 只接受 ALB-SG 的 80）
  ├── RDS（私有子网 A／B；RDS-SG 只接受 EC2-SG 的 3306）
  └── EFS（私有 mount target；EFS-SG 只接受 EC2-SG 的 2049）

私有 EC2 出网：各 AZ 私有路由表 → 对应 NAT → IGW
```

当前 API seed 的不足：



* EC2 与 ASG 使用公有子网。

* Web 安全组对互联网开放 80／443，ALB 与 EC2 没有分层。

* 私有路由表没有 NAT 默认路由。

* EFS mount target 使用 DB 安全组，没有独立 NFS 2049 规则。

* 使用旧 Launch Configuration。

* RDS 未声明 Multi-AZ。

这些问题不影响本地 Server 跑通，但会影响 “真实 AWS 安全与高可用肌肉记忆”。



***

## 六、当前赛场的逐项评价



| 项目              | 当前状态                   | 研究结论                           |
| --------------- | ---------------------- | ------------------------------ |
| 弗吉尼亚北部区域        | 已统一 `us-east-1`        | 正确，来源是用户确认                     |
| 双 AZ            | A／B 两组实例               | 核心方向正确                         |
| Server 5 并发／503 | 真实实现并通过压测              | 可练核心行为                         |
| 队列长度 3          | 本地短队列                  | 训练参数，官方未公开具体阈值                 |
| Go Server       | 自行编写                   | 不是官方二进制，不能等同                   |
| RDS 表结构         | 与样题一致                  | 正确                             |
| MySQL 重复请求      | 第二次 HIT                | 符合样题核心机制                       |
| ALB             | Nginx 反代               | 可练分流，但健康检查／fail-open 不完全等同 AWS |
| ASG             | 本地动态容器                 | 可练扩缩，但指标、预热、冷却被加速              |
| EFS             | Docker 共享卷             | 只有共享语义，不是完整 NFS                |
| AWS API         | moto                   | 可练 CLI 结构，但不是完整 AWS 控制面        |
| 面板 60＋架构 40     | 本地训练点值                 | 已纠偏，不再冒充正式得分                   |
| 故障注入            | 多类真实故障                 | 适合训练，但不能背固定现象                  |
| PuTTY／WinSCP    | 当前以 OpenSSH／VS Code 为主 | 需补正式工具链练习                      |
| AI 智学           | 已接入                    | 仅赛前，盲测时必须关闭                    |



***

## 七、修正优先级

### P0：必须优先修正



1. **评分口径**：本地训练点值与正式折算分分开 —— 已完成。

2. **Launch Template 替换 Launch Configuration**。

3. **EC2／ASG 迁移到私有子网**，ALB 留在公有子网。

4. **拆分 ALB-SG、EC2-SG、RDS-SG、EFS-SG**，只开放必要来源和端口。

5. **私有路由与 NAT**，明确 EC2 出网路径。

6. **EFS 2049 与独立安全组**，RDS 根据任务要求考虑 Multi-AZ。

7. **保持评分资源运行**，只清理无关临时项 —— 页面和文档已纠偏。

### P1：提高真实度



1. 模拟 ALB initial／healthy／unhealthy／draining 和连续阈值，而不是瞬时切换。

2. 加入 ASG 目标跟踪、ALBRequestCountPerTarget、实例预热和防抖动。

3. 加入 RDS 重连退避、故障转移等待和旧连接失效练习。

4. 用真实 NFSv4.1 挂载替代单纯共享卷训练。

5. 增加拓扑图、资源标签、Name 规范、验证证据和成本说明。

### P2：形成正式比赛能力



1. 用 PuTTY／Xshell＋WinSCP 完成一次无向导部署。

2. 增加 “盲测模式”：隐藏高可用演示、答案、AI 和一键修复。

3. 按 8:30–14:30 完整模拟，午餐也计时。

4. 练习同分早完成：减少无效重启和反复试错。

5. 练成本意识：不为 “看起来高级” 盲目堆最大实例数或无用资源。



***

## 八、只剩一天时的学习优先级

> 更新：用户已确认**主办方明确要求 Docker 与 Docker 命令**，Docker 从扩展提升为必修，与 AWS 主线并行。

| 优先级 | 内容 | 建议时间占比 |
|---|---|---:|
| 1 | VPC／子网／路由／安全组／EC2／ALB／ASG／RDS／EFS | 40% |
| 2 | **Docker 命令实操（25 项状态判分）** | 20% |
| 3 | SSH、文件上传、systemd、curl、日志、MySQL 连接 | 15% |
| 4 | 压测、健康检查、503、故障定位与复测 | 15% |
| 5 | 拓扑、标签、架构说明、离场检查 | 10% |

**核心判断**：这份样题考的是云架构和运维，不是要求你用 Python 重写 Server。Docker 现在是主办方点名的必修项，重点练**镜像、容器、网络、卷、构建、Compose、排障和定向清理**，不要把时间花在 Kubernetes 上。



***

## 九、建议的最后训练闭环



1. 不看答案，画出双 AZ 拓扑和 CIDR。

2. 用比赛工具上传 Server 与配置文件，systemd 启动。

3. RDS 建库建表，验证第二次请求命中。

4. ALB 目标组 healthy，外部入口返回 200。

5. ASG 用启动模板跨双 AZ，配置目标跟踪策略。

6. 压测记录扩容前后 200／503、实例数、响应时间。

7. EFS 多机写同一日志，检查权限与 2049。

8. 注入故障，按 “现象 → 证据 → 根因 → 修复 → 复测” 处理。

9. 完成标签、拓扑、三行架构说明。

10. 退出账号，评分资源与电脑保持运行；关闭 AI 后再完整做一遍。



***

## 十、AWS 官方参考资料



1. AWS GameDay：开放、非规定式、真实环境问题

   [https://aws.amazon.com/gameday/?sc\_region=GLBL](https://aws.amazon.com/gameday/?sc_region=GLBL)

2. AWS Regions：`us-east-1`＝US East (N. Virginia)

   [https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

3. ALB 目标组健康检查与 fail-open

   [https://docs.aws.amazon.com/zh\_cn/elasticloadbalancing/latest/application/target-group-health-checks.html](https://docs.aws.amazon.com/zh_cn/elasticloadbalancing/latest/application/target-group-health-checks.html)

4. ASG 目标跟踪、指标与实例预热

   [https://docs.aws.amazon.com/zh\_cn/autoscaling/ec2/userguide/as-scaling-target-tracking.html](https://docs.aws.amazon.com/zh_cn/autoscaling/ec2/userguide/as-scaling-target-tracking.html)

5. ASG 冷却时间

   [https://docs.aws.amazon.com/he\_il/autoscaling/ec2/userguide/ec2-auto-scaling-scaling-cooldowns.html](https://docs.aws.amazon.com/he_il/autoscaling/ec2/userguide/ec2-auto-scaling-scaling-cooldowns.html)

6. Launch Configuration 限制与迁移 Launch Template

   [https://docs.aws.amazon.com/zh\_cn/autoscaling/ec2/userguide/launch-configurations.html](https://docs.aws.amazon.com/zh_cn/autoscaling/ec2/userguide/launch-configurations.html)

7. RDS Multi-AZ 故障转移与重连

   [https://docs.aws.amazon.com/zh\_cn/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html](https://docs.aws.amazon.com/zh_cn/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html)

8. RDS 私有子网与多 AZ 概念

   [https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html?sc\_region=EMEA](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html?sc_region=EMEA)

9. EFS 安全组与 NFS 2049

   [https://docs.aws.amazon.com/efs/latest/ug/network-access.html?language=en\_US](https://docs.aws.amazon.com/efs/latest/ug/network-access.html?language=en_US)

10. EC2 IMDSv2 与实例元数据

    [https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html?language=en\_US](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html?language=en_US)



***

## 最终定位

当前赛场适合作为**高强度训练底座**，但还不能称为官方 GameDay 的完整复刻。最正确的下一步不是继续堆页面，而是先修 P0 的真实 AWS 架构差异，再进行一次关闭 AI、关闭答案、使用比赛工具的 6 小时盲测。