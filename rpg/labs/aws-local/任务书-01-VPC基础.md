# 任务书 01 · 网络资源划分（VPC 基础）

> 对应比赛模块：**网络资源划分**（技术工作文件里的第 1 项）
> 建议用时：**60 分钟**（第一次可以超，第三次必须压到 20 分钟）
> 判分：`评分-01-VPC基础.ps1`，满分 100

---

## 一、背景（和真实赛题一个套路）

A 公司要把一套 Web 服务从机房搬到 AWS。第一步不是买服务器，是**划网络**：
哪些机器能被公网访问、哪些必须藏起来、机器怎么出网。

你现在是这家公司的云工程师，请在练习场里把下面这套网络建出来。

---

## 二、需求（照做，别自由发挥）

| # | 资源 | 要求 |
|---|---|---|
| 1 | VPC | 网段 `10.10.0.0/16`，Name 标签 `app-vpc` |
| 2 | 公有子网 1 | `10.10.1.0/24`，Name `app-public-1` |
| 3 | 公有子网 2 | `10.10.2.0/24`，Name `app-public-2` |
| 4 | 私有子网 1 | `10.10.11.0/24`，Name `app-private-1` |
| 5 | 私有子网 2 | `10.10.12.0/24`，Name `app-private-2` |
| 6 | 两个公有子网 | **必须在不同的可用区**（us-east-1a / us-east-1b） |
| 7 | 互联网网关 | Name `app-igw`，并**附加**到 app-vpc |
| 8 | 公有路由表 | Name `app-rt-public`，有一条 `0.0.0.0/0 → app-igw` |
| 9 | 路由表关联 | 两个公有子网都要关联到 `app-rt-public` |
| 10 | 安全组 | Name `app-sg-web`，入站放行 **80 和 443**（来源 0.0.0.0/0） |

---

## 三、动手（在“进入AWS练习场”窗口里敲）

```powershell
# 1. 先看看现在是空的吗
aws ec2 describe-vpcs --query 'Vpcs[].{id:VpcId,cidr:CidrBlock}'

# 2. 建 VPC —— 注意 --tag-specifications 的写法，比赛里标签就是分
aws ec2 create-vpc --cidr-block 10.10.0.0/16 `
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]' `
  --query 'Vpc.VpcId' --output text

# 3. 后面每一步都要用到上一步返回的 ID，用变量接住它
$vpc = aws ec2 create-vpc --cidr-block 10.10.0.0/16 `
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]' `
  --query 'Vpc.VpcId' --output text
```

> PowerShell 里续行用反引号 `` ` ``，**反引号后面不能有空格**，否则报错。
> 不想续行就写成一行，比赛时一行更稳。

### 建完之后自查

```powershell
aws ec2 describe-subnets --query 'Subnets[].{name:Tags[?Key==`Name`]|[0].Value,cidr:CidrBlock,az:AvailabilityZone}' --output table
aws ec2 describe-route-tables --query 'RouteTables[].{name:Tags[?Key==`Name`]|[0].Value,routes:Routes[].DestinationCidrBlock}' --output table
```

---

## 四、五个必踩的坑

1. **标签忘了加**：架构分直接扣，而且判分脚本按名字找资源，找不到就是 0 分。
2. **子网建在同一个 AZ**：这叫“假高可用”，第 6 项直接不给分。
3. **IGW 建了但没 attach**：`create-internet-gateway` 和 `attach-internet-gateway` 是两条命令。
4. **路由表建了但没关联子网**：路由表默认不生效，必须 `associate-route-table`。
5. **安全组用 `--group-name` 时必须带 `--vpc-id`**：不然会建到默认 VPC 里去。

---

## 五、做完之后（重要）

1. 运行判分脚本，把分数写在错题本第一行；
2. **重置环境**（`.\awslab.ps1 reset`），再做一遍，目标 20 分钟内 100 分；
3. 第三遍时**不看任务书**，只凭记忆做——比赛就是这个状态。
