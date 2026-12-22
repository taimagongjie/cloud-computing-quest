# SRE 与云原生运维（2026，ELI5）

## 1. 什么是 SRE
**ELI5**：SRE（站点可靠性工程）= 用软件工程方法做运维。不是人工盯盘、手动重启，而是写代码自动处理故障、自动扩容、自动恢复。Google 发明的，目标是让系统"永远可用"。

## 2. SRE 核心概念
- **SLI/SLO/SLA**：服务等级指标/目标/协议（见 35 文档）。
- **Error Budget**：误差预算。允许的失败预算（1-SLO），用完则冻结发布。
- **Toil**：重复性、手动、可自动化的运维工作。SRE 目标是减少 Toil。
- **MTTR**：平均恢复时间。
- **MTTD**：平均检测时间。
- **MTBF**：平均故障间隔。

## 3. SRE 黄金信号 (Golden Signals)
- **Latency**：请求延迟（P50/P95/P99）。
- **Traffic**：请求量（QPS）。
- **Errors**：错误率（5xx 比例）。
- **Saturation**：饱和度（CPU/内存/磁盘/队列）。

## 4. SRE 最佳实践 (2026)
### 4.1 可观测性
- OpenTelemetry 统一标准。
- Metrics + Logs + Traces + Profiling 四支柱。
- 相关性：自动关联日志/指标/追踪。
- AI 辅助：AIOps 根因分析。

### 4.2 事件管理
- 告警分级（P0/P1/P2/P3）。
- On-call 轮值（PagerDuty/Opsgenie）。
- 事件指挥官（Incident Commander）。
- 事后复盘（Post-mortem）， blameless culture。
- Runbook 自动化。

### 4.3 容量规划
- 基于历史趋势预测。
- 自动扩缩（HPA/VPA/Cluster Autoscaler）。
- 混沌工程（Chaos Engineering）：主动注入故障，验证韧性。

### 4.4 渐进式交付
- 金丝雀发布（Canary）。
- 蓝绿部署（Blue-Green）。
- 功能开关（Feature Flags）。
- 自动回滚。

### 4.5 Toil 自动化
- 自动化重复操作（脚本/Operator）。
- 自愈（Self-healing）：Pod 自动重启、节点自动替换。
- ChatOps：Slack/Teams 中操作。

## 5. SRE 工具生态 (2026)
- **可观测性**：Prometheus/Grafana、Datadog、New Relic、Elastic。
- **事件管理**：PagerDuty、Opsgenie、incident.io、Rootly。
- **混沌工程**：Chaos Monkey、Litmus、Gremlin。
- **GitOps**：ArgoCD、Flux。
- **IaC**：Terraform、Pulumi、Crossplane。
- **AI 辅助**：Elastic Observability agentic investigation、AIOps 平台。

## 6. SRE 学习路径
1. Linux + 网络基础。
2. 云平台基础 (AWS/Azure/GCP)。
3. 容器与 K8s。
4. 可观测性 (Prometheus/Grafana/OpenTelemetry)。
5. SLO/SLI/Error Budget。
6. 事件管理与 On-call。
7. 混沌工程。
8. IaC + GitOps。
9. AIOps。

## 7. 学习资源
- Google SRE Book：https://sre.google/sre-book/
- Google SRE Workbook：https://sre.google/workbook/
- incident.io：SRE Tools & Reliability Practices 2026
- Medium：Complete Guide to SRE for Cloud-Native Applications 2026
- CNCF：KubeCon + CloudNativeCon 2026 SRE Journey
- CloudCops：Observability Best Practices 2026
- hams.tech：Kubernetes Observability 2026 (AIOps for Predictive SRE)
- DevOpsSchool：SRE Learning Path 2026
- itmagic.pro：Role of SRE in Cloud Operations 2026
- Rootly：SRE Tooling Guide 2026
