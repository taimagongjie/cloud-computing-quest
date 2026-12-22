# 05 · 黑客马拉松 / GenAI 赛道攻略

> 核心参考（先读这两篇，比任何教程都值钱）：
> - 《How to Win an AWS Builder Center Hackathon》：**动笔前先读评审标准** https://builder.aws.com/content/3JoATYYAOHYRZc2QzoBB9VZDB7e/how-to-win-an-aws-builder-center-hackathon-without-losing-sleep
> - 《How to Win a Hackathon — From a Judge》：评委视角 https://towardsaws.com/how-to-win-a-hackathon
> - Devpost 官方 Demo 视频技巧 https://devpost.com/hackathon-video-tips

## 一、评审标准拆解（几乎所有 AWS 黑客松都是这五维）

| 维度 | 权重倾向 | 拿分动作 |
|---|---|---|
| 问题契合 | 高 | 开头 30 秒讲清楚「给谁解决什么痛点」，最好有真实用户/数据 |
| 技术实现 | 高 | AWS 服务用得对、架构合理、**用上新服务（Bedrock AgentCore/Strands）** |
| 创新 | 中 | 贴热点（评委记得住）；组合已有服务做出独特体验也算创新 |
| UX/演示 | 中 | 界面不用好看但要能流畅跑通核心流程 |
| Demo/视频 | 高 | 见下节脚本，这是「最后一公里」，多数人死在这 |

**动作**：报名后第一件事，把比赛页 judging criteria 逐条复制进表格，每条写上「我的实现对应什么」。

## 二、48 小时作战表（以两天黑客松为例）

| 时段 | 任务 |
|---|---|
| T+0 ~ T+2h | 全队读规则 → 定题（用「痛点 × 可演示」双筛选：讲不清用户是谁的题直接毙掉） |
| T+2h ~ T+6h | 架构定稿（就用 [02-计划] Day 2 的底座改造）+ 拆任务分工 |
| T+6h ~ T+20h | 核心功能开发：只做**一条能完整跑通的主流程**，其余全砍 |
| T+20h ~ T+26h | 打磨演示路径：准备真实数据/真实输入（评委要看到真东西跑起来） |
| T+26h ~ T+34h | 录 Demo 视频（脚本见下）+ 架构图 + README |
| T+34h ~ T+44h | 内测：给不在这个项目的人演示，卡顿处修复；准备答辩 Q&A（§四） |
| T+44h ~ 提交 | 提交表单材料复查（视频链接能打开？GitHub 是 public？） |

## 三、Demo 视频脚本（60-90 秒黄金结构）

```
0-10s   痛点：一句话 + 一个真实场景画面（不谈技术）
10-50s  核心演示：真实输入 → 运行 → 结果（无剪辑长镜头最有说服力）
50-65s  架构一闪：架构图 + 点名的 AWS 服务清单（评委核对技术栈用）
65-80s  价值与展望：一句话总结收益 + Roadmap 一行
```

要点：①先演示后解释；②提前写逐字稿并排练 2 遍；③别炫转场特效，评委看的是产品；④声音清晰 > 画质。

## 四、答辩 Q&A 弹药库（提前备好）

1. 为什么选这些 AWS 服务？（→ [03-手册]§C 选型口诀）
2. 和 ChatGPT 直接写有什么区别？（→ 私有数据 RAG + 工具调用 Agent + 可部署可扩展）
3. 规模化方案？（→ 无服务器自动扩缩 + CloudFront + DynamoDB on-demand）
4. 数据安全？（IAM 最小权限 / 加密 / 不存敏感日志）
5. 商业模式一句话。

## 五、可复用的三大项目模板（改场景 = 新作品）

| 模板 | 技术栈 | 适合题目 |
|---|---|---|
| ① 私有文档问答（RAG） | S3 + Bedrock Knowledge Base + 简单前端 | 企业知识库/学习助手/客服 FAQ |
| ② 审查/分析 Agent | Strands Agent + 自定义工具 + Bedrock | 内容合规审查、简历分析、报告生成 |
| ③ 多 Agent 协作 | 多个 Strands Agent + AgentCore Runtime | 复杂工作流：数据采集→分析→报告 |

> 中文实战参考：广告审查 Agent https://aws.amazon.com/cn/blogs/china/product-ad-review-agent-with-strands-sdk-bedrock ｜ 多智能体回测 https://builder.aws.com/content/3GkFg59N9YHytRAV0rLr4bHgD1Q/amazon-bedrock-agent-core-strands

## 六、差异化技巧（评委每天看 100 个项目）

1. **用最新的服务**：AgentCore/Strands 2026 年的比赛中还在加分期，用的人少
2. **贴热点**：评委记住「和新闻热点绑定的项目」
3. **有真实用户/数据**：哪怕 10 个人用过，也比「假想用户」强十倍
4. **完成度 > 野心**：评委只见识过太多「宏伟 PPT + 不能跑的 demo」
5. **一次过**：很多比赛评委看完 demo 立刻打分、无复评——任何「到时候再修」的 bug 都是致命的

## 七、找比赛

- Devpost 关键词订阅：https://devpost.com 搜 "AWS" / "Bedrock" / "Amazon"
- AWS 官方社区（比赛情报 + 获奖者复盘帖）：https://builder.aws.com
- Prize 级别参考：Amazon Developer Hackathon 2026 总奖金 $138K（https://amazonappdev2026.devpost.com）；AWSHacks Bedrock 赛道（https://awshacks-2026.devpost.com）
