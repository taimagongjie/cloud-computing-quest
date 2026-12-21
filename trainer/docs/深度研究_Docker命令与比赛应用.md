# Docker 必修线 · 深度研究与命令体系

研究日期：2026-12-21  
依据：Docker 官方文档、WorldSkills 云计算技术描述、用户确认的主办方要求、当前 `AWS_GAMEDAY_US_EAST_1` 本地环境。

---

## 一、定位：Docker 为什么是必修

1. **用户已确认主办方明确要求学习 Docker 和 Docker 命令**，因此从“扩展学习”提升为必修主线。
2. 本届样题本身没有直接写出 Docker 考核项，公开的 WorldSkills 云计算技术描述也以公有云服务为主；但多个世赛技术描述明确列出容器与编排相关能力（EC2／ECS／EKS、自动化与集成）。
3. Docker 在本赛场的实际作用有三个：
   - **本地复刻载体**：把 Linux、Server、MySQL、Nginx、NFS 变成可重复启动的隔离环境。
   - **运维基本功**：镜像、容器、网络、卷、日志、健康检查、资源限制、排障命令与云上运维高度同构。
   - **通向 AWS 容器服务**：掌握 Docker 后，ECS／EKS 的任务定义、镜像仓库、扩缩容概念更容易理解。

结论：**Docker 不是替代 AWS 主线，而是把 AWS 主线练得更稳，并覆盖主办方要求的命令能力。**

---

## 二、命令体系：按“对象”记，不要按字母背

Docker 命令只有六类对象。记住对象，命令自然归位。

| 对象 | 常用命令 | 用途 |
|---|---|---|
| 镜像 Image | `pull` `images` `tag` `inspect` `history` `build` `commit` `save` `load` `rmi` | 打包、分发、版本管理 |
| 容器 Container | `run` `ps` `exec` `logs` `stop` `start` `restart` `rm` `cp` `top` `stats` `inspect` `pause` `unpause` | 运行与排障 |
| 网络 Network | `network create/ls/inspect/connect/disconnect/rm` | 互通、隔离、DNS |
| 数据卷 Volume | `volume create/ls/inspect/rm`、`-v` 挂载 | 持久化、共享 |
| 编排 Compose | `compose up/down/ps/logs/scale/exec` | 多服务一键管理 |
| 系统 System | `system df/prune/info`、`docker version`、`docker events` | 资源与清理 |

### 记忆口诀

> **镜像管“包”，容器管“跑”，网络管“通”，卷管“存”，Compose 管“多”，system 管“盘”。**

---

## 三、必须掌握的 12 组高频命令

### 1. 看全局

```bash
docker version          # 客户端/服务端版本
docker info             # 引擎、存储驱动、容器数
docker system df        # 镜像/容器/卷/构建缓存占用
docker ps -a            # 所有容器（含已退出）
docker images           # 本地镜像
```

### 2. 拉取与标记

```bash
docker pull nginx:alpine
docker tag nginx:alpine myrepo/nginx:v1
docker image inspect nginx:alpine
docker history nginx:alpine
```

### 3. 运行容器（比赛最常考）

```bash
docker run -d --name web -p 127.0.0.1:8080:80 nginx:alpine
docker run --rm alpine:3.21 echo hello          # 一次性
docker run -it alpine:3.21 sh                   # 交互
docker run -e KEY=VALUE --restart unless-stopped app:1.0
docker run --memory 128m --cpus 0.5 app:1.0     # 资源限制
```

关键参数含义：

- `-d` 后台；`-it` 交互；`--rm` 退出即删除
- `-p 宿主机:容器` 端口映射；只写 `-p 80` 是随机宿主机端口
- `--name` 名字；`-e` 环境变量；`--restart` 重启策略
- `--memory`、`--cpus` 资源限制；`--network` 指定网络

### 4. 进入容器与执行命令

```bash
docker exec -it web sh
docker exec web sh -c "echo ok > /tmp/proof"
docker exec -u root web whoami
```

注意：`docker exec` 的命令必须是可执行文件；管道、重定向要交给 `sh -c`。

### 5. 日志与排障

```bash
docker logs web
docker logs --tail 50 -f web
docker logs --since 10m --timestamps web
docker inspect -f '{{.State.Status}}' web
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' web
docker top web
docker stats --no-stream web
docker diff web
```

排障顺序口诀：**先 `ps` 看状态 → `logs` 看报错 → `inspect` 看配置 → `exec` 进容器验证。**

### 6. 生命周期

```bash
docker stop web      # 优雅停止（SIGTERM，超时后 SIGKILL）
docker start web
docker restart web
docker pause web && docker unpause web
docker rm web        # 只能删已停止容器
docker rm -f web     # 强制删除运行中容器
```

### 7. 文件进出

```bash
docker cp web:/etc/nginx/nginx.conf ./nginx.conf
docker cp ./nginx.conf web:/etc/nginx/nginx.conf
```

### 8. 数据卷与绑定挂载

```bash
docker volume create data
docker run -d -v data:/var/lib/mysql mysql:8.0
docker run -d -v /host/path:/container/path alpine:3.21 sleep 600
docker volume inspect data
```

区别：**命名卷由 Docker 管理、跨容器共享；绑定挂载直接映射宿主机目录。**

### 9. 网络与 DNS

```bash
docker network create app-net
docker run -d --name api --network app-net myapi:1.0
docker run -d --name db  --network app-net mysql:8.0
docker exec api ping db        # 自定义网络可用容器名解析
docker network inspect app-net
```

关键知识点：**默认 bridge 网络没有容器名 DNS，只有自定义网络才有。** 这是比赛和面试的高频陷阱。

### 10. 构建镜像

```bash
docker build -t app:1.0 .
docker build -t app:1.0 -f Dockerfile.prod .
docker build --target builder -t app:build .
docker build --no-cache -t app:1.0 .
```

Dockerfile 指令速记：

| 指令 | 作用 | 易错点 |
|---|---|---|
| `FROM` | 基础镜像／新阶段 | 多阶段用 `AS 名字` |
| `WORKDIR` | 工作目录 | 不存在会自动创建 |
| `COPY` | 复制构建上下文文件 | 优先于 `ADD` |
| `RUN` | 构建时执行，结果进镜像 | 与 `CMD` 混淆 |
| `ENV` | 环境变量 | 构建与运行都有效 |
| `EXPOSE` | 声明端口 | **不会真的发布端口** |
| `CMD` | 默认启动命令 | 可被 `docker run` 覆盖 |
| `ENTRYPOINT` | 固定入口 | 与 `CMD` 组合使用 |
| `USER` | 运行用户 | 生产不要用 root |
| `HEALTHCHECK` | 健康检查 | 需配合 `--health-*` |
| `VOLUME` | 声明卷 | 运行时仍需挂载 |

核心区别：**`RUN` 是构建时执行一次，`CMD` 是每次启动执行。**

### 11. 多阶段构建

```dockerfile
FROM golang:1.26 AS builder
WORKDIR /src
COPY . .
RUN go build -o /bin/app .

FROM alpine:3.21
COPY --from=builder /bin/app /app
CMD ["/app"]
```

价值：最终镜像只保留产物，不带编译工具，体积更小、攻击面更小。本地 `dl-multi:1.0` 实验验证了构建阶段文件不会泄漏到最终镜像。

### 12. Compose

```bash
docker compose -p proj up -d
docker compose -p proj ps
docker compose -p proj logs -f web
docker compose -p proj up -d --scale web=3
docker compose -p proj down --volumes
```

Compose 的价值：**把“启动一堆容器”变成一条命令，且配置可版本化。** 本赛场的 RDS／ALB／EFS／Adminer 就是这样管理的。

---

## 四、清理与安全：比赛最容易翻车的地方

```bash
docker system df                 # 先看占用
docker rm $(docker ps -aq)       # 删已停止容器（慎用）
docker image rm <镜像>           # 删指定镜像
docker volume rm <卷>            # 删指定卷
docker system prune              # 清理未使用对象（不删卷）
docker system prune -a --volumes # 清理全部未使用对象（**会删卷，慎用**）
```

**比赛纪律：**

- 先 `docker system df` 看清楚，再决定删什么。
- 优先**按名字删除指定对象**，不要习惯性全局 prune。
- 删除数据卷前确认是否需要保留数据。
- 本地实训要求：**只删 `dl-` 前缀对象**，禁止全局清理。

---

## 五、Docker 与比赛的直接关联

| 比赛能力 | 对应 Docker 能力 | 本地验证点 |
|---|---|---|
| Server 二进制部署 | `build` / `run` / `exec` / `cp` | `dl-app`、`dl-multi` 构建 |
| 服务开机自启 | `--restart unless-stopped` | `dl-restart` |
| ELB 健康检查 | `--health-cmd` + `inspect .State.Health` | `dl-health` |
| 跨可用区网络 | 自定义 network、容器名 DNS | `dl-net` |
| EFS 共享日志 | 命名卷／NFS 挂载 | `dl-vol`、`dl-bind` 与赛场 NFS |
| 压测与扩缩 | `compose --scale`、`stats` | `dl` 项目扩容到 3 |
| 故障排除 | `logs` / `inspect` / `top` / `diff` | 判分项覆盖 |
| 成本与资源 | `--memory` / `--cpus` / `system df` | `dl-limit` |

**关键认识：** 比赛里的 ALB 健康检查、ASG 扩缩、EFS 共享，在 Docker 里都有对应练习。练熟 Docker，等于把 AWS 概念提前跑了一遍。

---

## 六、Docker 与 AWS 容器服务的衔接

| Docker 概念 | AWS 对应 | 说明 |
|---|---|---|
| 镜像 | Amazon ECR | 镜像仓库 |
| 容器 | ECS Task / EKS Pod | 运行单元 |
| Compose 服务 | ECS Service / K8s Deployment | 多副本服务 |
| `--health-cmd` | ALB Target Health | 健康检查 |
| `--restart` | ECS 任务重启策略 | 自愈 |
| `--scale` | Auto Scaling | 横向扩容 |
| 端口映射 | ALB Target Group | 流量入口 |

**延伸方向（了解即可，非本届主线）：** ECR 推送镜像 → ECS 任务定义 → 服务挂 ALB → 自动扩缩。

---

## 七、25 项实训与判分方式

本地已提供 25 项真实 Docker 实操，每项 4 分，共 100 分，页面入口：赛场首页 → **Docker 必修实训**。

判分方式为**状态判分**，不是命令文本匹配：

| 类别 | 判分依据 |
|---|---|
| 镜像 | `docker image inspect` 是否存在 |
| 容器 | 是否运行、端口映射、环境变量、重启策略、资源限制 |
| 存储 | 卷是否存在、挂载类型与目标路径 |
| 网络 | 网络是否存在、容器名解析是否成功、跨容器 HTTP 是否通 |
| 健康 | `.State.Health.Status` 是否 healthy |
| 构建 | 镜像是否生成、`.dockerignore` 是否生效、多阶段是否泄漏 |
| 存证 | 证据文件内容是否与真实状态一致 |
| 清理 | 指定容器是否已删除 |

实验对象统一使用 `dl-` 前缀，重置只清理这些对象。

---

## 八、一天内的 Docker 学习顺序

| 阶段 | 内容 | 目标 |
|---|---|---|
| 1 | 镜像与容器生命周期 | 能跑、能停、能删、能看状态 |
| 2 | 端口、环境变量、重启策略、资源限制 | 能按要求启动服务 |
| 3 | 日志、exec、inspect、排障顺序 | 能定位问题 |
| 4 | 卷与绑定挂载 | 数据能持久化 |
| 5 | 网络与 DNS | 能让服务互相访问 |
| 6 | Dockerfile 与多阶段构建 | 能自己打镜像 |
| 7 | Compose 与扩容 | 能管理多服务 |
| 8 | 清理与安全 | 不误删、不留垃圾 |

**每学一段，立刻在 Docker 必修实训里做对应任务判分。** 全部通过后再回到 AWS 赛场练压测和故障。

---

## 九、常见错误与纠正

| 错误 | 现象 | 纠正 |
|---|---|---|
| 以为 `EXPOSE` 会发布端口 | 外部访问不了 | 用 `-p` 映射 |
| 默认 bridge 用容器名访问 | 解析失败 | 建自定义网络 |
| `docker rm` 删运行中容器 | 报错 | 先 `stop` 或用 `-f` |
| 全局 `prune -a --volumes` | 数据丢失 | 只删指定对象 |
| 把 `RUN` 当启动命令 | 镜像不按预期运行 | 启动用 `CMD`／`ENTRYPOINT` |
| `exec` 里直接写管道 | 命令不执行 | 用 `sh -c "..."` |
| 忘记 `.dockerignore` | 镜像变大、泄漏密钥 | 构建前写好忽略规则 |
| 容器内改文件以为持久 | 删容器后丢失 | 用卷或绑定挂载 |

---

## 十、官方参考

1. docker run 参数与网络：https://docs.docker.com/engine/reference/commandline/container_run/
2. docker exec：https://docs.docker.com/reference/cli/docker/container/exec/
3. docker logs：https://docs.docker.com/reference/cli/docker/container/logs/
4. docker inspect：https://docs.docker.com/reference/cli/docker/inspect
5. Dockerfile 指令：https://docs.docker.com/engine/reference/builder/
6. 多阶段构建：https://docs.docker.com/build/building/multi-stage/
7. 健康检查：https://docs.docker.com/engine/reference/run/
8. Dockerfile 最佳实践：https://docs.docker.com/develop/develop-images/instructions/
9. WorldSkills 云计算技术描述（澳大利亚，含 ECS／EKS 等容器服务）：https://www.worldskills.org.au/skill/cloud-computing/

---

## 最终结论

Docker 已是必修线，但**优先级仍然服务于 AWS 主线**：先能用 Docker 把服务跑起来、排障、扩缩，再回到 GameDay 赛场练双 AZ、ALB、ASG、RDS、EFS 和故障注入。两者叠加，才是主办方要求的完整能力。
