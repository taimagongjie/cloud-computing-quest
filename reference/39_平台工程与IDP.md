# 平台工程与内部开发者平台 (IDP)（2026，ELI5）

## 1. 什么是平台工程
**ELI5**：给开发者配一个"自助服务台"。以前开发者要部署应用，需要发工单给运维，等几天。现在通过 IDP，开发者自助点击按钮就能创建数据库、部署服务、获取监控，像自助售货机。

## 2. 什么是 IDP (Internal Developer Platform)
- **定义**：内部开发者平台，一个自助服务层，抽象底层云原生基础设施的复杂性。
- **用户**：应用开发者。
- **目标**：降低认知负担，加速交付，保证安全与合规。

## 3. IDP 核心组件 (2026)
| 组件 | 工具 | 功能 |
|---|---|---|
| 开发者门户 | Backstage | 服务目录、文档、模板 |
| 黄金路径 (Golden Paths) | Terraform 模板 / Crossplane | 标准化服务创建 |
| CI/CD | ArgoCD / Flux (GitOps) | 自动部署 |
| 策略即代码 | OPA / Kyverno | 合规与安全 |
| 可观测性 | Prometheus / Grafana / OpenTelemetry | 监控与告警 |
| 密钥管理 | Vault / AWS Secrets Manager | 安全存储 |
| 成本可视化 | Kubecost / CloudZero | 成本分配 |

## 4. 黄金路径 (Golden Paths)
- **定义**：平台团队提供的" paved road"（铺好的路），开发者按标准模板创建服务。
- **好处**：减少选择、保证安全、加速交付。
- **示例**：创建一个新微服务 → 自动生成 repo + CI/CD + K8s 部署 + 监控 + 日志。

## 5. 平台工程 vs DevOps
| 维度 | DevOps | 平台工程 |
|---|---|---|
| 焦点 | 文化与流程 | 产品与平台 |
| 目标 | 开发与运维协作 | 开发者自助服务 |
| 交付 | 流水线 | 内部开发者平台 (IDP) |
| 用户 | 开发者 + 运维 | 开发者 |
| 组织 | 跨职能团队 | 平台团队 + 产品团队 |

## 6. 采用率与趋势 (2026)
- 55% 组织已采用平台工程（2025）。
- Gartner 预测 80% 采用率（2026）。
- 92% CIO 计划 AI 集成到平台。
- 平台工程正在成为 DevOps 的演进方向。

## 7. IDP 设计原则
1. **产品思维**：把 IDP 当作产品，开发者是客户。
2. **自助服务**：开发者不依赖工单。
3. ** paved roads**：提供 golden paths，但不强制。
4. **抽象复杂性**：隐藏 K8s/Terraform 细节。
5. **可观测性**：平台本身可监控、可度量。
6. **安全内嵌**：策略即代码，自动合规。

## 8. 学习资源
- CNCF：Building a Cloud-Native IDP with Kubernetes, GitOps, Supply Chain Security (2026)
- Aleksei Aleinikov：Platform Engineering on Kubernetes 2026 Guide
- CertQuests：Platform Engineering and IDPs in 2026
- DEV Community：Platform Engineering in 2026
- Jose Enrique：Platform Engineering 2026: IDP guide
- Internet Pros：Platform Engineering 2026
- Backstage：https://backstage.io/
- Crossplane：https://crossplane.io/
- ArgoCD：https://argo-cd.readthedocs.io/
