# 本地赛项环境包

这里放的是**真实可跑**的环境，不是模拟。每个包都对应赛项里的一个模块。

---

## 已完成并实测通过

### `01-k8s/` Kubernetes 全栈（对应「容器云」模块）

**实测状态：3 节点集群 Ready，判分 100/100。**

| 内容 | 说明 |
|---|---|
| 集群 | kind v0.31.0 + `kindest/node:v1.30.0`，1 控制面 + 2 工作节点 |
| 应用 | app-v1（2 副本）+ app-v2（1 副本），页面由 ConfigMap 注入 |
| 服务发现 | Service `app`，selector `app=demo`，实测分流 13:7 |
| 入口 | Ingress 指向 Service（需 ingress-nginx 才可外部访问） |
| 弹性 | HPA min2/max5/CPU50%，**实测已采集到真实指标** |
| 存储 | PVC 1Gi，`WaitForFirstConsumer` 下由 Pod 触发绑定 |
| 配置 | Secret 存数据库口令，不写进 Deployment |
| 策略 | NetworkPolicy（⚠ kind 默认 CNI 不强制） |

**命令**

```powershell
# 起集群（kind 在 D:\tools\k8s\kind-v0.31.0.exe）
kind create cluster --config D:\tools\k8s\kind-wsc.yaml --wait 180s

# 部署赛项应用
kubectl apply -f labs\01-k8s\wsc-app.yaml

# 自动判分（100 分制）
pwsh -File labs\01-k8s\grade.ps1

# 拆掉重来（破坏性练习用）
kind delete cluster --name wsc
```

**这个包里踩到的坑（重要，别再踩）**

1. **做不了 `kind load docker-image`**：Docker 29 的 containerd image store 与 kind 的 `ctr import --all-platforms` 不兼容，稳定报 `content digest ... not found`。kind 0.23 和 0.31 都一样。
   → 解法：**让节点自己拉**。给节点配国内镜像站，见下一条。

2. **节点里继承了宿主代理 → 拉镜像必失败**。报错长这样：
   ```
   proxyconnect tcp: dial tcp 127.0.0.1:7897: connect: connection refused
   ```
   原因是 Docker Desktop 把宿主代理以 `HTTP_PROXY=127.0.0.1:7897` 注入容器，而容器里的 127.0.0.1 是容器自己。
   → 解法（已在本机验证）：
   ```powershell
   $drop = 'mkdir -p /etc/systemd/system/containerd.service.d && printf ''[Service]\nEnvironment="HTTP_PROXY="\nEnvironment="HTTPS_PROXY="\nEnvironment="http_proxy="\nEnvironment="https_proxy="\nEnvironment="NO_PROXY=*"\n'' > /etc/systemd/system/containerd.service.d/proxy.conf && systemctl daemon-reload && systemctl restart containerd'
   foreach ($n in @("wsc-control-plane","wsc-worker","wsc-worker2")) { docker exec $n sh -c $drop }
   ```

3. **新版 kind 的默认节点镜像需要 cgroup v2**，在 Docker Desktop 的 WSL2 后端会报 `required cgroups disabled`。
   → 解法：在 kind 配置里给每个节点锁 `image: kindest/node:v1.30.0`。

4. **metrics-server 必须加 `--kubelet-insecure-tls`**（kind 的 kubelet 用自签证书），否则 `kubectl top` 和 HPA 永远是 `<unknown>`。本目录的 `metrics-server.yaml` 已带上，且镜像走阿里云 `google_containers` 镜像站。

5. **`kubectl port-forward svc/xxx` 只连一个 Pod**，看不出负载均衡。验证分流要在集群内用 `wget` 循环（判分脚本第 10 项就是这么做的）。

6. **NetworkPolicy 在 kind 上是空转的**：kindnetd 不实现 NetworkPolicy，对象能建、策略不生效。要验证真实拦截得换 Calico/Cilium。

---

## 待建（按建议顺序）

| 包 | 对应赛项 | 磁盘 | 关键点 |
|---|---|---|---|
| `02-ai/` ollama + Gradio 智能体 | 智能云 30 分 | ~6 GB | 本地小模型 + Web 界面，纯本地可跑 |
| `03-openstack/` 单节点 OpenStack | 私有云 40 分 | 40 GB（VM） | 必须真虚拟机，WSL 里装必挂 |
| `04-ceph/` Ceph 对接 Glance/Nova/Cinder | 私有云任务 2 | 合并进 03 | 有 Ceph 才算把私有云那 20 分练到 |
| `05-linux/` CentOS 六步建站 | 模块 B | 已在 `云计算比赛\比赛机` | 你现有的 VMware 比赛机就是最真实的 |
| `06-istio/` 灰度发布 | 容器云任务 2 | ~1 GB | 接在 01 上继续，VirtualService 改权重 |
| `07-ingress/` ingress-nginx | 容器云 | ~1 GB | 装上后 Ingress 才能真正对外 |

---

## 磁盘预算（D 盘 174 GB 可用）

```
01-k8s        约 8 GB（已占）
02-ai         约 6 GB
03+04-openstack/ceph  约 40 GB
06+07-istio/ingress   约 2 GB
05-linux      已在现有比赛机里
-----------------------------
合计          约 56 GB
```

Windows Server 虚拟机（60 GB）单独放，用的时候再建、用完删快照。

---

## 一句话原则

**开源能装的，装真的；专有装不了的，才用仿真。** 这个目录只管"能装真的"那部分；AWS/华为云/阿里云的控制台在 `../index.html` 里做同构仿真。
