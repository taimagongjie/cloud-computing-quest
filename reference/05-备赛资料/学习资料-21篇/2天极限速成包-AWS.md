# 2 天极限速成包 · AWS（世赛云计算省赛版）

> 适用：山东省职业技能大赛（世赛选拔）「云计算」赛项 · 2026-11 底开赛
> 前提：AWS 账号已能登录控制台 ✅
> 用法：**从头到尾照着敲，每做完一个模块勾掉自验清单**。卡住超过 10 分钟就跳过去做下一个，速成的核心是不死磕。

---

## 第 0 步 · 配好 AWS CLI（15 分钟，今天必做）

比赛允许上网、逐项评分，CLI 比点鼠标快 3 倍且更准。配一次全程可用。

### 0.1 在控制台创建 Access Key（唯一需要你在网页上做的）

1. 登录控制台 → 右上角点你的**账号名** → **「安全凭证」（Security credentials）**
2. 往下找到 **「访问密钥」（Access keys）** → 点 **「创建访问密钥」**
3. 用途选 **「命令行界面 CLI」**，确认警告（提示推荐用 IAM 用户，点"继续"即可）
4. 页面会显示两串字符，**立刻复制保存**（关闭后再也看不到 Secret）：
   - Access Key ID：`AKIA...` 开头
   - Secret Access Key：一长串字母数字

> ⚠️ Secret Access Key 只显示这一次，存到手机备忘录再继续。

### 0.2 进 Linux 环境配置（双击 `进入Linux环境.bat` 选 1）

```bash
aws configure
# AWS Access Key ID: 粘贴 AKIA 开头那串
# AWS Secret Access Key: 粘贴另一串
# Default region name: ap-northeast-1   （东京，国内快）
# Default output format: json
```

### 0.3 验证（出来一行 JSON 就成功了）

```bash
aws sts get-caller-identity
```

✅ **自验：能打印出 Account 号码 = 环境就绪，进入 Day 1。**

---

# Day 1 · IAM + VPC + EC2（比赛 60% 的分在这）

## 模块 1 · IAM 身份权限（30 分钟）

**考试常问**：建用户、给权限、最小权限原则、角色 vs 用户的区别。

```bash
# 建一个组并给管理员权限
aws iam create-group --group-name admins
aws iam attach-group-policy --group-name admins \
  --policy-arn arn:aws:iam::aws:policy/AdministratorAccess

# 建用户并放进组
aws iam create-user --user-name deployer
aws iam add-user-to-group --user-name deployer --group-name admins

# 给用户建一把 CLI 密钥
aws iam create-access-key --user-name deployer
```

**控制台对照**（理解概念用）：IAM 服务 → 用户 / 用户组 / 角色 三个标签各点开看一眼。

**必懂概念（考试会出）**：
| 概念 | 一句话 |
|---|---|
| 用户 User | 给"人"用的长期身份 |
| 角色 Role | 给"服务/机器"临时用的身份（EC2 访问 S3 就靠它），**比用户安全，优先用** |
| 策略 Policy | JSON 权限文档，Effect/Action/Resource |
| 最小权限原则 | 只给需要的权限——评分必提 |

✅ **自验**：`aws iam list-users` 能看到 deployer。

---

## 模块 2 · VPC 网络（2 小时，最重头）

**考试常问**：建 VPC/子网/路由表/网关/安全组，公有子网和私有子网的区别。

### 2.1 先用控制台建一遍（建立画面感）

打开 VPC 控制台 → **「创建 VPC」** → 选 **「VPC 等」（VPC and more）** 一键生成：
- 名称 `lab-vpc`，CIDR `10.0.0.0/16`
- 公有子网数量 **2**、私有子网数量 **2**
- **勾选 NAT 网关费用提示**——预算够就勾（私有子网出网需要）；不够就选 0，概念知道即可

### 2.2 再用 CLI 造一遍（考场提速用）

```bash
# VPC
aws ec2 create-vpc --cidr-block 10.0.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=lab-vpc}]'
# 记下输出的 VpcId，下面设变量
VPC=vpc-xxxxxxxx

# 公有子网
aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.0.1.0/24 --availability-zone ap-northeast-1a
# 私有子网
aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.0.2.0/24 --availability-zone ap-northeast-1a

# 互联网网关 + 挂到 VPC
aws ec2 create-internet-gateway
aws ec2 attach-internet-gateway --vpc-id $VPC --internet-gateway-id igw-xxxxxxxx

# 路由表：加 0.0.0.0/0 → IGW 这条路由（公有子网的灵魂）
aws ec2 create-route-table --vpc-id $VPC
aws ec2 create-route --route-table-id rtb-xxxxxxxx --destination-cidr-block 0.0.0.0/0 --gateway-id igw-xxxxxxxx
# 把路由表关联到公有子网
aws ec2 associate-route-table --subnet-id subnet-xxxxxxxx --route-table-id rtb-xxxxxxxx
```

### 2.3 安全组（评分逐条查）

```bash
# 建 Web 安全组
aws ec2 create-security-group --group-name web-sg --description "web" --vpc-id $VPC
# 放行 SSH(22) 只给本机出口 IP，HTTP(80) 全网
aws ec2 authorize-security-group-ingress --group-id sg-xxxxxxxx --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id sg-xxxxxxxx --protocol tcp --port 80 --cidr 0.0.0.0/0
```

**必懂概念**：
| 对比 | 区别一句话 |
|---|---|
| 安全组 SG vs NACL | SG 是**实例级、有状态、只放行**；NACL 是**子网级、无状态、可拒绝**，按顺序从 1 号开始评估 |
| 公有子网 | 路由表里有 `0.0.0.0/0 → IGW` |
| 私有子网 | 出网走 **NAT 网关**（放在公有子网），别人进不来 |

✅ **自验**：VPC 控制台能看到 1 VPC + 2 子网 + IGW + 路由表，安全组有 22/80 规则。

---

## 模块 3 · EC2 实例（2 小时）

### 3.1 控制台起一台（先点一遍）

EC2 控制台 → 「启动实例」：
- 名称 `web-1`，AMI 选 **Amazon Linux 2023**（免费套餐）
- 类型 `t3.micro` 或 `t2.micro`
- **密钥对**：新建 `lab-key`，下载 `.pem` 文件存好（**丢了就再也连不上**）
- 网络：选 `lab-vpc` 的**公有子网**，自动分配公网 IP 开启
- 安全组：选刚建的 `web-sg`
- **用户数据**（高级详情里粘贴，考试高频——开机自动装环境）：

```bash
#!/bin/bash
dnf install -y nginx
systemctl enable --now nginx
echo "<h1>CloudLab</h1>" > /usr/share/nginx/html/index.html
```

### 3.2 验证访问

浏览器开 `http://<公网IP>`，看到 **CloudLab** 字样 = 成功（评分爱查这个）。

### 3.3 CLI 起一台（考场提速）

```bash
aws ec2 run-instances \
  --image-id ami-xxxxxxxx --instance-type t3.micro --key-name lab-key \
  --subnet-id subnet-xxxxxxxx --associate-public-ip-address \
  --security-group-ids sg-xxxxxxxx \
  --user-data file://userdata.sh
# 查实例状态，publicIpAddress 出来才算起好
aws ec2 describe-instances --query 'Reservations[].Instances[].{IP:PublicIpAddress,State:State.Name}'
```

### 3.4 SSH 连上去排错（比赛必考）

```bash
# Windows: 把 lab-key.pem 放到 D:\Desktop 下，PowerShell 执行
ssh -i D:\Desktop\lab-key.pem ec2-user@<公网IP>
# 报权限错误就先收紧权限
icacls D:\Desktop\lab-key.pem /inheritance:r /grant:r "%username%:R"
```

### 3.5 快照与镜像（常考小点）

```bash
aws ec2 create-snapshot --volume-id vol-xxxxxxxx --description "web-backup"
aws ec2 create-image --instance-id i-xxxxxxxx --name web-golden --no-reboot
```

**必懂概念**：
| 对比 | 一句话 |
|---|---|
| EBS vs 实例存储 | EBS 是网络盘，停机数据在，可打快照 |
| AMI | 模板：系统+配置打包，用来批量起同款机器 |
| 用户数据 | 首次开机自动执行的脚本（自动化考点） |
| 弹性 IP | 固定的公网 IP，实例重启不变 |

✅ **自验**：浏览器能打开 `http://公网IP` 看到 CloudLab；能 SSH 上去；打过一个快照。

---

# Day 2 · S3 + ELB/AS + RDS + 监控无服务器 + IaC

## 模块 4 · S3 对象存储（1 小时）

```bash
aws s3 mb s3://lab-web-123456            # 桶名全局唯一，加数字
aws s3 cp index.html s3://lab-web-123456/ # 上传
aws s3 ls s3://lab-web-123456/            # 查看

# 版本控制（评分点）
aws s3api put-bucket-versioning --bucket lab-web-123456 \
  --versioning-configuration Status=Enabled

# 静态网站托管（高频考点）
aws s3 website s3://lab-web-123456/ --index-document index.html
# 公共读取（先关"阻止公共访问"再用桶策略）
aws s3api put-public-access-block --bucket lab-web-123456 \
  --public-access-block-configuration BlockPublicPolicy=false
aws s3api put-bucket-policy --bucket lab-web-123456 --policy '{
  "Version":"2012-10-17",
  "Statement":[{"Effect":"Allow","Principal":"*",
    "Action":"s3:GetObject","Resource":"arn:aws:s3:::lab-web-123456/*"}]
}'

# 生命周期：30 天后转低频存储（成本优化考点）
aws s3api put-bucket-lifecycle-configuration --bucket lab-web-123456 \
  --lifecycle-configuration '{"Rules":[{"ID":"rule1","Status":"Enabled","Filter":{},"Transitions":[{"Days":30,"StorageClass":"STANDARD_IA"}]}]}'
```

**必懂**：静态网站地址格式 `http://桶名.s3-website-区域.amazonaws.com`；S3 是**对象存储**（放文件），EC2 上挂盘是**块存储**。

✅ **自验**：浏览器打开网站端点能看到页面。

---

## 模块 5 · ELB + Auto Scaling（1.5 小时，高可用核心分）

**思路**：先做一个「启动模板」（含装 nginx 的用户数据）→ 伸缩组自动起 2 台 → 挂到负载均衡器。

控制台路径（建议控制台做，CLI 太长）：
1. EC2 → **「启动模板」**：选 Amazon Linux 2023 + t3.micro + lab-vpc + web-sg，用户数据同 Day 1
2. EC2 → **「目标组」**：类型「实例」，端口 80，VPC 选 lab-vpc
3. EC2 → **「负载均衡器」**：Application Load Balancer，面向互联网，选 2 个公有子网，监听 HTTP:80 → 转发到目标组
4. EC2 → **「自动伸缩组」**：选启动模板 + lab-vpc（2 个公有子网），挂到目标组，**期望容量 2，最小 2 最大 4**
5. 伸缩策略：目标跟踪，**平均 CPU 50%** 自动扩容（评分点）

**验证**：复制 ALB 的 **DNS 名称**（`xxx.elb.amazonaws.com`）浏览器打开，反复刷新能看到两台机器轮流响应（用户数据里把主机名写进页面更好分辨）。健康检查 Target=healthy。

**必懂**：ALB（七层 HTTP）vs NLB（四层 TCP，超快）；健康检查不通过的实例会被替换——**这就是比赛"杀你机器"干扰的应对：AS 会自动拉起新的，不用慌**。

✅ **自验**：ALB DNS 能访问；伸缩组里 2 台健康；改了期望容量会自动加机器。

---

## 模块 6 · RDS 数据库（45 分钟）

控制台 RDS → 创建数据库：
- **MySQL** 社区版，**免费套餐**模板
- 单 AZ 够用（考试知道**多 AZ = 高可用故障转移**这个概念就得分）
- 公开访问**否**（生产规范），VPC 选 lab-vpc，安全组新建 `rds-sg` 只放行 **3306**、来源 `web-sg`
- 备份保留期设 7 天（评分点）

**必懂**：RDS 自动打补丁/备份；**只读副本**分摊读压力；**多 AZ** 故障自动切换。连接方式：从 EC2 用 `mysql -h <RDS端点> -u admin -p` 测（VPC 内才连得上）。

✅ **自验**：状态 Available；rds-sg 只有 3306 规则。

---

## 模块 7 · CloudWatch + Lambda + SNS（1 小时）

```bash
# EC2 CPU 超 50% 告警（先拿到你实例的 ID）
aws cloudwatch put-metric-alarm \
  --alarm-name high-cpu --namespace AWS/EC2 --metric-name CPUUtilization \
  --dimensions Name=InstanceId,Value=i-xxxxxxxx \
  --statistic Average --period 300 --threshold 50 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2 --alarm-actions arn:aws:sns:ap-northeast-1:xxxxxxxx:lab-alert
```

SNS：建主题 `lab-alert` → 添加**电子邮件订阅** → 去邮箱点确认链接（考试常考"收不到告警？没确认订阅！"）。

Lambda（控制台 5 分钟）：
1. Lambda → 创建函数 → Python 3.12，名称 `hello`
2. 代码改成返回固定 JSON，Deploy → Test

```python
def lambda_handler(event, context):
    return {"statusCode": 200, "body": "Hello CloudLab"}
```

**必懂**：Lambda 无服务器、按调用计费、15 分钟上限；CloudWatch 分**指标/日志/告警**三块；事件驱动（S3 上传触发 Lambda 是经典组合）。

✅ **自验**：告警列表里有 high-cpu；Lambda 测试返回 200。

---

## 模块 8 · CloudFormation 基础设施即代码（45 分钟）

控制台 CloudFormation → 创建堆栈 → **示例模板（Sample templates）选一个 VPC + EC2 的** → 一路下一步等状态变 CREATE_COMPLETE。

**要会看模板的四大块**（考试常问"这段 YAML 是什么意思"）：

```yaml
Resources:
  MyInstance:            # 资源名
    Type: AWS::EC2::Instance    # 资源类型
    Properties:                 # 属性
      ImageId: ami-xxxx
      InstanceType: t3.micro
Outputs:
  InstanceIP:
    Value: !GetAtt MyInstance.PublicIp   # 导出值
```

**必懂**：删堆栈=删掉里面所有资源；改模板重新部署=更新资源；**这就是比赛干扰"配置被改乱"后的恢复大招：重推一遍模板全恢复**。

✅ **自验**：成功部署一个示例堆栈并删除。

---

## Day 2 晚上 · 终极模拟（限时 90 分钟）

不看文档，独立完成这个综合题（对标真实赛题）：

1. 建 VPC `final`，公有/私有子网各 2 个 ✅
2. 起 EC2 `app1`（用户数据装 nginx，页面含你的名字）✅
3. 建 S3 桶开启版本控制 + 静态网站托管 ✅
4. ALB + 伸缩组（2 台起步，CPU 60% 扩容）✅
5. RDS MySQL 安全组只放行 3306 给 web 层 ✅
6. CPU 告警发邮件 + 一个能跑的 Lambda ✅
7. **自查清单逐条过**（下面考场速查表的最后一块）

哪一步卡壳 → 回对应模块补 10 分钟 → 第二天早上再独立重做一遍。

---

## 考前最后提醒（比技术更值钱的 3 条）

1. **允许上网**：卡住就查 `docs.aws.amazon.com`，会查文档是加分项不是作弊
2. **故意干扰别慌**：机器被杀→AS 会拉起；配置被改→CloudFormation 重推；告警失灵→检查 SNS 订阅是否确认
3. **逐项评分**：做完一项**立刻自验**一项，有做就有分，别把时间押在一道难题上
