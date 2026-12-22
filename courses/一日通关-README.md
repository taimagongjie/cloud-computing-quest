# 云计算比赛 · 零基础一日训练营

## 现在只用这三步

1. 双击 **`启动训练营.bat`**，等待浏览器打开学习中心。
2. 在学习中心点 **“一键检查”**，绿色直接练；红色按页面提示处理。
3. 按 **Linux → SQL → Docker → AWS → Python → 综合模拟** 的顺序练，并点对应“判分／验收”。

> 学习目标：一天形成可执行、可验证、能排常见错误的实战能力。原始比赛资料和真实 AWS 账号均不需要改动。

## 一键入口

| 入口 | 用途 |
|---|---|
| `启动训练营.bat` | 启动／修复训练服务并打开学习中心 |
| `停止训练营.bat` | 停止训练服务，保留数据库和练习文件 |
| `开始学习_云计算比赛一日通关.html` | 完整离线教程与闭卷测验 |
| `工具\进入Linux练习.bat` | 进入 Ubuntu 终端 |
| `工具\进入MySQL练习.bat` | 进入 MySQL 命令行 |
| `工具\进入AWS练习场.bat` | 进入本地 AWS CLI 判分环境 |
| `工具\打开VS Code.bat` | 用 VS Code 打开 Python 训练项目 |
| `工具\打开数据库管理.bat` | 打开 Adminer |

## 已整合环境

| 模块 | 地址／方式 | 练什么 |
|---|---|---|
| 学习中心 | `http://127.0.0.1:8765` | 状态检查、AI 问答、进度、自动判分 |
| Linux | Ubuntu WSL；`http://127.0.0.1:8085` | 文件、权限、日志、Nginx、systemd、备份 |
| Docker | MySQL＋Adminer＋Nginx 三容器 | 镜像、容器、端口、日志、Compose、数据卷 |
| SQL | MySQL `127.0.0.1:23306`；SQLite 也可用 | 增删改查、JOIN、GROUP BY、事务 |
| Adminer | `http://127.0.0.1:18090` | 可视化执行 SQL |
| Docker Web | `http://127.0.0.1:18081` | curl、Python HTTP 检查、容器验收 |
| AWS | `http://127.0.0.1:5000` | 本地 moto 模拟云与五站判分，不花真实费用 |
| Python | `trainer\.venv`＋VS Code | 调试、pytest、HTTP、MySQL、AWS SDK |
| 本地 AI | 已有 qwen2.5:7b | 离线答疑；模型不可用时自动切规则教练 |

## 本机训练账号（不是真实账号）

Adminer 登录：

- 系统：**MySQL**
- 服务器：**mysql**
- 用户名：**cloud**
- 密码：**CloudLab@2026**
- 数据库：**cloud_contest**

命令行 MySQL 对应：`127.0.0.1:23306`。

## 每个模块最短过线标准

1. **Linux**：运行 `bash ~/cloud-one-day/linux/01_practice.sh`，随后评分达到 `100/100`。
2. **SQL**：在 Adminer 中按段执行 `trainer/sql/02_practice.sql`，能独立完成查询、连接、修改和事务。
3. **Docker**：三容器健康，`curl.exe -I http://127.0.0.1:18081` 返回 200；能自建 `cloudcheck:1.0` 镜像。
4. **AWS**：VPC 首刷 100；继续 EC2、S3/EFS、ELB/ASG、RDS，所有资源打 Name 标签。
5. **Python**：`python -m pytest -q` 全绿；能不看答案给巡检器增加一个功能。
6. **比赛模拟**：完成对应模拟卷，记录 FAIL、原因、修复、复验，不只抄答案。

## 目录说明

```text
云计算比赛_零基础一日通关/
├─ 启动训练营.bat          # 从这里开始
├─ 停止训练营.bat
├─ 开始学习_...html       # 完整教程
├─ 工具/                  # 各环境入口
├─ scripts/               # 启动与停止逻辑
└─ trainer/
   ├─ tutor.html          # 学习中心
   ├─ tutor_server.py     # 本地 API、AI 和自动验收
   ├─ compose.yaml        # MySQL/Adminer/Nginx
   ├─ linux/              # Linux 练习与评分
   ├─ sql/                # 示例数据与 SQL 练习
   ├─ python/             # 巡检器、MySQL、AWS SDK
   ├─ tests/              # pytest 自动测试
   ├─ data/               # 巡检报告等输出
   └─ logs/               # 本地服务日志
```

## 数据与安全边界

- 所有学习服务只供本机训练使用；AWS SDK 固定指向本地 `127.0.0.1:5000`。
- MySQL 数据保存在 Docker 命名卷，**不要执行 `docker compose down -v`**。
- 学习进度和教练对话保存在 Ubuntu 的 `~/.cloud-one-day-tutor/coach.db`。
- 停止脚本不删除数据卷、不关闭整个 WSL、不强制停止你的其他项目。
- Linux 练习只操作 `~/cloud-one-day`；新增 Docker 容器统一以 `cloud-one-day-` 开头。
- 正式比赛若禁止 AI 或外部资料，必须遵守赛场纪律；本教练仅用于赛前训练。

## 常见问题

- **Docker 红色**：打开 Docker Desktop，等待约 1 分钟，再点“一键检查”。
- **MySQL 一直初始化**：运行 `docker logs cloud-one-day-mysql` 查看最后 30 行。
- **AWS 红色**：运行原 `awslab.ps1 start`，不要连接真实账号。
- **学习中心打不开**：重新双击启动器；仍失败时运行 `wsl -d Ubuntu -- journalctl -u cloud-one-day-tutor` 查看服务日志。
- **AI 显示规则模式**：不影响学习、进度和判分；已有模型恢复后会自动切换。
- **命令卡住**：先 `Ctrl+C`，记录报错；单点卡住 8 分钟就先练下一项。
