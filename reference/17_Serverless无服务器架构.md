# Serverless 无服务器架构（2026，ELI5）

## 1. 什么是 Serverless
**ELI5**：你不用买服务器、不用装系统、不用管扩容。你只写代码，云厂商帮你跑，用多少付多少，像"按次计费的出租车"。
- **FaaS (Function as a Service)**：AWS Lambda、Azure Functions、GCP Cloud Functions。
- **BaaS (Backend as a Service)**：托管数据库、认证、存储。

## 2. 核心概念
- **事件驱动**：函数由事件触发（HTTP、队列、定时、文件上传）。
- **无状态**：函数实例随时可被替换；状态存外部（DB/缓存）。
- **自动扩缩**：从 0 到数千并发，按需。
- **冷启动**：首次调用需初始化运行时，有延迟。

## 3. Lambda 最佳实践 (2026)
- **内存/CPU**：内存决定 CPU，合理 right-sizing。
- **冷启动优化**：SnapStart (Java)、Provisioned Concurrency、ARM64 (Graviton) 省钱。
- **包大小**：精简依赖，用 Lambda Layers。
- **环境变量**：配置外部化。
- **并发控制**：Reserved Concurrency 防止下游被打爆。
- **幂等性**：函数可能重试，保证幂等。
- **监控**：CloudWatch Logs/Metrics/X-Ray。

## 4. 常见架构模式
- API Gateway + Lambda + DynamoDB（REST API）。
- S3 事件 → Lambda → 处理文件。
- EventBridge 定时 → Lambda（批处理）。
- SQS → Lambda（异步处理）。
- Step Functions（工作流编排）。

## 5. 成本模型
- 按调用次数 + 执行时间 (GB-秒) 计费。
- Free Tier：每月 100 万次调用 + 40 万 GB-秒。
- 适合：间歇性、事件驱动、低延迟要求不极致的场景。
- 不适合：长时运行、高并发稳定负载（EC2/Fargate 更便宜）。

## 6. 局限与挑战
- 冷启动延迟（ms-s 级）。
- 执行时间限制（Lambda 最大 15 分钟）。
- 调试复杂（分布式追踪）。
- 厂商锁定（API/触发器差异）。

## 7. 学习资源
- AWS Lambda 文档：https://docs.aws.amazon.com/lambda/
- AWS Serverless Application Model (SAM)
- Serverless Framework
- AWS Well-Architected Serverless Lens
- shattered.io / anhtu.dev 2026 教程
