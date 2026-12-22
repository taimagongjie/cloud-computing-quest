# Lab 3: AWS VPC 核心基础设施实验

> 此实验需要真实 AWS 账号（Free Tier 即可），无法在本地 Docker 运行。
> 请先完成 AWS 账号注册（见 `52_AWS免费资源薅羊毛.md`），配置 `aws configure`。

## 前置条件
1. AWS 账号已注册并登录
2. AWS CLI 已安装并配置：`aws configure`
3. Terraform 已安装：https://developer.hashicorp.com/terraform/downloads

## 启动步骤
```bash
cd D:\Desktop\云计算_备赛资料大全\实战环境\lab3-aws-vpc

# 1. 初始化 Terraform
terraform init

# 2. 查看计划
terraform plan

# 3. 应用创建资源
terraform apply

# 4. 查看输出
terraform output
```

## 验证清单
- [ ] VPC 创建成功 (10.0.0.0/16)
- [ ] 2 个公有子网 + 2 个私有子网（跨 2 个 AZ）
- [ ] Internet Gateway 已附加
- [ ] NAT Gateway 已创建（私有子网出网）
- [ ] Web 安全组：放行 80/443/22
- [ ] DB 安全组：仅放行 3306 来自 Web SG

## 销毁资源（避免扣费）
```bash
terraform destroy
```

## 对应赛题考点
- 省赛：VPC 网络拓扑设计
- 国赛：多 AZ 部署、公私网隔离
- 世赛：Day1 云基础设施搭建（40 分）
