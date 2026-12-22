# AWS 账号与环境搭建（从零开始）

## 1. 账号获取路径

### 1.1 AWS Free Tier（推荐入门）
- 官网：https://aws.amazon.com/free/
- 注册需要：邮箱、手机号、信用卡（预授权 1 美元，不扣费）。
- 免费额度：EC2 t2.micro 750h/月、EBS 30GB、S3 5GB、ELB 750h/月、15GB 出站流量，12 个月。
- 注意：超出免费额度会扣费，务必设置计费告警。

### 1.2 AWS Educate（学生/教育）
- https://aws.amazon.com/education/awseducate/
- 通过学校邮箱申请，可获得 AWS credits 与学习资源，无需信用卡。
- 适合学生备赛；审核 1-3 天。

### 1.3 中国区（cn-northwest-1 / cn-north-1）
- 赛题资源在 `cn-northwest-1`（宁夏），需单独账号（AWS 中国）。
- 注册：https://www.amazonaws.cn/
- 需要企业/个人实名；个人账号功能受限。
- 练习时可先用全球区，最终在宁夏区验证 User-Data 地址。

## 2. 注册步骤（全球区）
1. 打开 aws.amazon.com → Create an AWS Account。
2. 输入邮箱、密码、账号名。
3. 选择 Personal / Professional。
4. 填写地址与信用卡（预授权）。
5. 手机验证。
6. 选择 Basic Support（免费）。
7. 登录控制台。

## 3. 安全基线
- 启用 MFA（虚拟 MFA 应用：Google Authenticator/Authy）。
- 创建 IAM 用户，不要用 root 日常操作。
- 设置密码策略与访问密钥轮换。

## 4. IAM 配置
- 创建组：`Admins`（附加 AdministratorAccess）、`Developers`。
- 创建用户：`cli-user`，附加 `PowerUserAccess` + 自定义策略。
- 生成 Access Key（仅一次可见，妥善保存）。
- 最佳实践：使用 IAM Role 附加到 EC2，避免密钥写入实例。

## 5. AWS CLI 安装与配置
Windows (PowerShell):
```
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi
```
配置：
```
aws configure
# Access Key ID, Secret Access Key, region (us-east-1 或 cn-northwest-1), output json
```
验证：
```
aws sts get-caller-identity
```

## 6. 计费告警（必做）
- CloudWatch → Billing → Create Alarm → EstimatedCharges > 5 USD → SNS 邮件通知。
- 或 Budgets：每月预算 10 USD，80% 触发告警。

## 7. 区域选择
- 练习：`us-east-1`（免费资源最全）。
- 赛题资源：`cn-northwest-1`（宁夏）。
- 切换区域时注意资源不跨区域共享。

## 8. VPC 快速创建（控制台）
1. VPC → Create VPC → VPC and more（向导）。
2. 名称：`skill-vpc`；CIDR `10.0.0.0/16`。
3. AZ 数量 2；公有子网 2；私有子网 2。
4. NAT Gateways：In 1 AZ（省费）或每 AZ（高可用）。
5. VPC endpoints：S3 Gateway（可选）。
6. 创建。

## 9. EC2 启动模板
- AMI：Amazon Linux 2 或 Ubuntu 22.04。
- 实例类型：t2.micro / t3.micro（免费层）。
- 密钥对：新建并下载 .pem（妥善保存）。
- 网络：选择 VPC 与公有/私有子网。
- 安全组：SSH(22) 仅我的 IP；HTTP(80)/HTTPS(443) 来自 ALB SG。
- 高级详情 → User data：粘贴 user-data.sh。
- 存储：8GB gp3。

## 10. ELB + Auto Scaling
- Target Group：HTTP 80，健康检查路径 `/` 或 `/health`。
- ALB：面向互联网，监听 80/443。
- Launch Template：基于 EC2 配置。
- ASG：最小 2，期望 2，最大 4；跨 2 AZ；目标追踪 CPU 70%。

## 11. Memcached
- 在 EC2 上：`yum install memcached`；`systemctl start memcached`。
- 安全组放行 11211 仅 VPC 内。
- 应用连接：`memcached:11211`。

## 12. EFS
- 创建文件系统，挂载目标在每个 AZ 的子网。
- EC2 安装 nfs-utils，挂载：
```
sudo mount -t nfs4 -o nfsvers=4.1 fs-xxx.efs.region.amazonaws.com:/ /mnt/efs
```
- fstab 持久化。

## 13. 常见错误与排查
- User-Data 未执行：查看 `/var/log/cloud-init-output.log`。
- EC2 无法出网：检查子网路由表是否有 NAT/IGW。
- ALB 502：Target Group 健康检查失败，检查应用监听端口。
- EFS 挂载超时：安全组 2049 端口。

## 14. 成本控制技巧
- 不用时停止 EC2（EBS 仍计费，可删除）。
- 删除 NAT Gateway（按小时计费）。
- 使用 Free Tier 监控面板。
- 练习完立即清理资源（CloudFormation delete stack）。

## 15. 推荐 IaC（可选）
- CloudFormation / Terraform 一键创建 VPC+EC2+ALB+ASG，练习后一键销毁。
- 模板可保存在 `07_模板与脚本/`。
