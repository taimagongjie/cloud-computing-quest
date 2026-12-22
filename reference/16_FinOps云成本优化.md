# FinOps 云成本优化（2026，ELI5）

## 1. FinOps 是什么
**ELI5**：像家庭记账。云账单容易失控，FinOps = 让工程、财务、产品一起管钱，把每一分钱花得明白。
- 三阶段：可视化 (Visibility) → 优化 (Optimization) → 运营 (Operations)。

## 2. 6 大原则
1. 团队共担责任（工程+财务+产品）
2. 数据驱动决策
3. 成本可见性（标签/账户/项目）
4. 持续优化（不是一次性省钱）
5. 业务价值导向（不是单纯砍成本）
6. 使用云的经济模型（按需/承诺/Spot）

## 3. 最佳实践
- **标签策略**：每个资源打标签（env/team/project/cost-center）。
- **成本分配**：按团队/项目分摊账单。
- **Right-sizing**：实例规格匹配负载（太大浪费）。
- **承诺折扣**：Reserved/Savings Plans（稳定负载省钱）。
- **Spot 实例**：容错任务用竞价实例（便宜 70-90%）。
- **自动启停**：非工作时间关闭开发/测试环境。
- **存储生命周期**：冷数据转低频/归档。
- **删除孤儿资源**：未挂载磁盘、旧快照、未用 IP。
- **预算告警**：设预算，80%/100% 触发通知。
- **异常检测**：账单突增自动告警。

## 4. 工具
- 云厂商原生：AWS Cost Explorer / Budgets、Azure Cost Management、GCP Billing。
- 第三方：CloudZero、nOps、ProsperOps、Flexera、CloudAware。
- 开源：OpenCost、Kubecost（K8s 成本）。

## 5. 关键指标 (KPI)
- 单位成本 (Unit Cost)：每个用户/请求/订单的成本。
- 云浪费率 (Waste %)。
- 覆盖率 (Commitment Coverage)。
- 预算偏差。

## 6. 比赛/学习场景
- 练习时务必清理资源，避免扣费。
- 用 Free Tier 监控面板。
- 设置预算告警（见 01 文档）。
- 比赛后用 CloudFormation/Terraform destroy 一键清理。

## 7. 学习资源
- FinOps Foundation：https://finops.org/
- CloudZero Blog
- Flexera FinOps Principles
- 《Cloud FinOps》Storment & Fuller
