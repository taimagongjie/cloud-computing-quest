# 知识公社 (knowledge-commons) — 云计算与 Linux 知识整合报告

**来源仓库**：https://github.com/TaiMaBenJi/knowledge-commons  
**协议**：MIT（完全开源、完全离线）  
**整合日期**：2026-11-02  
**涵盖范围**：仓库中全部云计算(81个文件) + Linux(10个文件)相关内容

---

## 一、仓库总览

知识公社 (Knowledge Commons) 是一个**完全离线、六端（Web/Android/iOS/Windows/macOS/Linux）的开源学习平台**，核心理念是把分散的公开学习资源收集、分类、编成「从零到精通」路线，装进同一个 App/网站里。

### 仓库目录结构（云计算/Linux 相关部分）

```
knowledge-commons/
├── learn/cloud/                    # 云计算学习门户（核心）
│   ├── index.html                  # 世赛备战中心（门户，4个问题：考什么/学什么/练什么/怎么拿分）
│   ├── books.html                  # 备赛书单（9本书，ISBN逐本核对）
│   ├── certs.html                  # 认证地图（11项云与运维认证）
│   ├── start.html                  # 首赛倒计时·30天作战板
│   ├── sprint.html                 # 30天夺金冲刺手册
│   ├── week1.html                  # 七天开蒙卡
│   ├── 4weeks.html                 # 零基础4周冲刺计划
│   ├── lab.html                    # 实战训练场（L1-L4四关）
│   ├── net.html                    # 全网云计算学习资源整合
│   └── contest/                    # 全赛模拟中心
│       ├── index.html              # 模拟中心门户（5条赛道、15套全真卷）
│       ├── sim.html                # 全真模拟执行器（计时/逐项评分/断点续做/成绩单）
│       ├── data/                   # 各省份/赛道真题数据（guangdong, guizhou, hebei, nation, brics, korea2025, wsc2026等）
│       └── env/                    # 真机环境搭建
│           ├── README.md           # 三条环境路线（纯云/双机VM/一键脚本）
│           ├── k8s-cluster.sh      # K8s集群一键部署脚本
│           └── openstack-train-allinone.sh  # OpenStack双机部署脚本
├── docs/cloudlab/                  # 云计算世赛实战训练包
│   ├── README.md                   # 总说明书（三环境方案、四关地图、故障注入）
│   ├── tasks/
│   │   ├── L1-Linux.md             # L1 Linux基础任务书（16个评分点，满分100）
│   │   ├── L2-网络服务.md          # L2 网络服务任务书（DNS/HTTPS/负载均衡）
│   │   ├── L3-Docker.md            # L3 容器化任务书（Docker镜像/容器/卷/Compose/私有仓库）
│   │   └── L4-Kubernetes.md        # L4 Kubernetes任务书（集群/工作负载/暴露/存储/配置/弹性）
│   ├── grade/                      # 自动评分脚本（grade_l1~l4.sh，逐项PASS/FAIL）
│   └── fault/                      # 故障注入脚本（make_fault_l1.sh，注入6个真实故障）
├── docs/tutorial/                  # 20章保姆级教程
│   ├── 01-Linux零基础-保姆级.md   # 第1章 Linux零基础（2-4周，命令/文件/服务）
│   ├── 02-网络零基础-保姆级.md
│   ├── 03-服务器实战-保姆级.md
│   ├── 04-HTTPS与证书-保姆级.md
│   ├── 05-DNS实战-保姆级.md
│   ├── 06-负载均衡与高可用-保姆级.md
│   ├── 07-故障排查专题-保姆级.md
│   ├── 08-WindowsServer基础-保姆级.md
│   ├── 09-Shell脚本进阶-保姆级.md
│   ├── 10-Docker容器入门-保姆级.md
│   ├── 11-Kubernetes入门-保姆级.md
│   ├── 12-AWS云平台实践-保姆级.md
│   ├── 13-自动化运维-保姆级.md
│   ├── 14-监控与日志-保姆级.md
│   ├── 15-安全加固-保姆级.md
│   ├── 16-真题实战-保姆级.md
│   └── ...
├── docs/knowledge/                 # 12章知识地图
│   ├── 01-基础-Linux与操作系统.md # Linux基础（L0→L1，能力清单+对应真题）
│   ├── 05-公有云核心-AWS.md        # 公有云核心（L5，AWS为主战场，对照表迁移其他云）
│   ├── 02-网络零基础.md
│   ├── 03-服务器实战.md
│   ├── 04-虚拟化与容器.md
│   ├── 06-运维开发.md
│   ├── 07-自动化运维IaC.md
│   ├── 08-负载均衡与高可用.md
│   ├── 09-监控与日志.md
│   ├── 10-安全加固.md
│   ├── 11-真题题库.md
│   └── 12-装机从零到极致.md
├── aws-educate/                    # AWS Educate资源（目录、课程、学习路径）
├── study-data/c/                   # 资料中心数据块（cloud相关repo数据）
│   ├── repo_cloud_computing_main.e7b6f7.js
│   ├── repo_cloud_competition_repo_main.ecbf71.js
│   ├── repo_eks_training_main.01add9.js
│   ├── repo_eks_sidecarless_service_networking_main.734b43.js
│   ├── repo_eks_ai_threat_detection_and_response_main.d298dc.js
│   ├── repo_argocd_s3_helm_main.669bcd.js
│   ├── repo_aws_skills_main.a4ff8a.js
│   ├── repo_worldskills_cloud_2024_master.e290d8.js
│   └── repo_wsc2025_* (世赛真题数据)
├── docs/official/                  # 官方竞赛标准文档
│   ├── WSC2026-TD53-cloud-computing-en.pdf (世赛TD53英文原文)
│   ├── WSOS-2026-cloud-computing.txt (WSOS 2026云计算职业标准)
│   └── WSOS-2026-cloud-computing-zh.txt (中文全文)
├── multiskill/01-信息与通信技术/云计算/  # 世界技能大赛云计算赛项学习包
│   ├── 总纲课.mp4
│   ├── 模拟训练.html
│   └── lab2_nginx.sh, lab3_docker.sh
├── tools/                          # 构建与质检脚本
│   ├── verify_all.py               # 14项质量门禁
│   ├── add_study_docs.py           # 增量文档插入
│   ├── build_sim.js                # 模拟器构建
│   └── study_additions.json        # 增量内容清单
└── clients/linux/                  # Linux客户端工程
    ├── build.sh, launcher.c, blob.S, README.md
```

---

## 二、云计算知识体系整合

### 2.1 云计算世赛备战中心 (learn/cloud/index.html)

**定位**：零基础到赛场的一整条线。20章保姆级教程、12章知识地图、8篇精通体系、224篇真题库、官方标准中文版。

**四张地图**（直接点到内容）：
1. **首赛30天作战板** (start.html)：填比赛日期→每天「今天做什么」→装机→服务→私有云→容器云→全真模拟
2. **云计算全赛模拟中心** (contest/index.html)：15套全真卷+模拟执行器+真机考场三路线
3. **30天夺金冲刺手册** (sprint.html)：分值解剖+四周日历+每天三段制+必背模板Top20
4. **七天开蒙卡** (week1.html)：每天30-60分钟，零基础第一周

**赛项核心**：比的是「在时间压力下，按评分细则逐项精确交付企业级云环境」。典型赛程四天四模块：
- 基础设施与网络 → 平台服务与自动化 → 故障排查 → 综合迁移与优化

**WSOS 2026 官方评分权重**：
| 维度 | 权重 |
|------|------|
| 问题解决、创新与创造力 | 20% |
| 网络安全 | 20% |
| 可靠性、可扩展性与弹性 | 15% |
| 工作组织与管理 | 10% |
| 性能与优化 | 10% |
| 运营考虑因素 | 10% |
| 可持续性 | 10% |
| 沟通与人际交往 | 5% |

**排障约占赛场时间 3/4**（官方 TD53 明确：四天赛程中两天整日排障、两天仅下午排障）。

### 2.2 全赛模拟中心 (learn/cloud/contest/)

**五条赛道、15套全真卷**：

| 赛道 | 内容 | 时长 | 环境 |
|------|------|------|------|
| 省赛线 | 私有云50 + 容器云50；双机OpenStack+K8s | 240min | 双机环境 |
| 国赛线 | 私有云30 + 容器云30 + 公有云40 | 390min | 双机+云 |
| 世职赛线 | 私有云/容器云/公有云；团队2-4人 | 60+10min | 团队制 |
| 金砖线 | A私有云30% + B容器编排30% + C自动化运维40% | 240min | 双人赛 |
| 世赛线 | AWS平台，四天赛程，唯一实时出分心跳赛项 | 4×半天 | AWS |

**全真卷矩阵**（共15套）：
- 省赛：2024广东样题①、2024贵州样题①、2024河北样题①、2024广西样卷、2023-2024江西赛卷1、2023安徽任务书样题、2022广西赛卷、2022河南样卷、2025广东样题(四)
- 国赛：国赛全真卷、2023赛卷1原文
- 世职赛：团队争夺赛+10分钟展演
- 金砖：A30%+B30%+C40%（自动化之王）
- 韩国全国技能大赛2025：真题原文全真卷（世赛同源，AWS全家桶）
- WSC2026上海世赛：四日全真模考（按TD53结构原创命题）

**模拟执行器 (sim.html)**：模块计时×1-×10变速、逐项评分清单、断点续做、交卷成绩单、打印卷面。

**真机环境三路线**：
- 路线A：纯云（AWS免费额度/华为云/阿里云学生免费）
- 路线B：双机虚拟机（controller+compute，CentOS 7.9/openEuler 22.03）
- 路线C：一键脚本（k8s-cluster.sh / openstack-train-allinone.sh）

### 2.3 云计算备赛书单 (learn/cloud/books.html)

**9本书按「入门/实操/冲刺/理论」四类**：

| 赛项 | 必买（主力） | 加一本（加分） |
|------|-------------|---------------|
| 华为ICT大赛 | 《华为ICT大赛实践赛云赛道真题解析》 | 《云计算导论（微课版）》 |
| 世界技能大赛 | 《云计算实战》（AWS体系） | 《OpenStack云计算平台实践（微课版）》 |
| 职业院校技能大赛 | 《OpenStack云计算平台实践（微课版）》 | 《云计算网络技术教程（项目式微课版）》 |
| 阿里云方向 | 《公有云服务架构与运维（基于阿里云）（微课版）》 | 《云计算导论（微课版）》 |
| 理论视野 | 《云计算（第4版）》 | 《云计算：概念、技术、安全与架构（原书第2版）》 |

**配套免费官方文档**：OpenStack官方安装指南中文版、openEuler文档、Kubernetes中文文档、华为云/阿里云开发者中心、AWS免费套餐与中文文档、VMware免费版。

### 2.4 云计算认证地图 (learn/cloud/certs.html)

**11项主流云与运维认证**：

| # | 认证 | 方向 | 入门级 | 进阶级 | 适合人群 |
|---|------|------|--------|--------|----------|
| 1 | AWS认证 | 公有云 | Cloud Practitioner | Associate三大金刚→Professional→Specialty | 外企/出海、世赛AWS赛项 |
| 2 | 阿里云云计算工程师 | 公有云 | ACA助理工程师 | ACP专业工程师 | 阿里云生态、国赛阿里云方向 |
| 3 | 华为云云计算工程师 | 公有云 | HCIA-Cloud | HCIP-Cloud/HCIE-Cloud | 华为ICT大赛、ICT生态岗 |
| 4 | 红帽认证(RHCE/RHCA) | Linux/运维 | RHCSA | RHCE/RHCA | 传统运维、转Linux岗 |
| 5 | 微软Azure认证 | 公有云 | AZ-900 | AZ-104/AZ-305 | 外企、转云运维 |
| 6 | 工信部云计算工程师 | 国家级 | 中级/初级工 | 高级工 | 国内求职加分 |
| 7 | Google Cloud(GCP)认证 | 公有云 | Digital Leader/ACE | Professional Cloud Architect | 出海岗、外企 |
| 8 | 腾讯云云计算工程师 | 公有云 | TCA | TCE | 腾讯生态、小程序/音视频后端 |
| 9 | 阿里云云安全工程师 | 安全 | — | ACE/ACP安全方向 | 安全岗、等保合规 |
| 10 | Oracle认证(OCI) | 公有云/数据库 | OCI Cloud Associate | Cloud Infrastructure/DBA | 外企、传统DBA转云 |
| 11 | K8s云原生认证(CNCF) | 容器云 | CKAD(开发) | CKA(管理员，最硬) | 云原生岗、赛项容器云模块 |

**核心原则**：先实训、再考证，别本末倒置。证书是门槛不是天花板。

---

## 三、Linux 知识体系整合

### 3.1 Linux 与操作系统基础 (docs/knowledge/01-基础-Linux与操作系统.md)

**定位**：L0→L1，所有人的必经之路。**所有"云"最终都落在 Linux 上。**

**能力清单**：
- 脱离图形界面生存：只用命令行完成全部日常操作
- 熟练操作文件、权限、用户/组、进程、服务、网络、包管理
- 写得出能用的 Bash 脚本（变量、条件、循环、函数、管道、文本三剑客）
- 理解 systemd、日志系统、定时任务、性能与存储的基本概念
- 能在无人指导的情况下从裸机装起一台可用的服务器

**知识地图**：

| 模块 | 核心命令/概念 |
|------|--------------|
| 命令行基础 | `ls cd cp mv rm mkdir find locate stat file ln`、`cat less head tail grep sed awk cut sort uniq wc diff patch`、`tar gzip xz zip unzip`、`chmod chown chgrp umask`、`useradd usermod userdel`、`ps top htop kill pkill`、`ip ss ping curl wget ssh scp rsync nc tcpdump dig`、`lsblk fdisk parted mkfs mount umount /etc/fstab df du`、`apt/dpkg dnf/rpm apk` |
| 系统与服务 | systemd (`systemctl`, `journalctl`, 写unit文件)、日志(rsyslog/journald/logrotate)、计划任务(cron/systemd timers/at)、启动流程(BIOS→GRUB→systemd→target)、Shell脚本 |
| 存储与文件系统 | ext4/xfs/btrfs、LVM(PV/VG/LV)、RAID、挂载与fstab、配额quota、ACL、NFS/SMB |
| 源码与编译 | `gcc/make/cmake`、`./configure && make && make install`、`LD_LIBRARY_PATH`、`ldd`、`strace` |
| 性能与排障 | `vmstat iostat sar free top iotop`、`strace ltrace`、`ss -tlnp`、`tcpdump`、`mtr`、`nslookup` |

**检验标准**：
1. 40分钟内：新建用户+SSH密钥登录+sudo权限+目录ACL+quota全部配好并验证
2. 默写：systemd service文件结构、fstab 6个字段含义、`ss -tlnp`输出各列含义
3. 10分钟内：用分层法定位"网络不通"的具体层（链路/IP/端口/DNS/防火墙）
4. SSH证书认证(CA签发的user cert)能配置成功并解释原理

### 3.2 Linux 零基础保姆级教程 (docs/tutorial/01-Linux零基础-保姆级.md)

**预计学习时间**：2-4周（每天2小时）

**学Linux三件事**：命令、文件、服务。

**准备一台Linux机器（三种方案）**：
- 方案A（推荐）：Windows电脑装虚拟机（VMware Workstation Player/VirtualBox + Ubuntu 22.04 LTS）
- 方案B：云主机
- 方案C：WSL

**核心内容**：
- 1.1 什么是Linux、为什么服务器都用它（免费、稳定、省资源、安全、命令行强大）
- 1.2 准备一台Linux机器（VMware安装、Ubuntu镜像下载、虚拟机创建、Easy Install）
- 1.3 命令行生存（文件操作、文本处理、管道重定向）
- 1.4 用户与权限（useradd/passwd/chmod/chown/sudo）
- 1.5 软件安装（apt/dnf）
- 1.6 服务与日志（systemctl/journalctl）
- 1.7 网络基础（ip/ssh/curl）
- 1.8 Shell脚本入门

### 3.3 Shell 脚本进阶 (docs/tutorial/09-Shell脚本进阶-保姆级.md)

**世界赛Module A有"备份脚本"评分点**——脚本必须真的能跑、结果可验证。

---

## 四、云计算实训与环境搭建

### 4.1 云计算世赛实战训练包 (docs/cloudlab/)

**一句话**：在你自己的Linux虚拟机上，按世赛评分逻辑练真功夫——每关一张任务书+一个自动评分脚本，像真实赛场一样验收。

**三环境方案**：
| 方案 | 适合 | 最低配置 | 说明 |
|------|------|---------|------|
| A · VMware Workstation Pro | Windows/Linux实体机 | 2C4G，L4建议4C8G | 个人使用完全免费 |
| B · VirtualBox | 想全免费开源 | 同上 | 配Guest Additions |
| C · 云主机免费额度 | 没有合适实体机 | 1C2G起步 | 华为云KooLabs/阿里云试用/AWS免费套餐 |

**系统选择**：新手推荐Ubuntu 24.04 LTS；想贴赛场选Rocky 9。

**四关地图**：

| 关卡 | 主题 | 评分脚本 | 任务书 | 对应教程 | 满分 |
|------|------|---------|--------|---------|------|
| L1 | Linux基础（初始化/服务/备份/磁盘/计划任务） | grade_l1.sh | L1-Linux.md | 第1/3/9章 | 100 |
| L2 | 网络服务（DNS/HTTPS/负载均衡/健康检查） | grade_l2.sh | L2-网络服务.md | 第2/4/5/6章 | 100 |
| L3 | 容器化（镜像/容器/卷/Compose/私有仓库） | grade_l3.sh | L3-Docker.md | 第10章 | 100 |
| L4 | Kubernetes（集群/工作负载/暴露/存储/配置/弹性） | grade_l4.sh | L4-Kubernetes.md | 第11章 | 100 |

**评级线**：60及格→85优秀→拍快照进下一关。

**故障注入排错**（世赛半条命）：
- L1打到优秀后，运行 `make_fault_l1.sh` 注入6个真实故障
- 限时30分钟排障，修回100分即毕业标准
- 口诀：链路→系统→服务→应用，逐层定位；先 `systemctl status`，再 `journalctl -xe`

### 4.2 L1-Linux基础任务书 (16个评分点，满分100)

| # | 分值 | 评分点 |
|---|------|--------|
| 1 | 5 | 主机名为 cloudlab |
| 2 | 5 | 时区 Asia/Shanghai |
| 3 | 5 | 用户 deployer 已创建 |
| 4 | 5 | deployer 有 sudo 权限 |
| 5 | 5 | deployer 已配SSH密钥且权限600 |
| 6 | 5 | sshd 运行且监听22 |
| 7 | 5 | 防火墙放行 http |
| 8 | 10 | nginx 运行中 |
| 9 | 10 | 本机80返回200 |
| 10 | 5 | 首页含 CloudLab 字样 |
| 11 | 10 | 自定义systemd服务 app 运行中 |
| 12 | 5 | /opt/backup.sh 存在可执行 |
| 13 | 5 | /var/backups/ 有今天的 tar.gz |
| 14 | 10 | root计划任务每天2点备份 |
| 15 | 10 | 磁盘挂载点 /data 生效 |
| 16 | 5 | /opt/sysinfo.sh 输出含内核版本 |

### 4.3 L3-Docker容器化任务书 (11个评分点，满分100)

| # | 分值 | 评分点 |
|---|------|--------|
| 1 | 10 | Docker已安装 |
| 2 | 10 | 守护进程运行中 |
| 3 | 10 | 自建镜像 cloudlab-web 存在 |
| 4 | 10 | 容器 web1 运行中 |
| 5 | 10 | http://127.0.0.1:8081/ 返回200 |
| 6 | 10 | web1 挂载了数据卷/绑定目录 |
| 7 | 5 | /opt/cloudlab/ 下有Compose文件 |
| 8 | 5 | Compose服务已运行 |
| 9 | 10 | 私有仓库运行在5000 |
| 10 | 10 | cloudlab-web 已推送进仓库 |
| 11 | 10 | web1 在自定义网络 cloudnet 上 |

### 4.4 环境一键部署脚本

#### k8s-cluster.sh (Kubernetes集群一键脚本)
- 拓扑：1 master + N node（默认2），containerd运行时，flannel CNI
- 兼容：CentOS 7.9+/openEuler 22.03+/Ubuntu 20.04+
- 用法：`bash k8s-cluster.sh master [v1.28.2]` / `bash k8s-cluster.sh node <join命令>`
- 幂等：已完成步骤自动跳过，日志：/var/log/k8s-install.log

#### openstack-train-allinone.sh (OpenStack双机部署脚本)
- 用途：省赛/国赛/金砖全真模拟的标准考场环境（controller + compute）
- 兼容：CentOS 7.9/openEuler 22.03
- 用法：`bash openstack-train-allinone.sh controller` / `bash openstack-train-allinone.sh compute`
- 默认IP：controller 192.168.100.10，compute 192.168.100.20

---

## 五、保姆级教程（20章）云计算相关章节

| 章节 | 标题 | 预计时间 | 核心内容 |
|------|------|---------|---------|
| 第1章 | Linux零基础 | 2-4周 | 命令/文件/服务，虚拟机安装 |
| 第2章 | 网络零基础 | - | 网络基础 |
| 第3章 | 服务器实战 | - | Nginx/数据库/服务部署 |
| 第4章 | HTTPS与证书 | - | 自签证书、Nginx配置443 |
| 第5章 | DNS实战 | - | 解析流程、hosts、DNS |
| 第6章 | 负载均衡与高可用 | - | Nginx/HAProxy/Keepalived |
| 第7章 | 故障排查专题 | - | 六步排障法 |
| 第8章 | WindowsServer基础 | - | AD域、Windows Server |
| 第9章 | Shell脚本进阶 | - | 变量、条件、循环、函数、管道 |
| 第10章 | Docker容器入门 | 2周 | 容器vs虚拟机、镜像/容器/卷/Compose/私有仓库 |
| 第11章 | Kubernetes入门 | 3-4周 | 控制平面/etcd/调度器/声明式/minikube |
| 第12章 | AWS云平台实践 | - | VPC/EC2/S3/RDS/IAM/CloudWatch |
| 第13章 | 自动化运维 | - | Ansible/Terraform |
| 第14章 | 监控与日志 | - | CloudWatch/日志系统 |
| 第15章 | 安全加固 | - | SELinux/AppArmor/auditd/CIS Benchmark |
| 第16章 | 真题实战 | - | 限时真题+复盘5问 |
| 第17章 | 机房管理 | - | 硬件/机房运维 |
| 第18章 | 装机从零到极致 | - | 装机全流程 |
| 第19章 | 编译原理 | - | gcc/make/cmake |
| 第20章 | 锐捷云平台基础 | - | 锐捷云平台 |

---

## 六、AWS 公有云核心 (docs/knowledge/05-公有云核心-AWS.md)

**定位**：世界赛自2019年起由AWS提供比赛平台；韩国赛=AWS全家桶深度考；中国"公有云"赛卷考华为云/阿里云。**本章以AWS为主线，其他云用对照表迁移。**

**能力清单**：
- 默画AWS核心服务关系图；讲清每个服务解决什么问题
- 只用CLI/Terraform从零搭出多可用区、公私子网分明的VPC
- 计算/存储/数据库/网络/安全/监控六大类核心服务全部实操过
- 能读题→换算成架构→估算成本→部署→自测
- 理解Well-Architected六支柱并用于答题

**知识地图（AWS主线）**：

1. **身份与权限**：IAM（用户/组/角色/策略JSON）、AssumeRole与STS、EC2 Instance Profile、IRSA（EKS用IAM角色）、MFA、Access Analyzer、CloudTrail审计
2. **网络**：VPC/子网/路由表/IGW/NAT GW、安全组vsNACL、VPC Peering/Transit Gateway/PrivateLink、终端节点、Route53 DNS、Network Firewall、CloudFront、ELB三兄弟(ALB/NLB/GWLB)
3. **计算**：EC2（规格族/AMI/User Data/cloud-init/Placement/Spot/RI/Savings Plans）、Auto Scaling、Lambda/Fargate/EventBridge/Step Functions、ECS/EKS/ECR
4. **存储**：S3（桶策略/版本/生命周期/事件通知/跨区复制）、EBS（gp3/io2/快照）、EFS/FSx、Storage Gateway、AWS Backup
5. **数据库**：RDS/Aurora（MySQL/PostgreSQL/Multi-AZ/只读副本/性能洞察）、DynamoDB（表设计/PK/SK/GSI/LSI/Streams/TTL）、ElastiCache、Redshift/Athena/Glue、MSK/Kinesis
6. **安全与合规**：KMS（每服务独立密钥）、Secrets Manager/Parameter Store、WAF、Shield/DDoS、GuardDuty/Security Hub/Inspector、ACM证书
7. **监控与成本**：CloudWatch（指标/日志/告警/Container Insights/Logs Insights）、CloudTrail/X-Ray、Cost Explorer/Budgets（成本优化：right-sizing、Spot、S3分层、空闲资源清理）

**其他云对照表**（快速迁移）：
| 能力 | AWS | Azure | GCP | 华为云 | 阿里云 |
|------|-----|-------|-----|--------|--------|
| 虚机 | EC2 | VM | Compute Engine | ECS | ECS |
| 对象存储 | S3 | Blob | GCS | OBS | OSS |
| 负载均衡 | ELB | LB/AppGW | Cloud LB | ELB | SLB |
| K8s | EKS | AKS | GKE | CCE | ACK |
| 关系库 | RDS | SQL DB | Cloud SQL | RDS | RDS |
| NoSQL | DynamoDB | Cosmos DB | Firestore | DDS | Tablestore |
| CDN | CloudFront | Front Door | Cloud CDN | CDN | CDN |
| IAM | IAM | Entra ID | Cloud IAM | IAM | RAM |
| 监控 | CloudWatch | Monitor | Cloud Ops | AOM | ARMS |

---

## 七、学习路线整合

### 7.1 零基础4周冲刺 (learn/cloud/4weeks.html)

**第1周 · 先能操作（把Linux用起来）**：
- D1：装一台属于你的Linux（VMware/VirtualBox+Ubuntu Server）
- D2：命令行生存技能（文件操作、管道重定向、grep/find/wc）
- D3：用户与权限（useradd/passwd/usermod/id/chmod/chown/sudo）
- D4：装软件（apt/dnf安装Nginx）
- D5：服务与日志（systemctl/journalctl）

**第2周 · 能提供服务（网站/数据库/安全）**：
- D8：域名解析（DNS与hosts）
- D9：把网站配起来（Nginx虚拟主机）
- D10：HTTPS与证书（openssl自签、Nginx 443）
- D11：数据库入门（MariaDB/MySQL，mysqldump备份恢复）
- D12：让网站用上数据库（PHP/Python读数据库）
- D13：防火墙与SSH加固

**第3周 · 云平台（把东西搬到云上）**：
- D15：云平台第一天（控制台与区域）
- D16：IAM（账号与权限）
- D17：VPC与安全组
- D18：EC2（把服务器开到云上）
- D19：S3（对象存储与静态网站）
- D20：托管数据库与备份（RDS）

**第4周 · 真题与拿分（对准初级赛）**：
- D22：一条龙综合演练（Nginx+数据库+DNS，限时90分钟）
- D23：排障专项（自己造坏再修好，六步排障法）
- D24：命令盲测+口述演练
- D25-D28：真题一、真题复盘、真题二、赛前清单

**阶梯**：
- **初级**（校赛/市赛/省选拔初赛）：Linux基础操作→服务部署→简单网络配置→云平台开机器（这4周练的就是这一级）
- **中级**（省赛/国赛预选）：加Windows Server+AD域、负载均衡与高可用、Docker容器、监控与日志
- **高级**（国赛/世赛选拔）：Kubernetes与编排、IaC（Ansible/Terraform）、CI/CD流水线、全场景故障排查、成本与性能优化、SLO意识

**周期参考**：初级从零到能打≈4-8周；中级≈3-6个月；高级≈12个月以上（世赛选手备赛约1000小时）。

---

## 八、AWS Educate 资源

**aws-educate/** 目录包含：
- catalog.json/catalog.md/catalog.tsv：AWS Educate 目录
- course.json/course.md/course.zh.json/course.zh.md：AWS Educate 课程
- index.html：AWS Educate 课程页面
- learning-paths.json：学习路径
- offline.md：离线使用说明
- README.md：说明文档

---

## 九、工具与构建

### 9.1 质量门禁 (tools/verify_all.py)
14项检查：行尾/bash/js/tools语法/站内体检/md路径引用/章节结构/代码块语法与实跑/yaml/manifest结构/增量同步/数字一致性/PWA预缓存。

### 9.2 增量内容插入 (tools/add_study_docs.py)
新增内容进资料中心走增量通道，不要跑全量重建（全量重建会静默删掉两千多篇）。
用法：`python tools/add_study_docs.py --spec tools/study_additions.json`

### 9.3 构建与发布
- GitHub Actions：build-android/build-ios/sign-ios/build-windows/build-macos/build-linux（workflow_dispatch，可指定上传到Release）
- 本地：clients/android/build_ci.sh（需Android SDK）；clients/windows与clients/linux需zig；clients/macos与clients/ios需macOS+Xcode
- Windows本机签IPA：clients/ios/sign.ps1（zsign）
- 质检：`python tools/qc/full_media_probe.py <目录>`（全部视频逐部解码体检）
- 链接体检：`python tools/linkcheck.py`（并发检测资源总库全部外链）

---

## 十、如何参与共建

1. 发现内容错误、想补充资料、或想参与开发 → 开 Issue / PR
2. 想加入的内容（新的科目、省份真题、赛事资料）都可以提出，收集到就会加进来
3. 云计算/Linux 新内容建议落到：
   - 页面：`learn/cloud/` 子目录
   - 内容数据：`learn/files+` + `study-data/` + `multiskill/`
   - 教程：`docs/tutorial/`（按章节编号）
   - 知识地图：`docs/knowledge/`（按章节编号）

---

## 十一、关键入口链接（站内）

- 云计算世赛备战中心：`learn/cloud/index.html`
- 全赛模拟中心：`learn/cloud/contest/index.html`
- 全真模拟执行器：`learn/cloud/contest/sim.html`
- 真机环境搭建指南：`learn/cloud/contest/env/README.md`
- 备赛书单：`learn/cloud/books.html`
- 认证地图：`learn/cloud/certs.html`
- 首赛30天作战板：`learn/cloud/start.html`
- 30天冲刺手册：`learn/cloud/sprint.html`
- 七天开蒙卡：`learn/cloud/week1.html`
- 4周冲刺计划：`learn/cloud/4weeks.html`
- 实战训练场：`learn/cloud/lab.html`
- 云计算实战训练包总说明：`docs/cloudlab/README.md`
- L1-Linux任务书：`docs/cloudlab/tasks/L1-Linux.md`
- L3-Docker任务书：`docs/cloudlab/tasks/L3-Docker.md`
- AWS Educate：`learn/courses/aws-educate.html`
- 资源总库：`library.html`

---

**本报告基于知识公社仓库 (TaiMaBenJi/knowledge-commons) 的完整文件树整理，涵盖了所有云计算和 Linux 相关内容。如需深入某个具体章节或文件，可进一步查阅对应源文件。**
