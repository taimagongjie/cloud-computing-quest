# Docker 容器技术（2026，ELI5）

## 1. 什么是 Docker
**ELI5**：把应用和所有依赖（库、配置、运行时）打包成一个"集装箱"（镜像），无论在哪台电脑上都能原样运行。就像把整个厨房连同厨师一起打包，到哪都能做出同样的菜。

## 2. 核心概念
- **镜像 (Image)**：只读模板，包含应用 + 依赖 + 配置。
- **容器 (Container)**：镜像的运行实例，可写层 + 进程。
- **Dockerfile**：构建镜像的脚本。
- **Registry**：镜像仓库（Docker Hub、ECR、ACR、GCR）。
- **Volume**：数据持久化挂载。
- **Network**：容器网络模式（bridge/host/overlay/none）。

## 3. Dockerfile 最佳实践
- **多阶段构建 (Multi-stage Build)**：构建阶段装工具，最终阶段只复制产物，减少镜像体积与攻击面。
- **基础镜像**：使用官方最小镜像（alpine、distroless、scratch）。
- **层缓存**：把不常变的指令（COPY package.json）放在前面，利用缓存加速构建。
- **.dockerignore**：排除 node_modules、.git 等无用文件。
- **非 root 用户**：USER 指令指定非 root 运行。
- **COPY vs ADD**：优先 COPY（ADD 有自动解压等副作用）。
- **ENTRYPOINT + CMD**：ENTRYPOINT 定可执行文件，CMD 提供默认参数。
- **HEALTHCHECK**：定义容器健康检查。

## 4. 多阶段构建示例
```dockerfile
# 阶段 1：构建
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# 阶段 2：运行
FROM node:20-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost:3000/health || exit 1
CMD ["node", "dist/main.js"]
```

## 5. 容器安全最佳实践
- **非 root 运行**：USER 指令。
- **只读根文件系统**：`readOnlyRootFilesystem: true`。
- **Drop Capabilities**：移除所有 Linux Capability，仅保留必要。
- **禁止特权模式**：`privileged: false`。
- **镜像扫描**：Trivy、Snyk、Grype。
- **签名验证**：Cosign、Notary。
- **Secrets 管理**：不写入镜像，用 Vault/AWS Secrets Manager/挂载 Secret。
- **网络隔离**：容器间用自定义网络，不使用 host 网络。
- **资源限制**：`--memory`、`--cpus` 防止资源耗尽。

## 6. Docker Compose（本地开发）
- 多容器编排（应用 + 数据库 + 缓存）。
- `docker-compose.yml` 声明服务、网络、卷。
- `docker compose up -d` 一键启动。

## 7. Docker vs Kubernetes
| 维度 | Docker | Kubernetes |
|---|---|---|
| 粒度 | 单容器/单机 | 集群/多机 |
| 编排 | Compose（有限） | 全功能编排 |
| 扩容 | 手动 | 自动 (HPA) |
| 自愈 | 无 | 自动重启/替换 |
| 网络 | 单机桥接 | 跨节点 Overlay |
| 适用 | 开发/单机/简单 | 生产/大规模/高可用 |

## 8. 容器网络模式
- **bridge**：默认，单机容器互通。
- **host**：容器共享主机网络（性能好，隔离差）。
- **overlay**：多主机容器互通（Docker Swarm/K8s）。
- **none**：无网络（完全隔离）。

## 9. 数据持久化
- **Volume**：Docker 管理，推荐。
- **Bind Mount**：挂载主机目录。
- **tmpfs**：内存挂载，临时数据。

## 10. 监控与日志
- **日志**：`docker logs`、日志驱动（json-file/syslog/journald）。
- **监控**：cAdvisor、Prometheus、Grafana。
- **资源使用**：`docker stats`。

## 11. 常见错误
- 镜像过大（未用多阶段构建、未 .dockerignore）。
- 以 root 运行容器。
- 在镜像中硬编码密码。
- 不设资源限制（内存/CPU 耗尽）。
- 不做健康检查（容器死掉不知道）。
- 不做镜像扫描（带漏洞上线）。

## 12. 学习资源
- Docker 官方文档：https://docs.docker.com/
- Docker Best Practices 2026：Jishu Labs、CloudCops、ThinkSys
- Multi-Stage Docker Build Security：safeguard.sh
- Docker Hub：https://hub.docker.com/
- Play with Docker：https://labs.play-with-docker.com/
