# 任务书 05 · RDS 数据库（托管 MySQL 实例）

> 前置：无（本任务独立可做）。
> 建议用时：30 分钟。判分：`评分-05-RDS.ps1`，满分 100。

---

## 一、背景（大白话）

Web 机负责对外提供页面，真正存数据（用户、订单、记录）的是**数据库**。自己在机器上装 MySQL 要备份、打补丁、做高可用，很麻烦；云上直接用 **RDS**——AWS 帮你把数据库主机、存储、备份管起来，你只要给规格、账号、密码就能用。

## 二、需求

| # | 要求 |
|---|---|
| 1 | RDS 实例 `app-db`，引擎 `mysql`，规格 `db.t3.micro`，存储 20GB |
| 2 | 主账号 `admin`，主密码 `LabPassw0rd!` |
| 3 | 打标签 `Name=app-db`、`Env=lab` |
| 4 | 建好后确认数据库端点（Endpoint）和端口 3306 已生成 |

## 三、动手顺序（照着敲）

```powershell
aws rds create-db-instance `
    --db-instance-identifier app-db `
    --engine mysql `
    --db-instance-class db.t3.micro `
    --allocated-storage 20 `
    --master-username admin `
    --master-user-password 'LabPassw0rd!' `
    --tags '[{"Key":"Name","Value":"app-db"},{"Key":"Env","Value":"lab"}]'
```

查一下结果：

```powershell
aws rds describe-db-instances --db-instance-identifier app-db
```

## 四、概念先听懂（30 秒）

- **数据库实例（DB Instance）**：一台云上托管数据库，有自己的端点地址和端口；
- **引擎（Engine）**：用哪种数据库软件，这里是 MySQL；比赛真题里 Web 机连的就是它；
- **规格（DB Instance Class）**：这台数据库配多少 CPU/内存，`db.t3.micro` 是最小档；
- **主账号 / 主密码**：这台库的最高权限账号，应用连接时用它；
- **端点（Endpoint）**：应用要连数据库时填的地址，默认端口 3306。

## 五、必踩的坑

1. 实例标识符只能用小写字母、数字、短横线，不能有大写；
2. 密码要够复杂：至少含字母和数字，本任务给的是 `LabPassw0rd!`；
3. `--allocated-storage` 填数字（GB），不要带单位；
4. 标签用 JSON 数组字符串，别写成 S3 那套 `TagSet=` 格式；
5. 引擎名是 `mysql`，不是 `MySQL`。

## 六、做完

跑判分脚本 → 记下分数 → `pwsh .\awslab.ps1 reset` → 不看任务书再做一遍，目标 20 分钟内 100 分。
