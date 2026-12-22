# Terraform IaC 基础设施即代码（2026，ELI5）

## 1. 什么是 Terraform
**ELI5**：用代码描述"我想要什么基础设施"，Terraform 自动帮你创建/修改/删除。像用 Excel 表格描述"我要 3 台服务器 + 1 个负载均衡"，点一下就自动建好，再点一下就全拆掉。

## 2. 核心概念
- **Provider**：插件，连接云厂商 API（AWS/Azure/GCP/阿里云）。
- **Resource**：云资源（aws_instance、aws_vpc、aws_s3_bucket）。
- **Data Source**：查询已有资源的信息。
- **Variable**：输入参数（变量）。
- **Output**：输出值（如 IP 地址、ID）。
- **State**：状态文件，记录当前资源状态（terraform.tfstate）。
- **Module**：可复用的代码块（如 VPC 模块、EC2 模块）。
- **Workspace**：环境隔离（dev/staging/prod）。

## 3. 基本命令
```bash
terraform init     # 初始化，下载 provider
terraform plan    # 预览变更（不执行）
terraform apply   # 执行变更
terraform destroy # 销毁所有资源
terraform validate # 语法验证
terraform fmt     # 格式化代码
```

## 4. 最佳实践 (2026)
### 4.1 State 管理
- **远程 State**：S3 + DynamoDB（AWS）、Azure Blob、GCS，不要把 state 提交到 Git。
- **State 锁定**：防止并发修改（DynamoDB Lock）。
- **State 加密**：静态加密 + 传输加密。
- **一个环境一个 State**：dev/staging/prod 分离，避免误操作。

### 4.2 模块设计
- **小模块**：每个模块做一件事（VPC、EC2、RDS）。
- **组合模块**：用根模块组合子模块。
- **版本锁定**：`source = "git::...?ref=v1.2.0"` 固定版本。
- **输入/输出清晰**：变量命名规范，output 提供必要信息。

### 4.3 代码组织
```
environments/
  dev/
    main.tf
    variables.tf
    terraform.tfvars
  prod/
    main.tf
    variables.tf
    terraform.tfvars
modules/
  vpc/
  ec2/
  rds/
```

### 4.4 安全
- **密钥管理**：不写入代码，用 AWS Secrets Manager / Vault / 环境变量。
- **tfsec / checkov**：IaC 安全扫描。
- **OIDC**：CI/CD 中用 OIDC 替代长期 Access Key。
- **Least Privilege**：Terraform 执行角色最小权限。

### 4.5 CI/CD 集成
- `terraform plan` 在 PR 中自动运行，review diff。
- `terraform apply` 在 merge 后自动执行。
- Drift 检测：定期 `terraform plan` 检测手动修改。
- 测试：Terratest（Go 测试框架）。

## 5. OpenTofu (开源分支)
- 2023 年 HashiCorp 改为 BSL 许可证，社区 fork 为 OpenTofu（MPL 2.0）。
- HCL 语法完全兼容，可无缝迁移。
- 适合：需要完全开源的团队。

## 6. 常见错误
- State 文件提交到 Git（泄露敏感信息）。
- 不锁定 provider 版本（升级导致破坏性变更）。
- 模块过大（难以维护）。
- 不做 drift 检测（手动修改被覆盖）。
- 用 workspace 管理环境（推荐目录分离）。

## 7. 学习资源
- HashiCorp Learn：https://developer.hashicorp.com/terraform/tutorials
- Terraform Up and Running (Brikman, 3rd ed.)
- Infrastructure as Code (Morris, 3rd ed.)
- Encore.dev：Terraform Best Practices 2026
- Citadel Cloud Management：Terraform Guide 2026
- OpenTofu：https://opentofu.org/
