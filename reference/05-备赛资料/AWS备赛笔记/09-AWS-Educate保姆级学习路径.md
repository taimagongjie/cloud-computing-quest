# 09 · AWS Educate 保姆级学习路径（学校版，含视频教程）

> 背景：学校发的《AWS Educate 注册向导》要求你用这个平台学/练。
> 本文件 = 在 Educate 平台上**学什么 → 配什么视频 → 做什么实验 → 拿什么徽章**的完整路线，28 天（4 周）走完，最后接回比赛知识库。
> 前置动作：按 [08-AWS-Educate注册指南.md](08-AWS-Educate注册指南.md) 完成 10 步注册（10 分钟）。
>
> 🎬 **配套本地视频**（不用联网，已存在 `D:\Desktop\aws\videos\`）：
> - 第 1 讲《AWS Educate 注册保姆级教程》≈3.5 分钟 —— 对应本文件「前置动作」
> - 第 2 讲《平台导览与 28 天学习路线》≈3.8 分钟 —— 就是本文件的速览版
> - 第 3 讲《五大核心服务沙箱实验指南》≈3.2 分钟 —— 对应第 2 周的六个实验
> - 外加《AWS 基础教程（简体中文）》24 集全套（约 2.5 小时，第 1 周配套）
> - 索引：[videos/README.md](videos/README.md)

---

## 一、先认识你的「练功房」：AWS Educate 平台全景

登录 https://awseducate.com （或从注册页进入）后，你手里有 5 样东西：

| 板块 | 是什么 | 怎么用 |
|---|---|---|
| **课程库** | 免费、自定进度的在线课程（视频 + 文字 + 测验），涵盖云计算/存储/安全/AI/ML | 按下方「学习主线」顺序刷 |
| **Career Pathways（职业路径）** | 多门课串成的路径：Machine Learning、Data、Cloud Support 等方向 | 学完主线后选 1 条深挖 |
| **沙箱实验室（Sandbox Labs）** | 免费的 **真实 AWS 控制台** 练习环境——**只需邮箱、无需信用卡、无需 AWS 账号**，实验结束自动回收资源 | 每个知识点配的「动手」都在这里做 |
| **Portfolio + 徽章** | 每门课完成并通过课后评估 → 获得数字徽章（经 **Credly** 平台认证，如 "Introduction to Cloud 101"） | 领取后挂到 LinkedIn / 简历 |
| **Job Board** | AWS 官方工作机会列表（中国区岗位持续更新中） | 大二大三后再看，先收藏 |

> 和 Skill Builder 的关系：Skill Builder（https://skillbuilder.aws）是另一个官方免费平台，内容更多（1000+ 资源）。**Educate 是学校指定的主线**，Skill Builder 作为课外补充库即可，两者账号独立。

---

## 二、视频教程总库（先收藏，随计划调用）

### 中文视频（主力，B 站优先）

| 资源 | 内容 | 链接/入口 |
|---|---|---|
| **AWS 基础教程（简体中文）** | B 站全套基础课 | https://www.bilibili.com/video/BV1NE411R7XF |
| **亚马逊云科技官方 B 站** | 专家直播回放 + 点播课 + 在线答疑（订阅页） | https://aws.amazon.com/cn/campaigns/tc-bilibili-subscription-page （B 站搜「亚马逊云科技」官方号） |
| **AWS 官方中文视频中心** | 产品教学、功能与应用场景讲解（可按服务筛选） | https://aws.amazon.com/cn/about-aws/events-and-webinars/video-center/ |
| **官方入门资源中心** | 从 0 到 1：基础概念 + 核心服务 + 成本管理 + 初级动手实验 | https://aws.amazon.com/cn/getting-started/ |
| B 站搜索关键词 | 「AWS 入门」「AWS Educate」「亚马逊云科技 实验」「AWS DeepRacer 教程」 | B 站站内搜索 |

### 英文视频（含金量最高的免费全套课）

| 资源 | 内容 | 链接 |
|---|---|---|
| **freeCodeCamp · CLF-C02 全套认证课（2026 更新版）** | 零基础到能考 Cloud Practitioner 认证，全程跟练 | https://www.youtube.com/watch?v=7HKot-brXFE |
| **TechWorld with Nana · AWS Beginner Course** | 动手向入门课，讲解风格友好 | https://www.youtube.com/c/techworldwithnana （搜 "AWS Tutorial Course for Beginners"） |
| **AWS 官方 YouTube** | re:Invent 大会视频 = 最强进阶课库（免费） | https://www.youtube.com/@aws |

> 看英文课的建议：开 YouTube 中文字幕；freeCodeCamp 的课配合 Educate 沙箱**边看边做**，效果翻倍。

---

## 三、28 天学习主线（逐日任务卡）

> 每天投入 1.5-2 小时即可（学生节奏）。✅ = 该日验收标准。

### 第 1 周 · 建立世界观（概念周）

| 天 | 任务 | 视频/材料 | ✅ 验收 |
|---|---|---|---|
| D1 | 完成 Educate 注册（08 文件）；逛平台 30 分钟 | [08-AWS-Educate注册指南.md](08-AWS-Educate注册指南.md) | 能登录进主页，找到「课程和实验室」入口 |
| D2 | 开课：**Cloud Computing 101** 前半 | Educate 站内课程 | 记下「什么是云/Region/AZ」笔记 5 条 |
| D3 | Cloud Computing 101 后半 + 课后评估 | 同上 | **拿到 "Introduction to Cloud 101" 徽章**（去 Credly 领取） |
| D4 | B 站 AWS 基础教程 第 1-3 集 | BV1NE411R7XF | 能说清 IAM 用户 vs 角色 |
| D5 | 控制台导览：Introduction to AWS Management Console（Educate 内 ≈1 小时课） | Educate 站内 | 能自己找到 S3/EC2/Lambda 服务页 |
| D6 | freeCodeCamp CLF-C02 课 第 1 章（What is cloud/AWS） | youtube.com/watch?v=7HKot-brXFE | 对中英文术语建立映射（IAM/VPC/Subnet） |
| D7 | 复盘 + 官方入门资源中心浏览 | https://aws.amazon.com/cn/getting-started/ | 写 1 页「本周学到的 10 个概念」 |

### 第 2 周 · 沙箱动手周（五件套，全部在 Educate 沙箱里做）

| 天 | 任务 | 配套 | ✅ 验收 |
|---|---|---|---|
| D8 | 沙箱实验①：S3 建桶、上传、开静态网站 | [03-速查手册](03-核心技能速查手册.md)§C | 浏览器打开你的静态页 |
| D9 | 沙箱实验②：IAM 建用户 + 策略（顺便配 MFA 体验） | 官方视频中心搜 IAM | 新用户能列出 S3 桶 |
| D10 | 沙箱实验③：Lambda 写第一个函数 | B 站搜「AWS Lambda 入门 实验」 | 函数返回 "Hello from Lambda" |
| D11 | 沙箱实验④：API Gateway 接 Lambda | 同上 | curl/浏览器访问 API 返回 JSON |
| D12 | 沙箱实验⑤：DynamoDB 建表 + Lambda 读写 | freeCodeCamp 课对应章节 | 数据插入并查询成功 |
| D13 | EC2 体验：启动 t3.micro、SSH 连接、跑个网页、**terminate 释放** | TechWorld with Nana AWS 课 | 理解「不释放会持续计费」（沙箱内虽免费也要养成习惯） |
| D14 | 复盘：手绘一张「用户→API→Lambda→DynamoDB」架构图 | 用 excalidraw/draw.io | 图发朋友圈/给同学讲 5 分钟 |

### 第 3 周 · AI/ML 周（Educate ML 路径 + Bedrock）

| 天 | 任务 | 配套 | ✅ 验收 |
|---|---|---|---|
| D15 | Educate 课程：**Machine Learning Foundations / AI 模块**（路径页里找） | Educate ML 路径 | 完成前 2 课 |
| D16 | 同上，继续推进 + 课后评估 | 同上 | 拿到对应徽章 |
| D17 | B 站/官方视频：Amazon Bedrock 是什么 | 官方视频中心搜 Bedrock | 能讲出「托管大模型 API」 |
| D18 | 动手：Skill Builder 免费「Amazon Bedrock 入门」课 + 官方 10 分钟教程跑一次模型调用 | https://skillbuilder.aws + [03-手册](03-核心技能速查手册.md)§D | 命令行调通 converse API |
| D19 | Educate/官方课：**DeepRacer 基础模块**（如有）+ 看 [04-攻略](04-攻略-DeepRacer.md) | 04 文件 | 理解奖励函数模板 |
| D20 | 注册 DeepRacer Student League，跑第一次训练（学生免费） | https://studentleague.awsdeepracer.com | 第一个模型完赛 |
| D21 | 复盘 + 把 Bedrock/ML 体验写成 3 条「比赛可用点子」 | — | 3 条点子入库 |

### 第 4 周 · 收尾 + 出发周（徽章、求职、参赛）

| 天 | 任务 | 配套 | ✅ 验收 |
|---|---|---|---|
| D22 | 刷完 Educate 主线剩余课程，补课后评估 | — | 主线课程 100% |
| D23 | 领齐徽章：Credly 领取 → 挂 LinkedIn；打开 Portfolio 的「对招聘官可见」开关 | https://www.credly.com/organizations/aws/badges | 徽章主页链接可访问 |
| D24 | 启动 CLF-C02 备考：freeCodeCamp 全套课补完 + Skill Builder 练习题 | https://skillbuilder.aws | 完成第 1 遍练习题 |
| D25 | 选定第一场比赛：按 [README 决策图](README.md)（DeepRacer 或 GenAI 黑客松） | 01 文件 | 报名成功 |
| D26-28 | 用 [02-三天速成计划](02-三天速成计划.md) 正式参赛（此时你已有 4 周功底，Day 1-2 会非常轻松） | 02/05 文件 | 首次提交作品 |

---

## 四、沙箱实验室使用须知（少踩坑）

1. **会话有时长限制**：沙箱是临时环境，用完即回收——所以实验要一口气做完，重要产出（如代码、架构图）**存在本地**，别存在沙箱里
2. 每个实验开始前读一遍页面上的说明和预计时长；实验中途别关标签页太久
3. 沙箱里免费 ≠ 习惯免费：依然要「用完删资源」，这是给将来用真账号立的规矩（防扣费清单见 [03-手册](03-核心技能速查手册.md)§H）
4. 卡住了先看实验页面自带的 hint/文档，再搜 B 站同名实验，最后问老师/同学

## 五、徽章与求职（学校让你练的隐性价值）

1. 每门课「完成 + 通过课后评估」后，徽章要在 **Credly** 上领取：https://www.credly.com/organizations/aws/badges
2. 领到的徽章一键分享到 LinkedIn / 微信简历 / 求职材料——这是**官方背书的技能证明**，比自述「会 AWS」有说服力
3. 目标徽章清单（按本计划可拿）：Introduction to Cloud 101 → ML 相关徽章 → DeepRacer 徽章
4. 顺手把 Portfolio 里 "share your portfolio with recruiters" 打开（学校 PDF 第 12 步）——AWS 官方 Job Board 会检索你的技能

## 六、常见问题

- **注册/加载延迟** → 按官方提示切 4G/5G 网络（见 [08 文件](08-AWS-Educate注册指南.md)）
- **密码不符** → ≥8 位 + 1 字母 + 1 数字 + 1 特殊字符
- **课程里没有某门课** → 平台课程库会更新；找不到就去 Skill Builder 搜同名免费课替代
- **沙箱到期/资源消失** → 正常回收机制，重开实验即可
- **学到一半发现学校还有别的任务** → 优先完成学校指定的课程/评估（通常对应徽章，可能有老师核查进度），再走本计划的顺序

## 七、学完去哪（衔接比赛知识库）

本计划 D26-28 起，你将带着 4 周功底重新进入主线作战体系：

- 比赛 → [01-比赛全景清单](01-比赛全景清单.md)
- 作战计划 → [02-三天速成计划](02-三天速成计划.md)
- 代码模板 → [03-核心技能速查手册](03-核心技能速查手册.md)
- 三条赛道专项 → 04 / 05 / 06 文件
- 全部链接 → [07-资源索引](07-资源索引.md)
