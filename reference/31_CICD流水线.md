# CI/CD 流水线（2026，ELI5）

## 1. 什么是 CI/CD
**ELI5**：像工厂流水线。代码写完自动编译、测试、打包、部署，不用人工点按钮。CI（持续集成）= 自动编译+测试，CD（持续交付/部署）= 自动发布到生产。

## 2. CI/CD 核心流程
```
代码提交 (Git Push)
    → CI: 编译 + 单元测试 + SAST/DAST 安全扫描
    → 构建镜像/产物 + 推送 Registry
    → CD: 部署到 Staging 环境
    → 自动化测试（集成/E2E/性能）
    → 审批（可选）
    → 部署到 Production
    → 监控 & 回滚
```

## 3. 主流 CI/CD 工具 (2026)
| 工具 | 特点 | 适合 |
|---|---|---|
| **GitHub Actions** | 与 GitHub 深度集成，YAML 配置，Marketplace 丰富 | GitHub 项目 |
| **GitLab CI** | 内置 GitLab， Runner 灵活 | GitLab 项目 |
| **Jenkins** | 插件最多，自托管，灵活 | 遗留系统、复杂流水线 |
| **ArgoCD** | GitOps 部署，K8s 原生 | K8s 环境 |
| **Tekton** | K8s 原生 CI，声明式 | 云原生 CI |
| **CircleCI** | 云原生，速度快 | 中小团队 |
| **AWS CodePipeline** | AWS 原生，集成 CodeBuild/CodeDeploy | AWS 环境 |
| **Azure DevOps** | 微软生态，Boards + Pipelines | Azure/Windows 团队 |

## 4. 最佳实践 (2026)
- **Pipeline as Code**：YAML 配置版本化，可审查。
- **小批量频繁提交**：减少合并冲突和回滚范围。
- **快速反馈**：CI < 10 分钟，失败立即通知。
- **分层测试**：单元 → 集成 → E2E → 性能，逐步深入。
- **安全左移**：SAST (SonarQube)、DAST、SCA (Dependabot)、Secret 扫描 (TruffleHog)。
- **镜像签名**：Cosign + Sigstore，确保供应链安全。
- **不可变产物**：一次构建，多环境复用同一镜像。
- **蓝绿/金丝雀部署**：降低发布风险。
- **自动回滚**：监控异常自动回滚。
- **环境隔离**：Dev/Staging/Prod 分离，Prod 需审批。

## 5. GitOps 工作流
- **声明式**：所有配置以 YAML 形式存在 Git。
- **自动同步**：ArgoCD/Flux 检测 Git 变更，自动同步到 K8s。
- **自愈**：集群状态偏离 Git 时自动修正。
- **回滚**：`git revert` 即可回滚。
- **审计**：Git 历史即审计日志。

## 6. 安全左移 (Shift Left)
- **SAST**：静态代码分析（SonarQube、Semgrep）。
- **DAST**：动态应用扫描（OWASP ZAP）。
- **SCA**：软件成分分析（Dependabot、Snyk）。
- **Secret 扫描**：防止密钥泄露（TruffleHog、GitLeaks）。
- **IaC 扫描**：Terraform 安全（tfsec、checkov）。
- **容器镜像扫描**：Trivy、Grype。
- **SBOM 生成**：软件物料清单，供应链透明。

## 7. DORA 指标
- **部署频率 (Deployment Frequency)**：每天/每周/每月部署几次。
- **变更前置时间 (Lead Time for Changes)**：从提交到生产的时间。
- **变更失败率 (Change Failure Rate)**：部署导致故障的比例。
- **故障恢复时间 (MTTR)**：从故障到恢复的时间。

## 8. 常见 CI/CD 错误
- 流水线太慢（>30 分钟），开发者失去耐心。
- 没有自动化测试，直接部署。
- 生产环境无审批，直接发布。
- 密钥写在代码中。
- 不做回滚方案。
- 环境不一致（"在我机器上能跑"）。

## 9. 学习资源
- GitHub Actions 文档：https://docs.github.com/actions
- GitLab CI 文档：https://docs.gitlab.com/ee/ci/
- ArgoCD 文档：https://argo-cd.readthedocs.io/
- DEV Community：CI/CD Pipeline Best Practices 2026
- Nucamp：CI/CD Pipelines in 2026
- CloudCops Resources：CI/CD Pipeline Best Practices 2026
