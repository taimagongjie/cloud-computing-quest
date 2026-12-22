# 考场速查表 · AWS 一页纸（比赛时开这页）

## 1 · 服务选型速记（选择题/方案题必用）

| 场景 | 选什么 |
|---|---|
| 放静态文件/网站/备份 | **S3** |
| EC2 挂盘（系统盘/数据盘） | **EBS** |
| 多台机器共享文件 | **EFS** |
| 七层 HTTP 负载均衡 | **ALB** |
| 四层 TCP 超低延迟 | **NLB** |
| 机器临时身份访问其他服务 | **IAM 角色**（不要用 Access Key） |
| 数据库要高可用 | **RDS 多可用区** |
| 读压力大 | **RDS 只读副本** |
| 无服务器跑代码 | **Lambda** |
| 基础设施用代码建 | **CloudFormation** |
| Web 攻击防护 | **WAF** |
| 数据加密 | **KMS** |
| 域名解析 | **Route 53** |
| 内容加速 | **CloudFront** |

## 2 · 易混对比（评分爱挖这个）

| 对比 | 一句话 |
|---|---|
| 安全组 vs NACL | SG：实例级·有状态·只放行；NACL：子网级·无状态·可拒绝·按编号顺序 |
| 公有子网 vs 私有子网 | 路由表里有没有 `0.0.0.0/0 → IGW`；私有出网走 NAT |
| IAM 用户 vs 角色 | 用户给"人"长期用；角色给"服务"临时用，更安全 |
| ALB vs NLB | 应用层(HTTP) vs 传输层(TCP) |
| S3 vs EBS vs EFS | 对象存储 vs 块存储(单机) vs 共享文件(多机) |
| 多 AZ vs 只读副本 | 故障转移(写) vs 分摊读压力 |

## 3 · 高频 CLI 速查

```bash
aws sts get-caller-identity          # 我是谁（必配好 CLI 先跑这个）
aws ec2 describe-instances           # 列实例（加 --query 提取 IP）
aws ec2 start-instances --instance-ids i-xxx
aws ec2 stop-instances --instance-ids i-xxx
aws ec2 create-snapshot --volume-id vol-xxx
aws ec2 describe-security-groups     # 查安全组规则
aws s3 ls / aws s3 cp 本地 s3://桶/   # S3 三件套
aws iam list-users
aws cloudwatch describe-alarms
aws logs tail /aws/lambda/函数名 --follow   # 看 Lambda 日志
```

## 4 · 排错思路（机器连不上 / 报错先看这）

| 症状 | 按顺序查 |
|---|---|
| SSH 连不上 | ①安全组 22 是否放行 ②用的密钥对对不对 ③实例是不是公网 IP ④.pem 权限收紧 |
| 网页打不开 | ①安全组 80 放行了吗 ②nginx 装了吗（用户数据跑了吗，看 `/var/log/cloud-init-output.log`）③实例状态 running 吗 |
| S3 打不开(403) | ①"阻止公共访问"关了吗 ②桶策略 Effect=Allow GetObject 吗 |
| ALB 502/504 | ①目标组健康检查 ②后端 80 端口通吗 ③安全组允许 ALB 访问吗 |
| RDS 连不上 | ①安全组 3306 来源是不是 web-sg ②公开访问=否（要从 VPC 内连）③端点写对没 |
| 告警邮件收不到 | **SNS 订阅确认邮件点了吗**（最高频坑） |
| Lambda 报错 | 看 CloudWatch Logs 里函数的日志组 |

## 5 · 故意干扰应对（世赛特色）

| 干扰手法 | 应对 |
|---|---|
| 杀你的实例 | 伸缩组会自动拉新——先确认 AS 在，没有就重建启动模板 |
| 改乱配置 | 有 CloudFormation 堆栈就重推一遍；没有就按任务书逐项恢复 |
| 塞满磁盘 | `df -h` 找大文件删；S3 生命周期清理旧版本 |
| 断网 | 等恢复，先做不依赖网的部分，**别干等** |
| 权限突然没了 | 查 IAM 策略是否被改，恢复 Action/Resource |

## 6 · 交卷前自查清单（逐条过，一条都别省）

- [ ] VPC/子网/路由表名称规范（带 Name 标签）
- [ ] 安全组只开必要端口（22 限源、80 全开）
- [ ] EC2 页面访问有内容、SSH 可连
- [ ] S3 版本控制/策略/网站端点三项都配了
- [ ] ALB 健康检查全 healthy、AS 期望容量对
- [ ] RDS 备份期 7 天、rds-sg 只开 3306
- [ ] 告警绑定 SNS 且订阅已确认
- [ ] Lambda 部署过且 Test 通过
- [ ] **所有资源都打了 Name 标签**（评分按标签找）
- [ ] 没用完的资源该删删（省成本也是评分点）
