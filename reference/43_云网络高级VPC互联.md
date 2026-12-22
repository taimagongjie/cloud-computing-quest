# 云网络高级：VPC 互联与 PrivateLink（2026，ELI5）

## 1. 为什么需要 VPC 互联
**ELI5**：把不同 VPC（不同团队/环境/账号）连成一个网络，就像把不同小区的水管连通，但控制谁可以访问谁。

## 2. 三种互联方式
### 2.1 VPC Peering（对等连接）
- **原理**：两个 VPC 之间建立私有网络连接，流量不经过公网。
- **优点**：简单、低延迟、免费（跨 AZ 收费）。
- **缺点**：不传递路由（非传递性），大规模组网复杂（N^2 连接）。
- **适合**：2-3 个 VPC 的简单互联。

### 2.2 Transit Gateway (TGW)
- **原理**：中心枢纽，所有 VPC 和 VPN/专线连接到 TGW，TGW 负责路由。
- **优点**：集中管理、可扩展（数千 VPC）、支持多云/混合。
- **缺点**：额外成本、额外跳数（延迟略高）。
- **适合**：多 VPC、多账号、多区域、混合云。

### 2.3 VPC Lattice
- **原理**：应用层网络，基于服务发现和策略路由，不依赖 IP。
- **优点**：服务级路由、自动发现、零信任。
- **缺点**：较新，生态仍在建设。
- **适合**：微服务架构、服务网格替代。

## 3. PrivateLink（私有服务访问）
- **原理**：通过 Interface Endpoint (ENI) 私有访问 AWS 服务（S3/DynamoDB）或第三方服务，流量不走公网。
- **优点**：安全、合规、低延迟。
- **缺点**：每服务一个端点，成本累积。
- **适合**：安全要求高的环境、合规需求。

### 3.1 VPC Endpoint 类型
- **Gateway Endpoint**：免费，S3/DynamoDB，通过路由表。
- **Interface Endpoint**：基于 PrivateLink，ENI + 安全组，按小时+流量计费。
- **Gateway Load Balancer Endpoint**：第三方防火墙/IDS 插入。

## 4. 选择指南
| 场景 | 推荐 | 原因 |
|---|---|---|
| 2-3 VPC 简单互联 | VPC Peering | 简单、免费 |
| 多 VPC/多账号/多区域 | Transit Gateway | 集中管理、可扩展 |
| 微服务/服务级路由 | VPC Lattice | 应用层路由 |
| 私有访问 AWS 服务 | VPC Endpoint | 安全、合规 |
| 跨账号服务暴露 | PrivateLink | 安全、可控 |
| 第三方防火墙/IDS | GLB Endpoint | 透明插入流量 |

## 5. 最佳实践
- **TGW 路由域**：按环境/团队分路由域，隔离流量。
- **TGW 流日志**：审计流量。
- **PrivateLink 安全组**：仅允许必要来源。
- **DNS 解析**：Private Hosted Zone + Route 53 Resolver。
- **成本优化**：Gateway Endpoint 免费，优先使用。
- **冗余**：跨 AZ 部署端点。

## 6. 常见问题
- VPC Peering 非传递性（A-B、B-C 不意味着 A-C）。
- CIDR 重叠导致 Peering/TGW 失败。
- TGW 路由表配置错误导致流量黑洞。
- PrivateLink 端点安全组未放行。
- 跨区域 TGW 需要 Peering Attachment。

## 7. 学习资源
- AWS 白皮书：Building a Scalable and Secure Multi-VPC AWS Network Infrastructure
- Medium：AWS Advanced Networking: VPC Peering, Transit Gateway, PrivateLink
- DEV Community：AWS Networking Decision Guide
- martinuke0.github.io：Mastering AWS Transit Gateway
- AWS 文档：https://docs.aws.amazon.com/vpc/
- Skillsoft：Advanced AWS Networking and Hybrid Connectivity
