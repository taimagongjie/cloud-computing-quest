# 云梯 · 云计算一体化学习平台

把桌面所有云计算备赛资料（课程 / 题库 / 讲义 / 速查 / 试卷 / 模拟考场 / 本地真实实训环境）**整合成一个全新的单页学习平台**：
一个真正的学习环境：**左边课程目录（12 课）→ 中间课文 + 学习目标 + 动手练一练 + 随堂小测 + 课堂笔记 + 朗读本课 → 右边真实终端边学边练**；顶部只有 6 个标签：学习 / 课程 / 刷题 / 模拟考 / 资料 / 真机工具。桌面和 GitHub Pages 完全一致。

## 🌐 在线访问

GitHub Pages：https://taimagongjie.github.io/cloud-computing-quest/

## ✨ 平台功能（v5 · 学习环境版）

### CloudLab 统一学习工作台（推荐）

本机启动后打开 **http://127.0.0.1:8766/academy**：Linux、Docker、SQL、Python、AWS CLI、下载与传输六科合在同一个页面，一次只练一题。采用本地离线 xterm.js 真实终端与 CodeMirror 编辑器，支持示范命令、提示、逐题判分、进度保存和 Python 文件保存运行；无需访问外网。`/exam` 为官方 SUN GAME 流程的全真考试模式，`/easy` 为赛题极简模式。

| 模块 | 内容 |
|---|---|
| 📖 学习（默认首页） | 左侧 12 课目录 + 学习进度，中间 Markdown 课文（官方赛制通关课 12 课），右侧内嵌真实终端边学边练，一键标记已学/下一课；左下角直达赛题任务书 / 赛前冲刺路线 |
| 🗺️ 赛前冲刺路线 | 按本届赛制 6 段（约 6 小时）任务打卡，勾选进度自动保存，每段直达对应课程 / 赛题任务书 / SUNGAME |
| 📚 课程中心 | 21 门课 + 讲义在平台内直接阅读（HTML 内嵌 / Markdown 渲染），可标已读 |
| ⚡ 理论题库 226 | 官方理论题库 226 题（单选 154 / 多选 34 / 判断 38）：顺序练习、随机练习、错题本、20 题模拟考试（20 分钟计时自动交卷） |
| 🎮 情境闯关 60 | 原 60 题情境闯关页内嵌 |
| 🏆 模拟考场 | PVE 模拟考场 / AWS 五站通关模拟器 / 离线仿真训练台 / 理论刷题台 / 满分操作手册 |
| 🖥️ 真机实训 15 个环境 | **平台内嵌全真模拟环境工作台**：**官方样题任务书（12 项 · 真实开通 EC2/ALB/RDS/EFS 并判分）** / **SUNGAME 比赛平台（官方同款界面）** / **AWS 管理控制台（us-east-1 官方风格）** / 网页真实终端 / Linux / Docker / SQL / Python / AWS CLI / 下载 / 全真赛场 / 手把手带学 / 学习中心 / 闯关门 / AI智学台，页面内直接切换操作 |
| 📖 资料库 · 速查 | 166 篇 Markdown 全文搜索 + 阅读器，**按赛项相关度筛选（核心 49 / 辅助 53 / 拓展 64）**，附命令速背手册与 **官方权威参考导航**（AWS GameDay / Skill Builder / AWS CLI / EC2 / VPC / IAM / Docker / MySQL 官方文档） |
| 📄 试卷与报告 | 官方技术工作文件 PDF、A/B 卷题面与答案解析、3 份深度研究报告 |
| 🤖 AI 智学台 | 本地 AI 陪学工具启动说明与入口 |\n| 🧩 源码中心 | trainer / rpg / wsc-lab / AI智学台 / 平台本体全部源码入口与目录结构 |

## 🚀 怎么用

**桌面版**：双击 `index.html`（或 `00-从这里开始.html` 自动跳转）。

**本地真实实训平台**：先确认已启动，再打开 http://localhost:8766/portal
- 启动：双击 `我的文件\01_云计算\AWS_GAMEDAY_US_EAST_1\启动美国区赛场.bat`
- 常用入口：`/contest` **官方样题任务书（12 项 · 真实开通服务器/负载均衡/数据库/文件系统并判分）**、`/sun` **SUNGAME 比赛平台（官方同款界面，提交网址真实判分）**、`/aws-console` **AWS 管理控制台（us-east-1 官方风格）**、`/terminal` 网页真实终端、`/linux /docker /sql /python /aws-cli /download` 六科判分、`/portal` 一体化门户、`/coach` 手把手带学（18 步）、`/study` 学习中心
- 环境自愈：本地 AWS API（moto）掉线时，平台会自动拉起并重跑种子脚本恢复赛场架构
- 本地训练账号（仅本机模拟）：SunGame 事件码 `test` / 用户 `user_1` / 密码 `GameDay@2026`；MySQL 库 `test`、`sql_lab`，账号 `gameday`，密码 `GameDay@2026`

## 📁 目录结构

```
index.html                全新「云梯」一体化学习平台（唯一入口）
00-从这里开始.html         自动跳转到 index.html
quiz/                     题库 questions.js（226 题）+ 情境闯关60题.html + PVE模拟考场.html + 理论刷题台.html
data/library.js           165 篇 Markdown 文档数据（资料库使用）
courses/                  21 份零基础课程（HTML / Markdown）
reference/                备赛资料库（70+ 讲义、速查卡、模板、公开赛题、awslab、AI智学台等）
reports/                  3 份深度研究报告
exam/                     官方技术文件 PDF + A/B 卷题面与答案解析 + 环境检查报告
rpg/                      cloud-rpg-repo 学习小站
wsc-lab/                  wsc-cloud-lab 云原生实训站
trainer/                  本地真实实训平台源码（engine/scripts/docker_lab/efs/nginx/server/sql/ec2）
```

## 🔐 说明

- 本平台是学习用的非官方整合，与赛事组委会无关；正式比赛禁止使用 AI / AIGC 辅助。
- 大体积文件未放入仓库（视频课、7GB 比赛机镜像、1.5GB 考场 zip、`.venv`、第三方知识库站点等），仅保留轻量源码与学习资料（共约 35MB）。
- 已脱敏：个人路径 / 邮箱 / 姓名 / 学校 / 手机号，以及官方测试平台链接与账号信息均未公开。
- 资料中的第三方公开赛题、PDF 版权归原赛事主办方所有。