# AWS GameDay 弗吉尼亚北部赛场（us-east-1）

这是按《第三届山东省职业技能大赛技术工作文件—云计算项目》制作的**本地高相似度实操赛场**。不是静态命令卡片，也不是只改网页数字的模拟器。

## 一体化闯关首页（本机 + GitHub Pages）

- 本机入口：http://127.0.0.1:8766/portal （源文件 `portal\index.html`，单文件离线可用）。
- GitHub 仓库：https://github.com/taimagongjie/cloud-computing-quest ，Pages：https://taimagongjie.github.io/cloud-computing-quest/
- 内容：6 关 × 10 题 = 60 道情境闯关题（Linux 排障、Docker 排障、SQL 实战、Python 编程、AWS 云架构、综合故障排查），选完立刻出对错和解析；答对 8 题通关（10 题三星），错题自动进错题本可重练，进度存浏览器 localStorage。
- 同页还有六张知识速查（Linux／Docker／SQL／Python／AWS／下载）和本地实训入口（http://127.0.0.1:8766/... 各实训页）。

## 完全零基础先看这里

**第一步只需要打开一个地址：http://127.0.0.1:8766/coach （手把手带学 · 零压力版）**

这一页一次只显示一步，共 18 步（Linux 5、Docker 4、SQL 4、Python 2、AWS 3）。每步三个按钮：

1. **① 打开窗口**：点一下，电脑自动弹出对应的黑色命令行窗口（Linux、Docker、SQL、AWS、VS Code），不用自己找 `.bat` 文件。
2. **② 复制命令**：再点一下，命令已复制。
3. **③ 我做好了，检查**：去黑色窗口 Ctrl+V 粘贴、回车，然后回来点这个按钮；通过会自动跳下一步，没过有安慰式排查提示。

走完 18 步就说明“会操作了”，再去各科实训页把剩余题目刷到 100 分。新增入口脚本：`启动Linux命令行.bat`（直接进入 gameday-ec2-a1 的 bash）、`启动Docker命令行.bat`。

**入口：http://127.0.0.1:8766/start （或赛场首页“零基础从这里开始”）**

这条路线专为零基础设计，从“打开命令行、敲第一条命令”开始，一关一关带你到“能独立完成比赛”：

| 关 | 内容 | 时间 |
|---|---|---|
| 0 | 打开命令行，敲第一条命令 | 15 分钟 |
| 1 | 会“看”Docker：ps／images／logs | 30 分钟 |
| 2 | 自己跑一个容器、进去执行命令、删掉 | 45 分钟 |
| 3 | Docker 25 项判分实训，目标 100 分 | 2 小时 |
| 4 | Linux 基础（PuTTY 登录 EC2 实操） | 1.5 小时 |
| 5 | SQL：建库建表三句话 | 45 分钟 |
| 6 | AWS：认识 VPC／子网／ALB／ASG／RDS | 1 小时 |
| 7 | 比赛全景：高可用演示 + 压测 | 1 小时 |
| 8 | 故障排除五个场景 | 1 小时 |
| 9 | 盲测：关掉提示独立做一遍 | 2 小时 |

页面会自动保存你的打勾进度，命令都可以一键复制。

## 一键开始

1. 保持 Docker Desktop 运行。
2. 双击 **`启动美国区赛场.bat`**。
3. 浏览器打开赛场后，先点 **“高可用演示”**，确认两台 EC2 健康。
4. 点 **“开始 6 小时”**，再点 **“开始压测”**，观察 503、实例扩容、MySQL 缓存和共享日志。
5. 做完后点 **“回到初始单点”**，从单点架构重新独立搭建；用故障注入逐项排障。

## 入口与账号

| 项目 | 地址／账号 |
|---|---|
| 统一赛场 | http://127.0.0.1:8766 |
| ALB 实际入口 | http://127.0.0.1:18085 |
| Adminer | http://127.0.0.1:18091 |
| AWS API | http://127.0.0.1:5001 |
| AWS 区域 | **美国东部（弗吉尼亚北部）us-east-1** |
| 可用区 | **us-east-1a、us-east-1b** |
| RDS 服务器 | `gameday-rds` |
| RDS 数据库 | `test` |
| RDS 用户／密码 | `gameday` / `GameDay@2026` |
| EC2 SSH 用户／密码 | `root` / `GameDay@2026` |
| 零基础教程 | 赛场首页“零基础一日教程” |
| 本地 AI 智学 | 赛场首页“本地 AI 智学”（仅赛前训练） |

这些密码只用于本机隔离训练，不要用于真实账号。

## 实例入口

| 实例 | 模拟实例 ID | AZ | HTTP | SSH |
|---|---|---|---:|---:|
| gameday-ec2-a1 | i-gameday001 | us-east-1a | 18101 | 22222 |
| gameday-ec2-a2 | i-gameday002 | us-east-1b | 18102 | 22223 |
| gameday-ec2-b1 | i-gameday003 | us-east-1a | 18103 | 22224 |
| gameday-ec2-b2 | i-gameday004 | us-east-1b | 18104 | 22225 |

PowerShell 登录示例：

```powershell
ssh root@127.0.0.1 -p 22222
```

登录后可以练：

```bash
systemctl status gameday
journalctl -u gameday -n 50 --no-pager
curl http://127.0.0.1/health
curl http://127.0.0.1/metrics
cat /var/log/efs/access.jsonl
mysql -h gameday-rds -ugameday -pGameDay@2026 test
```

## AWS CLI

双击 **`进入美国区API.bat`**。测试凭据、弗吉尼亚北部区域和独立端点均已预设。

```powershell
aws ec2 describe-vpcs --output table
aws ec2 describe-subnets --output table
aws ec2 describe-instances --output table
aws rds describe-db-instances --output table
aws efs describe-file-systems --output table
aws elbv2 describe-load-balancers --output table
aws elbv2 describe-target-groups --output table
aws autoscaling describe-auto-scaling-groups --output table
```

该窗口里的 `aws` 默认连接本地赛场；`aws-real` 保留给真实 AWS CLI 使用。

## Docker 必修实训（主办方要求）

- 入口：赛场首页 **Docker 必修实训**，或直接打开 http://127.0.0.1:8766/docker
- 25 项真实 Docker 实操，每项 4 分，共 100 分，**按 Docker 真实状态判分**。
- 覆盖：镜像、容器、端口、环境变量、重启策略、资源限制、命名卷、绑定挂载、自定义网络与 DNS、跨容器 HTTP、健康检查、单阶段构建、`.dockerignore`、多阶段构建、commit、save/load、Compose、扩容、inspect 存证、日志、stats、system df、定向清理。
- 所有实验对象使用 `dl-` 前缀；**重置只删除这些对象**，不会碰你的其他容器、镜像和数据卷。
- 命令速记：`Docker命令速记卡.md`；深度研究：`深度研究_Docker命令与比赛应用.md`。
- 自动验收：`python scripts\verify_docker_lab.py`（已实测 25 项全通过）。

## Linux 实训（23 项，真实服务器判分）

- 入口：http://127.0.0.1:8766/linux ，或首页 **Linux 实训** 按钮。
- 在真实服务器容器 `gameday-ec2-a1` 里操作：双击 **`启动PuTTY_A1.bat`**（用户 `root`，训练密码 `GameDay@2026`）。
- 23 项状态判分：建目录、写入、追加、复制、软链接、权限、建用户、服务状态/重启、curl 健康检查、缓存命中、grep 统计 503、find、df、findmnt 确认 NFS、mysql 查行数、journalctl、提取 IP、ps、free、tail、tar、定向删除。总分 100。
- 文件都写在 `/opt/lab` 下，**重置只清理 `/opt/lab` 和 `labuser`**。
- 自动验收：`python scripts\verify_linux_lab.py`（已实测 12 → 100，23 项全通过）。

## SQL 实训（20 项，真实 MySQL 判分）

- 入口：http://127.0.0.1:8766/sql ，或首页 **SQL 实训** 按钮。
- 双击 **`启动SQL命令行.bat`** 进入 `mysql>` 提示符（库 `sql_lab`，账号 `gameday`，密码 `GameDay@2026`，服务器 `gameday-rds`）。
- 20 项状态判分：建表、插入、条件查询存表、UPDATE、DELETE、ALTER、自增主键、INSERT…SELECT、跨库统计 `test.RdsKillsTest`、GROUP BY、JOIN、ORDER BY…LIMIT、建用户、最小权限 GRANT、索引、视图、LIKE、DROP。总分 100。
- 练习库是独立的 `sql_lab`，**不影响比赛用的 `test` 库**；重置只重建 `sql_lab` 并删除 `monitor` 账号。
- 自动验收：`python scripts\verify_sql_python_lab.py`（已实测 0 → 100，20 项全通过）。

## Python 实训（10 项，真实运行判分）

- 入口：http://127.0.0.1:8766/python ，或首页 **Python 实训** 按钮。
- 双击 **`打开Python练习目录.bat`** 用 VS Code 打开 `python_lab\`；双击 **`启动Python命令行.bat`** 可直接运行 `python 01_hello.py`。
- 10 个脚本任务：print、变量与 f-string、for 循环、函数、列表统计、字典计数、读文件统计 503、读 JSON 统计、urllib 调健康接口、sys.argv 参数。每项 10 分。
- 判分是真的用 `python3` 运行你写的脚本比对输出；**重置只重建两个数据文件**，不删你写的代码。
- 自动验收：`python scripts\verify_sql_python_lab.py`（已实测 0 → 100，10 项全通过）。

## AWS CLI 实训（10 项，真实 API 状态判分）

- 入口：http://127.0.0.1:8766/aws-cli ，或首页 **AWS CLI 实训** 按钮。
- 双击 **`启动AWS命令行.bat`**：窗口已配置好 `us-east-1`、本地 API `127.0.0.1:5001`，并把当前目录切到比赛文件夹（`aws_lab\hello.txt` 可直接用）。
- 10 项任务：创建 VPC 10.99.0.0/16 → 打标签 lab-vpc → 建子网 10.99.1.0/24 → 打标签 lab-subnet → 建安全组 lab-web-sg → 放行 80 → 建密钥对 lab-key → 建 S3 桶 → 上传 hello.txt → 建 SNS 主题 lab-alerts。每项 10 分。
- 判分直接查 AWS API 里的真实资源状态；**清理只删 lab- 前缀实验资源**（10.99 网段、lab-web-sg、lab-key、lab-bucket-gameday-2026、lab-alerts），不碰比赛架构。
- 自动验收：`python scripts\verify_aws_cli_lab.py`（已实测 0 → 100，10 项全通过）。

## 下载命令专项（Linux 下载 + AWS S3 下载，10 项判分）

- 入口：http://127.0.0.1:8766/download 。速查表：`Linux与AWS下载命令速查卡.md`。
- 前 6 项在 Linux 窗口里做：`curl -s URL -o 文件`、`curl -O URL`、`tar -xzf ... -C ...`、`sha256sum > sha256.txt`、`curl -o /dev/null -w "%{http_code}"`、`tar -czf ... -C ...`。练习文件由容器内 `python3 -m http.server 8088`（监听 127.0.0.1，目录 `/opt/dl`）提供，工作目录 `/opt/dlwork`。
- 后 4 项在 AWS 窗口里做：`aws s3 cp s3://… 本地`（下载）、`aws s3 sync s3://… 本地目录`、`aws s3 presign … --expires-in 600`（临时链接）、`aws s3 cp 本地 s3://…`（上传）。使用独立示例桶 `dl-bucket-gameday-2026`，本地目录 `download_lab\`。
- 重置只重建 `/opt/dl`、`/opt/dlwork`、`download_lab\` 和示例桶对象，不碰比赛架构与其他实训。
- 自动验收：`python scripts\verify_download_lab.py`（已实测 0 → 100，10 项全通过）。

## 一体化学习中心

- 入口：http://127.0.0.1:8766/study 。
- 一页看完五科（Linux／Docker／SQL／Python／AWS CLI）：每科的“是什么、必会清单、为什么比赛用、口诀、动手入口”，外加五科总分进度条（读取各实训页上次判分结果，存在浏览器本地）。
- 五科实训满分合计 500 分；另有 AWS 真实控制台、全真五站模拟器、零基础路线、13 小时完整教程入口。

## AWS 真实状态控制台

- 入口：http://127.0.0.1:8766/aws-console 。
- 直接读取本地 AWS API（moto，`us-east-1`）和真实容器状态：VPC、4 子网、路由表与 2 个 NAT、4 个分层安全组、EC2、RDS、EFS、ALB、目标组、启动模板、ASG 与伸缩策略，并附一张架构关系图。
- 数据每次刷新实时查询，不是网页假数据。

## 本地训练检查与正式评分区别

- **本地运行检查 60 点**：双 AZ、Server 健康、ALB 后端、ASG、RDS 初始化、EFS、缓存命中、systemd。这是环境自检，不是正式排名折算分。
- **本地架构自查 40 点**：16 个训练检查项，每项 2.5 分；它不是官方保密评分表。
- **正式比赛**：GameDay 原始分按名次分段线性折算为 60 分，中位名次固定为 30 分；架构 40 分由至少 3 名裁判按现场评分表独立打分。页面已加入正式折算器。
- **故障注入**：健康检查路径错误、RDS 停止、EFS 脱载、us-east-1a 故障、主实例停止。
- 每次注入后先观察 ALB、实例和分数，再修复并重新压测。不要只点“修复”背答案。
- 交卷前只清理无关临时项，**评分资源、电脑和比赛设备保持运行**；退出账号，不要关机。

## Python／VS Code

双击 **`打开VS Code.bat`**，会在本赛场目录直接打开 VS Code。

原有 Python 项目仍位于：

```text
云计算比赛_零基础一日通关\trainer\python
```

可继续用 VS Code 编写、运行和测试；MySQL、Linux、Docker、AWS CLI 和本地 AI 都已经接入训练流程。

## 稳定运行须知

- Docker Desktop 必须保持运行；本环境依赖它的 Linux 引擎。
- 引擎异常退出后，重新启动 Docker Desktop，再双击 `启动美国区赛场.bat` 即可恢复。
- 不要同时进行大规模镜像构建、4 台 EC2 和高强度压测，虚拟机内存不足会导致引擎退出。
- 停止脚本会先关闭 NFS 内核线程再停容器，避免关机卡死。
- 若控制服务无响应：`wsl -d Ubuntu -u root -- systemctl restart gameday-control`。

## 停止与恢复

- **停止**：双击 `停止美国区赛场.bat`。保留 RDS、EFS 和 AWS API 数据文件。
- **恢复**：再次双击 `启动美国区赛场.bat`。
- **比赛重置**：赛场首页的“比赛重置”只将本赛场 EC2 恢复为单点初始状态，不动其他训练项目。
- 启动日志：`runtime\logs`；压测报告：`runtime\data\pressure-latest.json`。

## 真实与模拟的边界

**真实运行**：Linux 容器、原生 Go Server、5 并发槽、有限队列、503、MySQL 查询缓存、Nginx ALB、共享日志卷、实例启停、自动扩缩、systemd、SSH 和故障行为。

**本地模拟**：AWS 控制面 API 由 moto 提供，AWS 风格页面用于资源表单训练；不会创建真实美国区收费资源。它能高度复刻操作与排障逻辑，但不等同于 AWS 官方生产云的全部内部行为。

**纪律**：正式比赛禁止 AIGC 求助。本地 AI 只能用于赛前理解报错；关闭提示后能独立重做，才算真正掌握。
