# 云计算比赛 · 一体化学习闯关 + 本地真实实训平台 + 全套备赛资料库

把桌面所有云计算备赛资料**去重、脱敏、整合成一个仓库**：
**Linux / Docker / SQL / Python / AWS CLI（us-east-1）/ 下载命令 / 故障排查**全部在一起。

- **在线闯关页**（GitHub Pages）：6 关 60 道情境题，选完立刻出解析，带错题本、星级、进度保存。
- **本地真实实训平台**（`trainer/`）：Windows + Docker Desktop + WSL 上真实运行的「美国区 us-east-1」同款环境复刻——真实 Linux 容器、真实 Docker 引擎、真实 MySQL、真实 NFS、真实 Nginx 负载均衡、真实 Python 3、本地 AWS API（moto）以及故障注入 / 压测 / 盲测。
- **网页真实终端 / 手把手带学 / 六科判分 / SunGame 本地模拟版**：见下方入口表。
- **课程 + 题库 + 资料库 + 试卷 + 报告 + 两个额外学习站点**：见「整套资料地图」。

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
index.html                在线闯关页（GitHub Pages 入口）
trainer/                  本地真实实训平台源码
  engine/                 控制平台主服务 + 各实训判分模块 + 页面
  scripts/                启动/停止脚本、各科自动验收脚本
  docker_lab/ efs/ nginx/ server/ sql/ ec2/   容器与赛场配置
  compose.yaml            一键编排
  README_先看我.md         完整使用说明
  docs/                   研究笔记与速查卡

courses/                  零基础课程合集（HTML + Markdown，共 21 份）
  从这里开始.html
  零基础7天冲刺-官方赛制版.html
  零基础通关全流程（合一版）.html
  一日通关-开始学习.html
  零基础通关课.html / 实战课程.html / 考点全解-通杀手册.html
  第一课-手把手-VPC.html / 按PDF走的6小时实战手册.html
  AWS全真考场·五站通关模拟器.html / 一天速通作战台.html / 离线仿真训练台.html
  学习中枢.html / 云计算通杀-升级打怪.html / 满分操作手册.html
  【零基础7天教程】正文.md / 【人话版】云计算到底是什么.md / 7天打卡表 / 视频速查表

quiz/                     刷题台（3 份）
  理论刷题台.html / PVE模拟考场.html / questions.js

reference/                备赛资料库（273 份：Markdown 教程 + 速查卡 + 模板 + 模拟卷 + 评分脚本）
  00_总览与导航.md … 72_极限一天·零基础冲刺版.md   共 70+ 篇系统讲义
  考场速查卡.md / 云计算命令速背手册.html / 背诵宝典-AB卷全覆盖.md
  07_模板与脚本/           apache-vhost-ssl.conf、bind9-zone、smb.conf、user-data.sh 等
  公开赛题归档/            世赛 / 省赛 / 国赛 / 地市赛公开赛题与 PDF
  99_原始素材/             比赛真题原文、官方规则、调研笔记
  实战环境/                Lab1 Web、Lab2 Linux 网络、Lab3 AWS VPC 的 docker-compose 实验
  aws-sim/                 AWS 模拟页面（full.html = 五站通关模拟器）
  awslab/                  5 套 AWS 任务书 + 参考解法 + 评分脚本（PowerShell）
  05-备赛资料/             冲刺包、学习资料 21 篇、研究素材、AWS 备赛笔记、Linux 知识整合报告
  AI智学台/                本地 AI 学习台源码（index.html / server.py / kb.js / lessons.js / tasks.js / seed 脚本）

reports/                  3 份深度研究报告
  纯零基础到通杀云计算比赛-深度研究报告.md
  零基础备赛计划-云计算项目-GitHub深度研究报告.md
  学习方法-全球全网深度研究报告.md

exam/                     正式技术文件与试卷（11 份）
  第三届山东省职业技能大赛技术工作文件-云计算项目.pdf
  试卷文档/                A卷/B卷 题面 + 答案与解析（docx + pdf）
  环境检查报告.txt / 重装说明-从哪开始.txt

rpg/                      cloud-rpg-repo 学习小站（HTML 互动页 + 9 篇 docs + mock-exam 等 labs）
wsc-lab/                  wsc-cloud-lab 云原生实训站（index.html、selftest.js、labs、local-cloud 编排与脚本）

```

## 没放进仓库的内容（避免仓库臃肿与隐私泄露）

- 大体积文件未收录：`.venv` 虚拟环境、十几个 GB 的视频课、7GB 比赛机镜像、1.5GB 考场完整包 zip、410MB 本地云 data、272MB AWS 官方文档 PDF、760MB 知识库采集数据、第三方知识库站点（`.git`+multiskill 117MB）。
- 已剔除临时文件：`pip-*`、`tmp*`、`__pycache__`、`.pyc`。
- 已脱敏：个人用户名路径、个人邮箱、真实姓名、学校名、手机号、官方测试平台链接/账号/逆向报告（**未公开**）；完整保留的仅是通用学习资料与本地训练环境源码。

## 本地训练账号（仅本地模拟，不是任何真实平台密码）

- 赛场：http://127.0.0.1:8766/
- SunGame 本地模拟版：事件代码 `test`，用户名 `user_1`，密码 `GameDay@2026`
- RDS MySQL：库 `test` / `sql_lab`，账号 `gameday`，密码 `GameDay@2026`

## 许可与声明

仅供学习与赛前训练使用。请勿将本地训练端口、默认密码部署到公网；由此产生的风险自负。资料中的第三方公开赛题、PDF 版权归原赛事主办方所有。