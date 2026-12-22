# 任务书 03 · S3 与 EFS 存储（对象存储 + 共享文件系统）

> 前置：任务书 01 的网络已经建好（app-vpc / app-private-1 / app-sg-web）。
> 建议用时：45 分钟。判分：`评分-03-S3与EFS存储.ps1`，满分 100。

---

## 一、背景

网站的静态文件（首页、图片）放在 **S3 对象存储**；多台 Web 服务器之间要共享的目录（上传文件、日志）放在 **EFS 共享文件系统**。这是云上两类最常见的存储。

## 二、需求

| # | 要求 |
|---|---|
| 1 | S3 桶 `app-data`，打 Name 标签 `app-data` |
| 2 | 桶开启**版本控制**（Versioning） |
| 3 | 把本地 `site-index.html` 上传为桶内对象 `index.html` |
| 4 | EFS 文件系统 `app-efs`，打 Name 标签 `app-efs` |
| 5 | EFS 挂到私有子网 `app-private-1`，关联安全组 `app-sg-web` |
| 6 | 桶和 EFS 都再打一个 `Env=lab` 标签 |

## 三、动手顺序（照着敲）

```powershell
# 1. 建桶
aws s3 mb s3://app-data

# 2. 开版本控制
aws s3api put-bucket-versioning --bucket app-data --versioning-configuration Status=Enabled

# 3. 打标签
aws s3api put-bucket-tagging --bucket app-data --tagging 'TagSet=[{Key=Name,Value=app-data},{Key=Env,Value=lab}]'

# 4. 上传静态首页（本地素材在练习场目录下）
aws s3 cp site-index.html s3://app-data/index.html

# 5. 建 EFS
aws efs create-file-system --creation-token app-efs --tags '[{"Key":"Name","Value":"app-efs"},{"Key":"Env","Value":"lab"}]'

# 6. 挂到私有子网（把子网 ID、安全组 ID 换成你自己的）
aws efs create-mount-target --file-system-id <efs-id> --subnet-id <priv1-id> --security-groups <sg-id>
```

## 四、概念先听懂（30 秒）

- **S3 桶（Bucket）**：一个存放对象的“文件夹/仓库”，名字全球唯一；
- **对象（Object）**：桶里的一个文件，带 Key（文件名）和内容；
- **版本控制**：同一个文件被覆盖后，能找回历史版本，防止误删误改；
- **EFS 文件系统**：多台机器可以同时挂上去读写同一个目录，相当于一块共享网盘；
- **挂载目标（Mount Target）**：EFS 接入某个子网的“接口”，没有它机器挂不上盘。

## 五、必踩的坑

1. 桶名写错或重复 → 判分按名字找不到；
2. 版本控制忘了开 → 第 2 项直接失分；
3. 上传对象时 Key 写成本地文件名，不是 `index.html`；
4. EFS 只建了文件系统、没建挂载目标 → 第 6 项失分；
5. 标签漏打 `Env=lab` → 最后一项失分。

## 六、做完

跑判分脚本 → 记下分数 → `pwsh .\awslab.ps1 reset` → 不看任务书再做一遍，目标 25 分钟内 100 分。
