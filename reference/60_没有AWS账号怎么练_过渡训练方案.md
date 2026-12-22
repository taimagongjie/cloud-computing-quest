# 没有 AWS 账号怎么练 —— 过渡训练方案

> 写于 2026-12-01
> 你的处境：**已确定能去济南打省赛（AWS 方向），但学校不给世赛平台练习账号、没有 AWS Academy、你本人没有任何银行卡。**
> 目标：在拿不到真 AWS 账号的前提下，把能练的练到极限，把不能练的提前识别出来。

---

## 一、先说三个硬事实（这些是核过的，不是猜的）

### 事实 1：AWS 注册，无论免费还是付费，**都必须先绑支付方式**

官方原文：「您必须先添加有效的支付方式才能继续注册」「需要有效的付款方式才能完成账户激活」。

→ **"有免费额度" ≠ "能免绑卡注册"**。网上大量教程把这两件事混了。

### 事实 2：国际站**明确不接受人民币借记卡**

官方文档原话：**"Chinese yuan debit cards are not supported at this time."**
（来源：`docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/manage-payment-cny.html`）

→ 银联单标借记卡、以及中行/工行的 Visa/Mastercard **借记卡**，都不在官方支持范围。官方只认**人民币信用卡**（银联信用卡也算）。
→ 社区 2025–2026 实测：风控收紧后用储蓄卡直接注册国际站的老教程基本被拒。

### 事实 3：**AWS 中国区有 12 个月免费套餐，且只收人民币**

- 官方中文页写明：**「AWS 中国区域：免费使用 40 余种核心云服务产品，长达 12 个月」**
- 中国区定价页原文：「**人民币是中国大陆区域接受的唯一币种**」
- 付款渠道：「目前支持通过**企业网上银行和电汇**进行在线支付」

→ **这是唯一"不需要国际信用卡"的真 AWS 通道。**
→ 但有个未知数：**个人（非企业）能不能注册 AWS 中国区账号，官方页面没写清，社区说法互相矛盾**（有说中国区只支持企业账户、个人难过审）。**这一条必须你亲自打电话确认**。

> ⚠️ 补充：你手上那份 2019 年山东省选拔赛样题，赛题里的文件下载地址是
> `https://cstorfs.s3.cn-northwest-1.amazonaws.com.cn/skills/server`
> —— `cn-northwest-1` 就是 **AWS 中国宁夏区**。
> 这说明**省赛历史上确实用过 AWS 中国区**。如果这次还是中国区，那中国区账号才是"对口"的，而不是国际站。
> **这条线索值得你去问教练/组委会确认：省赛用的是国际站还是中国区？**

---

## 二、三条腿走路（不要指望一条）

```
腿 1（今天就能做）    AWS Educate          零卡，但只是引导式实验，不是自由账号
腿 2（本周打电话）    AWS 中国区个人注册    唯一"无国际信用卡"的真 AWS 通道，需确认
腿 3（从今天起持续）  本地 IaC + 文档训练   练语法、练架构、练查文档 —— 这是世赛的真考点
```

---

## 三、腿 1：AWS Educate（今天就注册，10 分钟）

### 为什么它能用

官方 FAQ 原文（已核实）：
- **「open to any individual, regardless of where they are in their education…」** → **不经过学校，个人就能注册**
- **13 岁起**即可
- **只要一个邮箱**
- **No credit card needed**（无需信用卡）
- 18 岁以上用 AWS Builder ID；**18 岁以下注册后直接设密码**

### 怎么注册

1. 打开 https://aws.amazon.com/education/awseducate/
2. 点 **Join AWS Educate** / Sign up
3. 用邮箱注册（建议用常用邮箱，后面登录都用它）
4. 填基本信息 → 选兴趣方向（Cloud Computing / Architecture）
5. 进入 Learner Portal，从课程列表里挑带 lab 的课

### 它给你什么（诚实版）

| 有 | 没有 |
|---|---|
| EC2、VPC、S3、RDS、Cloud Operations 的**引导式实验** | ❌ 一个能自由开资源的真实 AWS 账号 |
| 课程 1–3 小时一节，有步骤指引 | ❌ 自由建任意架构 |
| 零卡、零费用、随时重开 | ❌ 拿到 Access Key 自己写 Terraform |

> ⚠️ **一个必须说清的疑点**：Educate 的 FAQ 里把实验称为 **"simulation labs"**（仿真实验）。
> 这可能是"真 AWS 控制台 + 限时沙盒"，也可能是"纯模拟界面"。
> **官方没有明确写清，我没能核实。** 你注册进去第一件事就是确认这一点：
> **实验里能不能自己新建一个 VPC？** 能 → 价值极大；只能按步骤点 → 价值有限，当熟悉界面用。

### 心态定位

把 Educate 当**"熟悉 AWS 控制台长什么样 + 走通一遍标准流程"**的工具，不要指望它替代真账号。

---

## 四、腿 2：AWS 中国区（本周打电话，这是唯一可能彻底解决的路）

### 为什么值得打这个电话

| 对比项 | 国际站 | **AWS 中国区** |
|---|---|---|
| 支付方式 | 人民币**信用卡**（借记卡明确不支持） | **人民币，企业网银/电汇** |
| 是否需要国际信用卡 | ✅ 需要 | ❌ **不需要** |
| 免费额度 | $200 / 6 个月 | **40+ 种核心服务，12 个月** |
| 个人能否注册 | 能（但需信用卡） | **【未核实】社区说法矛盾** |

### 你要问的三句话

打 AWS 中国官网（amazonaws.cn）首页公布的销售/支持热线，问：

1. **「我是个人，不是企业，能不能注册 AWS 中国区（宁夏/北京）账号？」**
2. **「个人注册的话，付款方式除了企业网银和电汇，还接不接受个人银行卡/支付宝？」**
3. **「新的个人账号能不能享受那个『40 余种核心服务免费 12 个月』的套餐？」**

如果三个都"可以"，**这就是你彻底解决问题的路**——不需要任何国际信用卡。

> 如果答案是不能个人注册，那这条腿就断了，直接跳到腿 3。

### 另一个可考虑的合规选项：家长的卡

如果家里有人有**银联信用卡**（注意：是信用卡，不是储蓄卡），这是国际站最快能开的路。
- 官方支持银联信用卡，人民币计费
- 免费计划 $200 / 6 个月内足够把世赛涉及的服务全点一遍
- **从第一天就设 Zero spend budget（零支出预算）**，并每两周看一次 Billing

> ❌ **绝对不要走的路**：网上"代开 AWS 账号""共享 AWS 账号""虚拟信用卡注册"。
> 省级比赛用这种账号，一旦被查出，**是资格问题，不是技术问题**。不值得。

---

## 五、腿 3：本地 IaC + 文档训练（这条最能救你，也最容易被低估）

### 5.1 为什么这条腿重要：世赛允许联网查文档

已核实的世赛规则里有一条对你极其有利：

> **云计算是世赛唯一一个"联通互联网实时比赛"的赛项**——允许现场查官方文档。
> 考的是"**会查、会做**"，不是背书。

这意味着：**"在 AWS 文档里 30 秒内找到正确参数"本身就是考点**。而这个能力，**不需要账号也能练到满级。**

### 5.2 LocalStack 能练什么、不能练什么（必须记清，否则会学错）

**能用（免费 Hobby 档，需 Auth Token）**：

| 服务 | 能练到什么 |
|---|---|
| **CloudFormation** | ✅ 模板语法、依赖关系、输出、嵌套栈——**这是最值钱的** |
| **IAM** | ✅ Policy 语法、最小权限推理、角色信任策略结构 |
| **S3** | ✅ 桶策略、生命周期、版本控制、静态托管规则 |
| **DynamoDB** | ✅ 表设计、GSI/LSI、容量模式 |
| **Lambda** | ✅ 函数配置、事件源映射、层 |
| **SQS / SNS / Step Functions** | ✅ 队列/主题/状态机编排 |
| **CloudWatch** | ✅ 指标、告警规则定义、日志组结构 |
| **KMS** | ✅ 密钥策略 |
| EC2 | ⚠️ **仅控制面 mock，不起真 VM** |

**不能用（这是硬边界）**：

| ❌ 不支持 | 后果 |
|---|---|
| **ELB** | 练不了负载均衡器、监听器、目标组、健康检查 |
| **Auto Scaling** | 练不了启动模板、扩缩策略、目标追踪 |
| **RDS** | 练不了托管的数据库实例、参数组、只读副本 |
| **ECS / ECR / EKS** | 练不了容器编排 |
| 状态持久化 | 容器一停，资源全没 |

> **对照你的赛项**：省赛/世赛考的是 VPC + EC2 + ELB + Auto Scaling + RDS + 监控。
> **其中 ELB、Auto Scaling、RDS 这三块 LocalStack 恰恰不支持**，而它们正是"业务部署"和"高可用"的核心。
> **所以：LocalStack 只能帮你练到"环境创建"里的网络和 IAM 部分，练不了"业务部署"的主体。这一点必须认。**

### 5.3 具体练法（不需要 AWS 账号）

#### 练法 A：AWS CLI 语法肌肉记忆

CLI 的 `--generate-cli-skeleton` 和 `--dry-run` 不需要真实权限就能告诉你"这个命令要哪些参数"：

```bash
# 装 AWS CLI 后（不需要配置有效凭据）
aws ec2 create-vpc --generate-cli-skeleton input
aws ec2 create-subnet --generate-cli-skeleton
aws elbv2 create-load-balancer --generate-cli-skeleton
aws autoscaling create-auto-scaling-group --generate-cli-skeleton
aws rds create-db-instance --generate-cli-skeleton

# 看某个服务的所有操作
aws ec2 help | head -50
aws elbv2 help
```

**为什么这个能练**：世赛是平台自动评分，**用 CLI/API 做的操作比控制台点更"可被判分"**。而且参数名记熟了，考场上不会卡。

**目标**：能默写出下面这几条命令的完整参数
```bash
aws ec2 create-vpc --cidr-block 10.0.0.0/16
aws ec2 create-subnet --vpc-id <> --cidr-block 10.0.1.0/24 --availability-zone <>
aws ec2 create-security-group --group-name web-sg --description "web" --vpc-id <>
aws ec2 authorize-security-group-ingress --group-id <> --protocol tcp --port 80 --cidr 0.0.0.0/0
aws elbv2 create-target-group --name tg --protocol HTTP --port 80 --vpc-id <> --health-check-path /health
aws autoscaling create-auto-scaling-group --auto-scaling-group-name asg --min-size 1 --max-size 4 --desired-capacity 2 --launch-template <> --target-group-arns <>
aws rds create-db-instance --db-instance-identifier db1 --db-instance-class db.t3.micro --engine mysql
```

#### 练法 B：CloudFormation 模板（LocalStack 能真跑）

写一套完整的三层架构模板，在 LocalStack 上验证语法和依赖：

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: WSC Cloud - VPC + 子网 + 安全组 + 实例
Parameters:
  KeyName: { Type: AWS::EC2::KeyPair::KeyName }
Resources:
  VPC:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: 10.0.0.0/16
      EnableDnsSupport: true
      EnableDnsHostnames: true
      Tags: [{ Key: Name, Value: wsc-vpc }]

  PublicSubnet1:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.1.0/24
      AvailabilityZone: !Select [0, !GetAZs '']
      MapPublicIpOnLaunch: true
      Tags: [{ Key: Name, Value: public-1a }]

  PublicSubnet2:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.2.0/24
      AvailabilityZone: !Select [1, !GetAZs '']
      MapPublicIpOnLaunch: true
      Tags: [{ Key: Name, Value: public-1b }]

  InternetGateway:
    Type: AWS::EC2::InternetGateway

  VPCGatewayAttachment:
    Type: AWS::EC2::VPCGatewayAttachment
    Properties:
      VpcId: !Ref VPC
      InternetGatewayId: !Ref InternetGateway

  PublicRouteTable:
    Type: AWS::EC2::RouteTable
    Properties: { VpcId: !Ref VPC }

  DefaultRoute:
    Type: AWS::EC2::Route
    DependsOn: VPCGatewayAttachment
    Properties:
      RouteTableId: !Ref PublicRouteTable
      DestinationCidrBlock: 0.0.0.0/0
      GatewayId: !Ref InternetGateway

  WebSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: web sg
      VpcId: !Ref VPC
      SecurityGroupIngress:
        - { IpProtocol: tcp, FromPort: 80,  ToPort: 80,  CidrIp: 0.0.0.0/0 }
        - { IpProtocol: tcp, FromPort: 443, ToPort: 443, CidrIp: 0.0.0.0/0 }

Outputs:
  VpcId: { Value: !Ref VPC }
  PublicSubnets: { Value: !Join [',', [!Ref PublicSubnet1, !Ref PublicSubnet2]] }
```

在 LocalStack 上验证：

```bash
aws --endpoint-url=http://localhost:4566 cloudformation deploy \
  --template-file vpc.yaml --stack-name wsc-vpc
aws --endpoint-url=http://localhost:4566 cloudformation describe-stacks --stack-name wsc-vpc
aws --endpoint-url=http://localhost:4566 cloudformation validate-template --template-body file://vpc.yaml
```

> **这就是"环境创建"模块的核心能力**：拿到任务书的文字要求 → 立刻写出对应模板 → 语法一次过。
> LocalStack 能完整验证这一步。

#### 练法 C：Terraform（比 CloudFormation 更通用）

Terraform 的 AWS provider 语法和真 AWS 完全一致，只有 endpoint 指向不同：

```hcl
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
  endpoints {
    ec2 = "http://localhost:4566"
    s3  = "http://localhost:4566"
    iam = "http://localhost:4566"
  }
}

resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  tags = { Name = "wsc-vpc" }
}
```

```bash
terraform init && terraform plan && terraform apply -auto-approve
terraform destroy -auto-approve
```

> **反复 `apply` / `destroy`** 是世赛"环境创建"最对口的训练——
> 因为比赛就是"给你一段要求，你从零建出来"。

#### 练法 D：文档查速训练（这条最被低估）

世赛允许联网查文档。所以你可以练这个：

| 训练项 | 怎么做 | 目标 |
|---|---|---|
| 找参数 | 给一个需求（如"建一个跨 2 AZ 的 ALB，健康检查路径 /health，间隔 15 秒"），**限时 60 秒**在 AWS 文档里找到对应的 CLI 参数名 | 60 秒内找到 |
| 找限制 | "同一区域能建多少个 VPC？" / "ALB 健康检查最小间隔是多少？" | 30 秒内找到官方 Quotas 页 |
| 找排错 | 给一个报错原文，在文档里找到原因 | 2 分钟内定位 |

**工具**：把 `docs.aws.amazon.com` 加入浏览器书签，练熟搜索框（文档站搜索比 Google 快）。

### 5.4 国内云概念映射表（有真云手感，但不是 AWS）

如果连 Educate 的实验也不够用，可以用国内云练**概念**。但必须清楚：**界面和 API 完全不同，只能练"道理"，练不了"操作"。**

| AWS | 阿里云 | 腾讯云 | 华为云 | 概念是否一致 |
|---|---|---|---|---|
| VPC | VPC | VPC | VPC | ✅ 一致 |
| Subnet | 交换机 vSwitch | 子网 | 子网 | ✅ 一致 |
| Security Group | 安全组 | 安全组 | 安全组 | ✅ 一致（注意：AWS 安全组有状态，阿里云也是） |
| NACL | 网络 ACL | 网络 ACL | 网络 ACL | ✅ 一致（无状态） |
| Internet Gateway | 互联网网关 | 互联网网关 | 互联网网关 | ✅ 一致 |
| NAT Gateway | NAT 网关 | NAT 网关 | NAT 网关 | ✅ 一致 |
| EC2 | ECS | CVM | ECS | ✅ 概念一致，术语不同 |
| ELB / ALB | SLB / ALB | CLB / ALB | ELB | ✅ 一致 |
| Auto Scaling | 弹性伸缩 ESS | 弹性伸缩 AS | 弹性伸缩 AS | ✅ 一致 |
| RDS | RDS | TencentDB | RDS | ✅ 一致 |
| S3 | OSS | COS | OBS | ✅ 一致 |
| IAM | RAM | CAM | IAM | ✅ 一致 |
| CloudWatch | 云监控 | 云监控 | 云监控 | ✅ 一致 |
| ElastiCache (Memcached/Redis) | 云数据库 Redis/Tair | 云数据库 Redis | DCS | ✅ 一致 |
| EFS | NAS | CFS | SFS | ✅ 一致 |
| Lambda | 函数计算 FC | 云函数 SCF | FunctionGraph | ✅ 一致 |

> **能迁移的**：架构怎么设计、子网怎么划、安全组怎么最小化、负载均衡怎么配健康检查、ASG 怎么定策略、缓存放哪、共享存储放哪。
> **不能迁移的**：控制台长什么样、CLI 命令怎么写、IAM policy 的 JSON 语法（每家都不同）。

**国内云门槛（对中职学生要注意的坑）**：

| 平台 | 门槛 | 中职学生的坑 |
|---|---|---|
| 阿里云「云工开物」 | 支付宝实名 + **学信网学籍校验** | ⚠️ **中职学籍通常不在学信网**（学信网主要覆盖高等教育），学生认证可能过不了 |
| 腾讯云「云+校园」 | 学生认证 | 同上 |
| 华为云学堂 | 身份证实名 | 学生认证可能受限，但部分免费实验只需实名 |
| **普通个人账号** | 只需**身份证实名 + 支付宝/微信** | ✅ 这条路最简单，但**要花钱**（轻量服务器约 25 元/月起） |

> **务实建议**：先去试阿里云「云工开物」的学生认证，用中职学生证/在校证明试试能不能过。
> 过不了就退到"普通个人账号 + 最便宜的按量付费"——但你要先解决支付问题。

---

## 六、世赛三模块逐项的"无账号练法"（诚实边界）

| 模块 | 无账号能练到什么程度 | 怎么练 | 缺什么 |
|---|---|---|---|
| **一、公有云环境创建**<br>（VPC/子网/路由/网关/安全组/实例） | **70%** | CloudFormation/Terraform 模板 + LocalStack 验证 + CLI 参数默写 + 文档查速 | 控制台操作手感；真实安全组有状态行为 |
| **二、公有云业务部署**<br>（ELB/ASG/RDS/缓存/共享存储/应用启动） | **35%** | 架构设计（画图 + 写文档）+ 配置参数从文档里抄准 + 启动脚本（User-Data）写法 | **ELB/ASG/RDS 本地无法模拟**，这是最大缺口 |
| **三、公有云综合运维**<br>（监控/告警/故障排除/成本） | **50%** | 故障树推理训练（见下表）+ CloudWatch 告警规则定义 + 文档查排错 | 真实故障现象观察 |
| **工作组织与管理**（10%，白送分） | **100%** | 见下方"白送分清单" | 无 |

### 6.1 故障排除怎么无账号练（这块价值最高）

世赛的"故障排除"是核心模块。你可以用**纯推理**练：

**做法**：写一张故障树，把每个现象的排查顺序固化下来。

| 现象 | 排查顺序（按这个顺序查，不要跳） | 对应 AWS 配置点 |
|---|---|---|
| 实例连不上 / 超时 | ① 安全组入站规则 ② 子网路由表有没有 0.0.0.0/0 → IGW ③ NACL ④ 实例有没有公网 IP / 是否在私有子网且有 NAT ⑤ OS 内防火墙（firewalld/iptables） | SG / RouteTable / NACL / EIP / NAT |
| 实例连不上 / 拒绝连接 | ① 服务起没起（systemctl status）② 服务监听 127.0.0.1 还是 0.0.0.0 ③ 安全组端口开没开 | Service / SG |
| ALB 返回 503 | ① 目标组里有没有健康实例 ② 健康检查路径是否返回 200 ③ 后端安全组是否放行 ALB 的 SG ④ 健康检查间隔/超时/阈值 ⑤ 子网是否有足够 IP | TargetGroup / SG / Subnet |
| ALB 返回 502 | ① 后端应用崩了 ② 端口不对 ③ 后端返回非法响应 | TargetGroup / App |
| ALB 返回 504 | ① 后端处理超时 ② 安全组丢包 ③ 目标组超时设置过短 | TargetGroup / SG |
| ASG 扩不起来 | ① 启动模板的 AMI/实例类型是否可用 ② 子网容量 ③ 配额限制 ④ IAM 实例配置文件缺失 ⑤ 扩展策略是否触发 | LaunchTemplate / Quota / IAM |
| 实例启动后应用没起来 | ① User-Data 有没有语法错误 ② 看 `/var/log/cloud-init-output.log` ③ 是不是在等网络导致顺序错 ④ 包源能不能访问 | UserData |
| RDS 连不上 | ① 安全组 ② 子网组（DB Subnet Group）是否覆盖多 AZ ③ 公开访问是否开启 ④ 参数组 | SG / SubnetGroup / ParamGroup |
| 跨 AZ 不通 | ① 路由表是否关联到两个子网 ② NACL 是否两 AZ 都放行 ③ 安全组（跨 AZ 同 SG 通常没事） | RouteTable / NACL |
| IAM 权限不足 | ① 是身份策略还是资源策略 ② 有没有显式 Deny ③ 是不是缺 AssumeRole ④ 边界策略 | IAM Policy |

**训练法**：每天随机挑 3 条，**不看答案**口述排查顺序，然后对照文档验证。
这个练法**完全不需要 AWS 账号**，而且是考场上最省时间的能力。

### 6.2 白送分清单（"工作组织和管理"10%）

权重表里明确有 10% 是"工作组织和管理"，这部分是**纯规范动作，不需要账号也能设计好**：

- [ ] 所有资源按赛题要求**精确命名**（大小写、连字符、前后缀都要对）
- [ ] 所有资源打上**要求的标签**（Name / Project / Environment / Owner）
- [ ] 完成后**清理临时资源**（这是明确的给分项）
- [ ] 按顺序操作，不返工
- [ ] 保留必要截图（如果赛题要求）
- [ ] 时间分配：先做"必定得分"的，再做"难但分高"的

> **把这 10% 当免费分拿**。很多人丢在这里，不是不会技术。

---

## 七、如果省赛在 12 月 20 日（只剩 19 天）的倒排

> 你说时间不确定（12 月 20 或 2 月）。**按最早的准备，晚到也不亏。**

| 天 | 做什么 | 产出 |
|---|---|---|
| **今天** | ① 注册 AWS Educate ② 给教练/组委会打电话确认两件事：**省赛具体日期** + **用国际站还是中国区** | 两个确定答案 |
| **今天** | 打 AWS 中国区销售热线，问个人能否注册 | 能不能拿到真账号的答案 |
| **D1–D2** | 装 AWS CLI；练 `--generate-cli-skeleton`，把 8 条核心创建命令的参数背熟 | 能默写命令 |
| **D2–D3** | 装 LocalStack（要 Auth Token）；跑通 CloudFormation vpc.yaml | 本地能 deploy 成功 |
| **D3–D5** | 写完整三层架构模板（VPC+2子网+IGW+路由+SG+实例+输出） | 模板一次 validate 通过 |
| **D5–D7** | 刷 AWS Educate 的 EC2/VPC/S3/RDS 实验，**边做边截图记界面** | 熟悉控制台布局 |
| **D7–D9** | 故障树 10 条口述训练，每条 2 分钟 | 能脱口而出排查顺序 |
| **D9–D11** | 文档查速训练（限时 60 秒找参数），每天 20 题 | 查文档速度上来 |
| **D11–D13** | 用 Terraform 在 LocalStack 上 apply/destroy 三轮 | 环境创建流程肌肉记忆 |
| **D13–D15** | 全流程默演：拿一份省赛样题（`55_省赛真题手把手通关手册.md`），**不看教程**写出所有操作步骤 | 完整操作清单 |
| **D15–D17** | 补缺口：ELB/ASG/RDS 的配置参数**从文档里抄准**（这三块只能靠背参数） | 参数表 |
| **D17–D19** | 白送分清单逐项过一遍 + 时间分配演练 | 不丢规范分 |

> 如果实际是 2 月，把上面每个阶段拉长 2–3 倍，并且在 D19 之后加"每两天做一次限时全流程默演"。

---

## 八、不能自欺的清单（没有真 AWS 一定练不出来的）

必须清楚这些，否则考场上会慌：

| 能力 | 为什么练不出来 | 补救 |
|---|---|---|
| **控制台鼠标操作速度** | 没有界面就没有肌肉记忆 | AWS Educate 实验里尽量多点；看 AWS 官方操作视频时**跟着点空屏** |
| **ELB / ASG / RDS 的真实行为** | LocalStack 不支持 | 背参数 + 背故障树 + 看文档里的行为说明 |
| **安全组"有状态"、NACL"无状态"的手感** | 模拟不了 | 背定义 + 背典型故障现象 |
| **多 AZ 故障域** | 一台电脑永远是单点 | 理解概念 + 会画图讲清 |
| **账单 / 成本控制** | 没有账号就没有账单 | 读 AWSome / Well-Architected 的成本支柱 |
| **世赛平台本身的评分接口** | 只有赛场上有 | 只能靠赛前适应时间 |

**结论：你能练到 60–70% 的水平，剩下的 30–40% 只能到赛场上补。**
所以策略应该是：**把能练的部分练到 100% 熟（不让它在考场上耗时间），给不能练的部分留出容错时间。**

---

## 九、本周具体行动（7 条，照做）

- [ ] 1. 注册 AWS Educate（https://aws.amazon.com/education/awseducate/），进第一个 lab，确认"能不能自己建 VPC"
- [ ] 2. 问教练/组委会：**省赛确切日期**、**用 AWS 国际站还是中国区**
- [ ] 3. 打 AWS 中国区销售热线，问个人能否注册 + 付款方式
- [ ] 4. 装 AWS CLI（`winget install Amazon.AWSCLI`），跑 `aws ec2 create-vpc --generate-cli-skeleton`
- [ ] 5. 注册 https://app.localstack.cloud 拿 Auth Token，起 LocalStack，验证 `/health`
- [ ] 6. 把 `docs.aws.amazon.com` 加书签，练一次"60 秒内找到 ALB 健康检查间隔参数"
- [ ] 7. 把上面第六节的**故障树 10 条**抄到错题本第一页

---

## 十、参考与来源

| 事实 | 来源 | 状态 |
|---|---|---|
| AWS 注册必须先绑支付方式 | https://aws.amazon.com/cn/getting-started/how-to-create-aws-account | 已核实（官方原文） |
| 人民币**借记卡不支持**，只认信用卡 | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/manage-payment-cny.html | 已核实（官方原文 "Chinese yuan debit cards are not supported at this time."） |
| 支持中国银联信用卡 | https://aws.amazon.com/cn/about-aws/whats-new/2025/02/china-unionpay-credit-card-create-aws-account/ | 已核实 |
| **AWS 中国区 40+ 服务免费 12 个月** | https://aws.amazon.com/cn/getting-started/how-to-create-aws-account （页内"免费体验中心"） | 已核实（官方中文页） |
| 中国区只收人民币，付款走企业网银/电汇 | https://www.amazonaws.cn/pricing/ | 二手（官方页原文，但 amazonaws.cn 本机不可达，经收录读取） |
| **个人能否注册 AWS 中国区** | — | **未核实**（社区说法矛盾）→ 必须打电话 |
| **AWS Educate 对个人开放、13+、只要邮箱、无需卡** | https://aws.amazon.com/education/awseducate/ + https://www.awseducate.com/registration/s/learner-faqs | 已核实（官方 FAQ 原文 "open to any individual"） |
| Educate 的实验是 "simulation labs" | 同上 FAQ | 已核实字面，**但"能否自由建资源"未核实** → 注册后自己确认 |
| LocalStack Hobby 不支持 ELB/ASG/RDS/ECS/EKS | LocalStack 官方定价与功能对比表 | 已核实 |
| 世赛云计算允许联网实时比赛 | 第 48 届世赛报道 | 已核实 |
| 省赛历史使用 AWS 中国区（cn-northwest-1） | 本地 `54.云计算.pdf` 赛题原文下载地址 | 已核实（赛题原文） |
