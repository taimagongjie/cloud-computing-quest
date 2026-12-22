# AWS 免费资源薅羊毛指南（2026）

> ⚠️ 重要：账号注册需要你本人的邮箱、手机号验证和信用卡（预授权 $1，不扣费）。**我无法替你完成注册**，因为实名验证必须你本人操作。以下是最详细的注册步骤，照着做 10 分钟搞定。

## 1. AWS Free Tier（新账户免费套餐）
### 1.1 2026 新规则
- 新客户**立得 $100 服务抵扣金**，完成 Explore AWS 任务**再得最多 $100**，合计最高 **$200 / 6 个月**。
- **30+ 服务永久免费**（在月度限额内），不过期。
- 免费计划 6 个月后或抵扣金用完自动关闭，不会扣费（除非升级付费计划）。
- 抵扣金创建后 **12 个月过期**（与 6 个月窗口分开计算）。
- 新账户支持 90+ 服务（精选服务），付费计划可用全部服务。

### 1.2 领取步骤（详细版，照着做 10 分钟搞定）

#### 第 1 步：注册 AWS 账号
1. 打开 https://aws.amazon.com/free/ → 点击"创建免费账户"
2. 输入邮箱（建议用常用邮箱，后续登录都要用）
3. 设置密码（至少 8 位，含大小写、数字、特殊字符）
4. 输入账户名（如 "WSC2026备赛"）
5. 选择"个人"账户类型

#### 第 2 步：填写联系信息
6. 姓名、姓氏（用拼音，与信用卡一致）
7. 国家/地区：China
8. 地址：中文拼音地址（与信用卡账单地址一致）
9. 电话：手机号码，格式如 +86 138 0000 0000

#### 第 3 步：信用卡验证（关键！）
10. 输入信用卡号（Visa/MasterCard/JCB/美国运通均可）
11. 输入到期日和 CVV 安全码
12. AWS 会预授权 $1（约 7 元人民币），**不会扣费**，只是验证卡片有效性
13. 如果没有信用卡，可以用虚拟信用卡（如某些银行的网络支付卡）

#### 第 4 步：手机验证
13. 输入手机号码
14. 点击"发送验证码"
15. 输入收到的短信验证码（国内手机通常能收到）

#### 第 5 步：选择支持计划
14. 选择"Basic Support"（免费）
15. 点击"完成注册"

#### 第 6 步：登录控制台并设置护栏（必做！）
15. 登录 AWS 控制台：https://console.aws.amazon.com/
16. 点击右上角账户名 → "我的账户" → 确认"免费计划"状态
17. 点击服务 → 搜索"Billing" → 进入账单控制台
18. 左侧"预算" → 创建"零支出预算"（Zero spend budget）
19. 设置阈值：$0，接收邮件告警
20. 这样任何超出免费额度的消费都会立即收到邮件提醒

#### 第 7 步：领取额外 $100 抵扣金
21. 控制台 → 搜索"Explore AWS" → 完成入门任务
22. 每完成一个任务可获得额外抵扣金，最多 $100
23. 合计 $200 抵扣金，6 个月内有效

#### 常见问题
- **信用卡被拒**：尝试换一张卡，或确保卡片开通了国际支付
- **短信收不到**：检查手机号格式是否包含 +86，或尝试语音验证
- **注册页面卡死**：清除浏览器缓存，或用无痕模式重新注册
- **中国区 vs 全球区**：比赛用 AWS 全球区（如 us-east-1），免费额度更多；宁夏区域 (cn-northwest-1) 需要单独账号，免费额度较少

### 1.3 免费层常用配额（永久免费）
| 服务 | 免费额度 |
|---|---|
| EC2 | 750 小时/月 t2.micro/t3.micro |
| S3 | 5GB 标准存储 + 20000 GET + 2000 PUT |
| RDS | 750 小时/月 db.t2.micro + 20GB 存储 |
| DynamoDB | 25GB 存储 + 读写容量 |
| Lambda | 100 万次调用/月 + 40 万 GB-秒 |
| ELB | 750 小时/月 ALB/NLB |
| CloudWatch | 5GB 日志 + 10 个告警 |
| SNS | 100 万次发布/月 |
| SQS | 100 万次请求/月 |
| EBS | 30GB 免费 |
| Data Transfer | 15GB/月出站 |

## 2. AWS Student Rewards（学生奖励，最高 $579）
### 2.1 内容（2026 新项目）
- **12 个月 Skill Builder Premium**（价值 $449）：900+ 课程、hands-on labs、认证备考。
- **$10 AWS credits**：7 个徽章。
- **$20 AWS credits**：14 个徽章。
- **$100 AWS Foundational 认证考试券**：21 个徽章。
- 合计 **$579**。

### 2.2 领取步骤
1. 加入 AWS Builder Center：https://builder.aws.com/
2. 通过 SheerID 验证学生身份（18+ 高校学生，通常几分钟通过）。
3. 完善 Profile（上传照片、填写 About）→ 解锁 12 个月 Skill Builder Premium。
4. 在社区发文章、评论、保持活跃赚徽章 → 解锁 credits 和考试券。
5. 国内学生如无 SheerID 支持，用学校邮箱试试 AWS Educate。

## 3. AWS Educate（免费学习 + labs）
- 免费云计算技能培训 + 职业路径。
- 部分学生可获得 $100 credits（视地区/项目）。
- 入口：https://aws.amazon.com/education/awseducate/

## 4. AWS Activate（创业团队，最高 $200,000）
- 面向初创公司，通过创业加速器/投资人+合作伙伴推荐可获得 credits。
- 金额最高 $200,000（视项目阶段）。
- 入口：https://aws.amazon.com/activate/

## 5. GitHub Student Developer Pack（学生免费工具包）
- 80+ 免费工具，价值 $700+/年。
- 包含 AWS/Azure/GCP 等云 credits、JetBrains 许可证、GitHub Pro、MongoDB Atlas $50 credits 等。
- 2026 变化：Copilot 报名暂停、DigitalOcean credit 取消。
- 领取：https://education.github.com/pack（用学校邮箱验证）。

## 6. 其他免费云资源（2026）
- **Azure for Students**：$100 credits（无需信用卡，学生验证）。
- **Google Cloud**：新用户 $300 credits（90 天）。
- **Oracle Cloud Free Tier**：永久免费 VM（ARM 4 核 24GB）+ $300 credits。
- **Cloudflare Workers**：免费 10 万请求/天。
- **Vercel / Netlify**：免费托管。
- **Killercoda / Play with Docker**：浏览器内免费实验环境。

## 7. 防扣费护栏（必做）
1. **零支出预算**：AWS Budgets → Zero spend budget → 邮件告警。
2. **成本异常检测**：Cost Anomaly Detection 开启。
3. **标签约定**：Project / Environment / Owner / DeleteAfter。
4. **清理仪式**：每次实验后删除所有资源（注意快照、EIP、NAT GW、LB、日志组）。
5. **第二天复查**账单面板，确认费用归零。
6. 控制台首页 Cost and Usage widget 记录：账户计划、抵扣金余额、过期日期。

## 8. 实际领取顺序建议
1. 注册 AWS Free Tier（$200）→ 设零支出预算。
2. 加入 Builder Center 验证学生 → 拿 12 个月 Skill Builder Premium。
3. 赚徽章 → $30 credits + $100 考试券。
4. 验证 GitHub Student Pack → Azure $100 + 其他工具。
5. 需要更多资源 → Google Cloud $300 + Oracle 永久免费 VM。

## 9. 官方链接
- AWS Free Tier：https://aws.amazon.com/free/
- AWS Student Rewards：https://builder.aws.com/ → Student Rewards
- AWS Educate：https://aws.amazon.com/education/awseducate/
- AWS Activate：https://aws.amazon.com/activate/
- GitHub Student Pack：https://education.github.com/pack
- AWS Builder Center：https://builder.aws.com/
- AWS Skill Builder：https://skillbuilder.aws/
