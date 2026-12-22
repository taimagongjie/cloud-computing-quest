# DESIGN.md — 离线学习门户设计规范（Kimi K3 风格）

> 本规范是所有前端页面的最高准则。先读它，再写任何页面。
> 参考：agent-design.com《How to Design UI with Kimi K3》《Best UI Templates for Kimi K3》。

## 0. 反模式（最先看，硬禁令）
- 禁止紫色渐变（violet hero / purple gradient）。
- 禁止 Inter 作为默认字体。
- 禁止"圆形图标 + 三等分卡片"网格。
- 禁止凭空发明 token、颜色、章节。
- 禁止形容词式描述（"高级""现代"）——只用 token 和具体数值。
- 禁止一次生成整页：一次一个命名区块，截图核对后再继续。
- 禁止超出 brief 的章节、路由、依赖。

## 1. 字体（Type）
- 标题族：`"Noto Serif SC", "Songti SC", "Source Han Serif SC", Georgia, serif`。
- 正文族：`"PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif`。
- 代码族：`"IBM Plex Mono", "JetBrains Mono", Consolas, monospace`。
- 字阶：12 / 13 / 14 / 16 / 19 / 24 / 32 / 44 px。行高 1.45–1.75。

## 2. 颜色角色（Color roles）
| 角色 | 深色 | 浅色 |
|---|---|---|
| background | `#0f1115` | `#f4f1ea` |
| surface | `#171a21` | `#fffdf8` |
| surface-2 | `#1e222b` | `#efe9dd` |
| border | `#2a2f3a` | `#d8d0c2` |
| text | `#e8e5de` | `#22201c` |
| muted | `#8b93a1` | `#6f6a60` |
| accent | `#e8a33d` (琥珀) | `#b26a00` |
| accent-2 | `#4fb0a5` (青) | `#1f7a70` |
| danger | `#d9604f` | `#b3382a` |

## 3. 间距节奏（Spacing）
- 基准 4px；常用 8 / 12 / 16 / 24 / 32 / 48 / 64。
- 内容最大宽度 1120px；阅读宽度 760px。
- 卡片圆角 10px；按钮 8px；无大圆角滥用。

## 4. 命名布局区块（Named sections）
1. `rail` — 左侧固定导航（品牌 + 分区）。
2. `topbar` — 顶部工具条（搜索 / 主题 / 进度）。
3. `hero` — 非对称 55/45 分栏（左标题+CTA，右状态面板）。
4. `path` — 学习路径（时间轴，非等宽卡片）。
5. `library` — 文档库（列表 + 搜索 + 标签）。
6. `bank` — 题库（分类 + 题目 + 答案折叠）。
7. `lab` — 环境（命令块 + 步骤）。
8. `community` — 社区/公社（打卡 + 笔记 + 积分）。
9. `footer`.

## 5. 动效上限（Motion caps）
- 过渡 120–180ms，仅 opacity / transform。
- 无旋转、无弹跳、无自动轮播。

## 6. 截图闭环（Screenshot-in-the-loop）
每完成一个区块：打开预览 → 截图 → 回看 → 指出具体问题 → 只改该区块文件。
不用"紧凑一点"这类形容词，用"标题与正文间距增加 8px"。

## 7. 工作流
- 一次一个区块；先确认 token 与禁令，再动手。
- 用户说"按 K3 设计"时，先读本文件并复述禁令，再开始。
