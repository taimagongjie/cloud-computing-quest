# 06 · 云安全 CTF 攻略（AWS 方向）

> ⚠️ 只在授权环境（自己的账号、靶场、比赛）练习。未授权测试是违法行为，与本资料无关。

## 一、靶场闯关路线（按顺序，约 2 周）

| 阶段 | 靶场 | 特点 | 链接 |
|---|---|---|---|
| 1 ⭐ | flaws.cloud | 免费、无需 AWS 账号、浏览器起步；S3 枚举/元数据/IAM 经典关卡 | https://flaws.cloud |
| 2 | flaws2.cloud | 攻击（EC2 SSRF → 凭证窃取）+ 防御双赛道 | https://flaws2.cloud |
| 3 | CloudGoat | 自部署「漏洞即服务」，7+ 场景（EC2 SSRF、Vulnerable Lambda、IAM 提权）；Infosec 完整图文攻略 https://www.infosecinstitute.com/resources/cloud/working-with-cloudgoat-the-vulnerable-by-design-aws-environment | https://github.com/RhinoSecurityLabs/cloudgoat |
| 4 | CloudFoxable | 进阶枚举实战（CloudFox 作者出品） | https://cloudfoxable.bishopfox.com |
| 5 | TryHackMe 云房间 | 轻量入门巩固 | https://tryhackme.com |

补充清单：https://github.com/mikeprivette/awesome-sec-challenges ｜ 攻防手法百科：https://hackingthe.cloud

## 二、真 CTF 里 AWS 题的固定套路（命中率 90%）

1. **S3 枚举**：页面源码/GitHub 泄露桶名 → `aws s3 ls s3://bucket --no-sign-request` 匿名列取 → 翻找备份/密钥文件
2. **元数据 SSRF**：拿到 SSRF 点 → 打 `169.254.169.254/latest/meta-data/iam/security-credentials/` → 偷临时凭证 → `aws configure` 导入。新版考点：**IMDSv2 需要 token 头**（`PUT /latest/api/token` 先拿 token）
3. **IAM 提权**：偷到凭证后用 **Pacu** `iam__enum_permissions` → `iam__privesc_scan` 自动找提权路径
4. **Git 泄露**：`.git/` 目录暴露 → 还原历史 commit 找硬编码 AK（`SK` 开头 40 位）
5. **Lambda 注入**：环境变量里有密钥（`AWS_ACCESS_KEY_ID` 直接 print）

## 三、工具箱

| 工具 | 用途 |
|---|---|
| Pacu | AWS 渗透框架（枚举/提权/持久化模块化）https://github.com/RhinoSecurityLabs/pacu |
| CloudFox | 一键枚举云资源找攻击路径 https://github.com/BishopFox/cloudfox |
| ScoutSuite | 多云安全审计（防守报告神器）https://github.com/nccgroup/ScoutSuite |
| aws cli + jq | 基本功 |

## 四、防守视角（防御类比赛/答辩用）

- S3：Block Public Access 默认开启、桶策略白名单
- 元数据：实例强制 IMDSv2（`HttpTokens=required`）
- IAM：最小权限 + 权限边界 + 不用 `*:*`
- 凭证：不用长期 AK，改用角色（Instance Role / OIDC）
- 检测：CloudTrail 全量 + GuardDuty 开启

## 五、3 天速通安排（有安全基础者）

- Day 1：flaws.cloud 全关 + flaws2 攻击线；重点记每关「利用了什么配置错误」
- Day 2：CloudGoat 跑 3 个场景（EC2 SSRF / Lambda / IAM 提权）+ Pacu 上手
- Day 3：CloudFoxable 或复打一场真实 CTF 的 AWS 题合集；整理自己的 cheat sheet
