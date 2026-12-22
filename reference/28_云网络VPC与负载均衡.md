# 云网络 VPC 与负载均衡（2026，ELI5）

## 1. 什么是 VPC
**ELI5**：云上的"私人小区"。你自己划定地盘（CIDR 段），控制谁能进来、谁能出去，内部资源私下通信，外部通过门禁（IGW/NAT）访问。

## 2. VPC 核心组件
- **CIDR 块**：VPC 的 IP 地址池（如 10.0.0.0/16）。
- **子网 (Subnet)**：VPC 内分区，公有子网（有 IGW）和私有子网（无 IGW）。
- **路由表 (Route Table)**：决定流量去向，本地/IGW/NAT/对等连接。
- **网关 (IGW)**：VPC 与互联网通信的门。
- **NAT Gateway/Instance**：私有子网出网，外网不能主动进。
- **安全组 (SG)**：实例级防火墙，有状态，默认拒绝入站。
- **NACL**：子网级防火墙，无状态，补充 SG。
- **VPC 对等连接 (Peering)**：两个 VPC 私网互通。
- **Transit Gateway (TGW)**：多 VPC 集中枢纽，简化组网。
- **VPC Endpoint**：私有访问 AWS 服务（S3/DynamoDB），不走公网。
- **PrivateLink**：跨 VPC/账号私有服务暴露（如 SaaS 提供商）。

## 3. 负载均衡 (Load Balancer)
### 3.1 类型
- **ALB (Application Load Balancer)**：Layer 7，基于路径/主机名路由，适合 HTTP/HTTPS、微服务。
- **NLB (Network Load Balancer)**：Layer 4，基于 IP/端口，超低延迟、百万并发，适合 TCP/UDP。
- **GLB (Gateway Load Balancer)**：第三方防火墙/IDS 插入流量路径。
- **CLB (Classic Load Balancer)**：旧版，已不推荐。

### 3.2 核心概念
- **Target Group**：后端服务器组（EC2/IP/Lambda）。
- **健康检查**：定期探测后端健康，不健康自动剔除。
- **监听器 (Listener)**：端口+协议，转发规则。
- **SSL 卸载 (SSL Termination)**：LB 处理 HTTPS，后端用 HTTP（减轻后端压力）。
- **会话保持 (Sticky Session)**：同一用户请求固定后端。

## 4. 云厂商负载均衡对比
| 厂商 | L7 | L4 | 网关 | 跨区域 |
|---|---|---|---|---|
| AWS | ALB | NLB | GLB | Route 53 ARC / Global Accelerator |
| Azure | Application Gateway | Load Balancer | - | Front Door / Traffic Manager |
| GCP | Cloud HTTP(S) LB | Cloud TCP/UDP LB | - | Global External LB |

## 5. CDN (内容分发网络)
- **作用**：静态资源缓存到边缘节点，离用户更近，降低延迟和源站压力。
- **原理**：DNS 解析到最近边缘节点，命中则返回，未命中回源。
- **服务**：CloudFront (AWS)、Azure CDN、Cloud CDN (GCP)、Cloudflare、Akamai。
- **适合**：静态网站、图片/视频、软件下载、API 加速。
- **不适合**：动态个性化内容（需绕过缓存或用边缘函数）。

## 6. 云网络最佳实践
- **多 AZ 部署**：子网跨多个 AZ，避免单点故障。
- **公私子网分离**：Web 放公有，数据库/缓存放私有。
- **安全组最小权限**：仅开放必要端口，来源限定。
- **NACL 作为第二层防线**：子网级允许/拒绝。
- **VPC Endpoint**：S3/DynamoDB 私有访问，不经过公网，省钱更安全。
- **TGW 替代多对等连接**：多 VPC 组网集中管理。
- **流日志 (VPC Flow Logs)**：审计流量，排查连通性问题。
- **Direct Connect/ExpressRoute**：专线连接本地数据中心，稳定低延迟。
- **跨区域负载均衡**：全局流量管理，就近接入。

## 7. 常见网络问题排查
- 安全组未放行端口（最常见）。
- 路由表缺少 IGW/NAT 路由。
- NACL 双向规则缺失（无状态，入站和出站都要放行）。
- MTU 问题（VPN/专线封装导致分片）。
- DNS 解析失败（VPC DNS vs 公共 DNS）。
- 负载均衡健康检查失败（后端未监听或防火墙拦截）。

## 8. 学习资源
- AWS Networking & Content Delivery Best Practices：aws.amazon.com
- Microsoft Learn：Compare AWS and Azure networking options
- Google Cloud：Cloud Armor + LB + CDN 架构
- AWS 白皮书：Building a Scalable and Secure Multi-VPC Network Infrastructure
- Wasil Zafar：Cloud Networking & CDN Guide 2026
