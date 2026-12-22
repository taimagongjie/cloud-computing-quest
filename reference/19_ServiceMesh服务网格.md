# Service Mesh 服务网格（2026，ELI5）

## 1. 什么是 Service Mesh
**ELI5**：微服务之间的"外交部"。每个服务旁边安排一个"翻译官"（代理/代理），所有服务间通信都经过翻译官，统一处理安全、观测、流量控制，服务本身只管业务逻辑。

## 2. 核心功能
- **mTLS**：服务间加密通信，零信任。
- **流量管理**：金丝雀发布、蓝绿部署、熔断、重试、超时。
- **可观测性**：指标、日志、分布式追踪。
- **策略控制**：访问控制、限速、熔断器。

## 3. 主流方案 (2026)
| 方案 | 特点 | 适合 |
|---|---|---|
| **Istio** | 功能最全，社区最大，sidecar/ambient | 复杂企业级环境 |
| **Linkerd** | 轻量，易用，性能好，Rust 代理 | 中小团队，性能敏感 |
| **Cilium (ztunnel)** | eBPF，无 sidecar，与网络插件集成 | 云原生网络深度集成 |
| **Consul Connect** | 跨平台，多云/混合云 | 非 Kubernetes 环境 |
| **Kuma** | 多云/多集群，易配置 | 混合云 |

## 4. Istio Ambient Mesh (2026)
- Sidecar-less，基于 ztunnel 节点代理 + Waypoint 代理。
- 降低资源开销，简化部署。
- mTLS 与策略能力保留。

## 5. 与 Service Mesh 相关的安全
- 零信任网络：服务间 mTLS 强制。
- OPA (Open Policy Agent)：策略即代码。
- 密钥注入：K8s Secret / Vault。
- 可观测性：分布式追踪（Jaeger/Tempo）。

## 6. 决策建议
- 需要全功能、生态丰富 → Istio
- 追求轻量、易用、低延迟 → Linkerd
- 已用 Cilium 作为 CNI → Cilium ztunnel
- 混合云/非 K8s → Consul Connect

## 7. 学习资源
- Istio 官方文档：https://istio.io/
- Linkerd 官方文档：https://linkerd.io/
- Cilium 文档：https://cilium.io/
- 书籍：*Service Mesh Patterns*
- 博客：ajayk.sh、revisit.tech、appscalelab.com
