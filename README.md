# 云计算比赛 · 一体化学习闯关 + 本地真实实训平台

一个把 **Linux / Docker / SQL / Python / AWS CLI / 下载命令 / 故障排查** 全部整合在一起的开源学习项目：

- **在线闯关页**（GitHub Pages）：6 关 60 道情境题，选完立刻出解析，带错题本、星级、进度保存。
- **本地真实实训平台**（`trainer/`）：Windows + Docker Desktop + WSL 上真实运行的「美国区 us-east-1」同款环境复刻——真实 Linux 容器、真实 Docker 引擎、真实 MySQL、真实 NFS、真实 Nginx 负载均衡、真实 Python 3、本地 AWS API（moto）以及故障注入 / 压测 / 盲测。
- **网页真实终端**：浏览器里直接敲 Linux / Docker / SQL / Python / AWS 命令，真的执行、真的返回。
- **手把手带学**：18 步，一次只做一步，自动弹窗 + 自动检查，适合完全零基础。
- **六科判分实训**：Linux 23 项、Docker 25 项、SQL 20 项、Python 10 项、AWS CLI 10 项、下载与传输 10 项，全部按真实状态判分。
- **SunGame 本地模拟版**：复刻比赛提交平台的交互（事件代码登录 → 提交 show 程序访问网址 → 探测可达性 → 排行榜 → 得分记录 → 查看AKSK → 控制台）。

> 说明：本项目是**学习用的非官方复刻**，与赛事组委会无关；本地 AWS 控制面使用 moto 模拟，命令语法与真实 AWS CLI 相同；正式比赛禁止使用 AI / AIGC 辅助。

## 在线访问

GitHub Pages：https://taimagongjie.github.io/cloud-computing-quest/

## 本地实训平台怎么跑

1. 安装 Docker Desktop（开启 WSL 2 集成）、WSL Ubuntu、Python 3、AWS CLI v2。
2. 进入 `trainer/` 目录，双击 `启动美国区赛场.bat`（脚本会调用 `scripts/start.ps1` 启动 compose 栈）。
3. 打开 `http://127.0.0.1:8766/` 进入赛场首页，或 `http://127.0.0.1:8766/portal` 进入一体化门户。
4. 想从零开始：打开 `http://127.0.0.1:8766/coach`（手把手带学）。

常用入口：

| 入口 | 地址 | 说明 |
|---|---|---|
| 一体化闯关门户 | http://127.0.0.1:8766/portal | 知识速查 + 60 题闯关 + 真实环境入口 |
| 网页真实终端 | http://127.0.0.1:8766/terminal | Linux/Docker/SQL/Python/AWS 五合一 |
| 手把手带学 | http://127.0.0.1:8766/coach | 18 步零压力向导 |
| 学习中心 | http://127.0.0.1:8766/study | 五科讲解 + 成绩进度 |
| 全真赛场 | http://127.0.0.1:8766/ | 高可用演示 / 压测 / 故障注入 / 盲测 |
| 六科实训 | `/linux` `/docker` `/sql` `/python` `/aws-cli` `/download` | 真实状态判分 |
| AWS 真实状态控制台 | http://127.0.0.1:8766/aws-console | 实时读取本地 AWS API 资源 |
| SunGame 本地模拟版 | http://127.0.0.1:8766/sun | 比赛提交平台同款练习（本地训练账号 user_1 / GameDay@2026） |

## 目录结构

```
index.html               在线闯关页（GitHub Pages 入口）
trainer/
  engine/                控制平台主服务 + 各实训判分模块 + 页面
  scripts/               启动/停止脚本、各科自动验收脚本
  docker_lab/ efs/ nginx/ server/ sql/ ec2/   容器与赛场配置
  compose.yaml           一键编排
  README_先看我.md        完整使用说明
  docs/                  研究笔记与速查卡
```

## 本地训练账号（仅本地模拟，不是任何真实平台密码）

- 赛场：http://127.0.0.1:8766/
- SunGame 本地模拟版：事件代码 `test`，用户名 `user_1`，密码 `GameDay@2026`
- RDS MySQL：库 `test` / `sql_lab`，账号 `gameday`，密码 `GameDay@2026`

## 许可与声明

仅供学习与赛前训练使用。请勿将本地训练端口、默认密码部署到公网；由此产生的风险自负。