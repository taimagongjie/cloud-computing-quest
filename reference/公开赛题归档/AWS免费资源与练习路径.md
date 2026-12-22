# AWS 免费资源 · 云计算赛项备赛路径

整理时间：2026-12-09

---

## 一、把考点和免费资源对上线

赛项考的无非这几块，官方全有免费对应物。

| 考点 | 免费资源 | 入口 |
|---|---|---|
| VPC / 子网 / 路由表 / 安全组 | AWS Workshops 的 VPC 系列实验 | workshops.aws |
| EC2 启动、User Data、AMI | EC2 用户指南 + Workshop | docs.aws.amazon.com/ec2 |
| ELB + Auto Scaling 弹性伸缩 | Well-Architected Labs · Reliability | wellarchitectedlabs.com |
| EFS 集中存日志 | EFS 用户指南 + 对应实验 | docs.aws.amazon.com/efs |
| RDS / MySQL、ElastiCache / Redis | 各自用户指南；Free Tier 有额度 | docs.aws.amazon.com |
| CloudWatch 监控与告警 | Well-Architected Labs · Operational Excellence | wellarchitectedlabs.com |
| IAM 角色、最小权限 | Well-Architected Labs · Security | wellarchitectedlabs.com |
| 成本优化 | Well-Architected Labs · Cost Optimization | wellarchitectedlabs.com |
| 架构评审方法 | AWS Well-Architected Tool（免费）+ 架构中心参考架构 | aws.amazon.com/architecture |
| 系统课 | Skill Builder 免费数字课程 | skillbuilder.aws |
| 学生身份 | AWS Educate（学校邮箱注册） | aws.amazon.com/education/awseducate |

---

## 二、先把钱的问题解决（这条最容易翻车）

Free Tier 不等于免费。以下这些**不在**免费额度里，按小时烧钱：

- **NAT Gateway**：约 0.045 美元/小时 + 流量费，一个月不关就是几十美元
- **Elastic IP 挂在未使用状态**：按小时计费
- **负载均衡器（ALB/NLB）**：按小时 + LCU 计费
- **多台 EC2 同时开**：ASG 扩容出来的每一台都算
- **EBS 快照堆积**：删实例不删快照，一直在扣

**必做的三件事**

1. 开账号第一件事：Billing → Budgets，设 5 美元告警
2. 每次实验后检查这四项：NAT Gateway、EIP、ELB、EC2 实例
3. 用 ASG 练习时把 `Desired capacity` 设 1–2，别设 10

赛题里"成本超支扣分"不是吓唬人，它对成本敏感是真的。

---

## 三、Jam 拿不到，就自己造故障

赛题的 Jam 模块是 AWS 官方付费产品，个人无法获得完整版；Skill Builder 里只有少量体验活动。所以故障排除这一块只能自己造。

**自己搭故障的六个常用套路**（覆盖 Jam 高频考点）

1. 安全组删掉 80 端口入站 → 业务不可达
2. 把实例的 IAM 角色换成无权限的 → 应用调 S3/SQS 报 AccessDenied
3. 子网路由表指向不存在的 NAT → 出网失败
4. RDS 安全组只放行错误网段 → 应用连库超时
5. ALB 健康检查路径写错 → 目标组全部 unhealthy，实例被判不健康反复重启
6. 把 CloudWatch 告警阈值调反 → 该扩不扩、该缩不缩

练法：搭一套能跑的最小架构 → 让别人（或脚本）随机破坏一处 → 只准看日志和指标定位 → 限时 15 分钟修好。**别给自己提示**，Jam 用提示是要扣分的，习惯要从一开始就建立。

---

## 四、架构完善（GameDay）的得分逻辑

样题反复出现的那套约束，本质是三条：

| 约束 | 实际要求 |
|---|---|
| Server 只处理 5 个并发，满了返回 503 | 必须上 ELB + ASG，靠水平扩展扛并发 |
| 请求命中数据库额外得分 | 必须真的接上 MySQL，且表结构对 |
| 日志要集中 | 用 EFS 挂载，别写本地盘 |

再加两个隐性扣分点：**成本超支**、**单可用区部署**。后者在"高可用"评分项里是硬伤，VPC 一开始就要规划两个 AZ。

---

## 五、你学校的现成资源（比网上任何资料都值钱）

山东劳动职业技术学院本身就是**世界技能大赛云计算项目山东省集训基地**，也是第二届山东省职业技能大赛云计算赛项的承办校。公开信息里能查到：

- 2025 年第二届省职业技能大赛云计算赛项，信息工程系选手拿**金牌和银牌**
- 第三届全国职业技能大赛云计算赛项全国第十，入选**第 48 届世赛中国集训队**
- 云计算技术应用专业有**世界技能大赛国家级裁判 1 人、国家级优秀指导教师 3 人、全国技术能手 1 人**

也就是说：这个项目最强的训练资源、往届赛题、教练团队，全在你学校的信息工程系。走这条路，比在公网上找任何资料都快，而且拿到的是一手材料。

具体三步

1. 找信息工程系带赛老师（校内公开的教练团队里有张芳等老师），直接说想进集训队
2. 去教务处网站 jw.sdlvtc.cn 的竞赛通知栏，翻历年参赛报名和获奖通报，摸清校内选拔节奏
3. 问清下一届世赛选拔的时间节点——省选拔赛通常提前一年启动，早进队早练

---

## 六、官方信息源

- AWS 文档：https://docs.aws.amazon.com
- AWS 架构中心：https://aws.amazon.com/architecture
- Well-Architected Labs：https://wellarchitectedlabs.com
- AWS Workshops：https://workshops.aws
- AWS Skill Builder：https://skillbuilder.aws
- AWS Educate：https://aws.amazon.com/education/awseducate
- AWS Free Tier 额度说明：https://aws.amazon.com/free
- 山东劳动职业技术学院教务处：http://jw.sdlvtc.cn