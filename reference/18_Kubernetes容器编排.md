# Kubernetes 容器编排（2026，ELI5）

## 1. 什么是 Kubernetes (K8s)
**ELI5**：想象你有很多包裹（容器），Kubernetes 是自动分拣中心：自动把包裹分到货车、补货、故障转移、扩容缩容。
- 容器 (Docker)：把应用打包成镜像。
- 编排 (K8s)：管理大量容器的集群。

## 2. 核心对象
- **Pod**：最小运行单元（一个或多个容器）。
- **Deployment**：声明期望副本数，自动滚动更新。
- **Service**：稳定网络入口，负载均衡。
- **Ingress**：HTTP(S) 路由。
- **ConfigMap / Secret**：配置与密钥。
- **Namespace**：逻辑隔离。
- **Node**：运行 Pod 的机器。
- **Cluster**：控制平面 + 工作节点。

## 3. 部署模型
- **自建**：kubeadm。
- **托管**：AWS EKS、Azure AKS、GCP GKE。
- **Serverless K8s**：AWS Fargate、GKE Autopilot。

## 4. 最佳实践 (2026)
- 声明式配置 (YAML) + GitOps (ArgoCD/Flux)。
- 健康检查：liveness/readiness probes。
- 资源限制：requests/limits。
- 不可变基础设施。
- 镜像扫描 + 签名。
- RBAC 最小权限。
- 网络策略 (NetworkPolicy)。
- 可观测性：Prometheus/Grafana/OpenTelemetry。
- FinOps：Kubecost 成本管理。

## 5. 趋势 (2026)
- GitOps 成熟。
- 服务网格 (Istio/Cilium)。
- 平台工程 (Platform Engineering)。
- AI 治理 + GPU 工作负载。
- Gateway API。
- 零信任网络。

## 6. 学习资源
- Kubernetes 官方文档：https://kubernetes.io/
- CNCF Top 28 Kubernetes resources for 2026
- Kubernetes: Up and Running (Burns et al.)
- Killercoda / Play with Kubernetes
- AWS EKS Workshop：https://www.eksworkshop.com/
