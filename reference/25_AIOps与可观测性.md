# AIOps 与可观测性（2026，ELI5）

## 1. 什么是 AIOps
**ELI5**：给运维装上"大脑"。用 AI/ML 分析海量日志、指标、追踪，自动发现异常、定位根因、甚至自动修复，代替人工盯盘。

## 2. 可观测性三支柱
- **Metrics（指标）**：CPU、内存、QPS、延迟（Prometheus、CloudWatch）。
- **Logs（日志）**：应用日志、系统日志（ELK、Loki、CloudWatch Logs）。
- **Traces（追踪）**：分布式链路追踪（Jaeger、Tempo、X-Ray）。
- **Profiling（剖析）**：代码级性能分析（eBPF）。

## 3. AIOps 核心能力
- **异常检测**：基于历史基线，识别异常指标（孤立森林、LSTM）。
- **根因分析**：关联日志/指标/追踪，定位故障源（因果图、拓扑推断）。
- **噪声抑制**：告警聚合、去重、静默（避免告警风暴）。
- **自动修复**：触发 Runbook（重启 Pod、扩容、回滚）。
- **容量预测**：预测未来资源需求，提前扩容。

## 4. MLOps vs AIOps vs LLMOps
| 维度 | MLOps | AIOps | LLMOps |
|---|---|---|---|
| 对象 | 机器学习模型 | IT 运维系统 | 大语言模型应用 |
| 核心 | 模型训练/部署/监控 | 基础设施运维/故障处理 | 提示词/模型/成本/延迟 |
| 指标 | 准确率、漂移 | 可用性、MTTR | Token 成本、幻觉率、延迟 |

## 5. 可观测性最佳实践 (2026)
- **OpenTelemetry 统一标准**：统一 SDK/Collector，厂商中立。
- **SLO/SLA 管理**：基于误差预算（Error Budget）决策发布。
- **分布式追踪上下文传播**：W3C TraceContext。
- **日志结构化**：JSON 格式，字段统一。
- **告警分级**：P0/P1/P2/P3，自动升级。
- **黑盒/白盒监控**：外部探测 + 内部指标。
- **AI 可观测性**：监控 LLM 调用、Token 消耗、模型漂移。

## 6. 工具生态
- 监控：Prometheus、Grafana、Datadog、Dynatrace、New Relic。
- 日志：ELK (Elasticsearch/Logstash/Kibana)、Loki、Splunk。
- 追踪：Jaeger、Tempo、Zipkin。
- AIOps：Moogsoft、BigPanda、PagerDuty、IBM AIOps。
- OpenTelemetry：https://opentelemetry.io/

## 7. 学习资源
- IBM：What is observability in AIOps?
- UptimeRobot：AI Observability 2026 Guide
- OpenTelemetry 官方文档：https://opentelemetry.io/docs/
- MLOps in 2026：hyscaler.com
- LLMOps 2026：machinelearningmastery.com
