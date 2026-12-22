# 【背诵宝典】A 卷 + B 卷全覆盖 · 背会就拿分

> **这份宝典是什么**：把 A/B 卷 40 道理论题、全部数字参数、全部实操命令、排错方法、陷阱清单压缩成一份，**目标：背会 = 拿分**。
> A/B 卷答案位置全部错开（防背字母设计），所以**背知识点、背数字、背命令——不背 AB CD**。
>
> **背诵节奏（配合学习中枢的三天计划打卡）**：
> - 第 1 天早上：背第一、二部分（理论 30 条铁律），晚上能默写
> - 第 2 天早上：背第三部分（数字总表）+ 第四部分（模块A）
> - 第 3 天早上：背第五~七部分（命令 + 排错），考前只看最后的速览卡
> - **检验标准**：合上宝典，能默写数字总表 + 六步命令 = 达标

---

# 第一部分 · 理论 30 条铁律（A/B 卷 40 题全覆盖）

> 每条 = 一个考点。A 卷、B 卷问法不同，但答案就是这条知识。

## 云计算概念（5 条）

1. **云计算五大特征**：按需自助、广泛网络接入、资源池化、快速弹性、可计量服务。
   → 题问"不包括"：找最反着的选项（A 卷"设备必须专用"、B 卷"固定配置"）。
2. **IaaS** = 租基础设施（云主机/云服务器），**自己装系统**。
   → 在线 Office、邮箱、云盘、相册、在线文档协作全是 **SaaS**。
   → 判断技巧：用户**装不装操作系统**——装 = IaaS，不装直接用 = SaaS。
3. **私有云** = 仅供**单一组织内部**使用（不面向公众、不等于免费/收费）。
4. **虚拟化** = 一台物理机跑多台虚拟机（靠 Hypervisor）。
5. **部署模式只有三种**：公有云、私有云、混合云（教材加社区云）。
   → "局域网云""单机云"都是编的干扰项。

## Linux 基础（7 条）

6. **超级管理员 = root，UID = 0**（普通用户从 1000 起）。
7. **看 IP**：`ip addr`；**看进程**：`ps`（详细 `ps aux`，动态 `top`）。
8. **看文件权限详情**：`ls -l`；**看隐藏文件**：`ls -a`；**看当前目录**：`pwd`。
9. **chmod 改权限**：`+x` 加执行；`600` = 仅属主读写；`777` = 全开。
   → chown 改属主、chgrp 改属组、umask 设默认掩码——**都不能**直接设权限。
10. **时区**：看 = `timedatectl`；设 = `timedatectl set-timezone Asia/Shanghai`。
11. **看监听端口**：`ss -ltn`；**看 systemd 服务日志**：`journalctl`（如 `journalctl -u httpd`）。
12. **验证 Web 返回 200**：`curl -I http://127.0.0.1/`（ping 只测网络通，看不出 Web 状态）。

## 端口表 ⭐ 必背（1 条）

13. **HTTP 80 ｜ HTTPS 443 ｜ SSH 22 ｜ FTP 21(控制)+20(数据) ｜ MySQL 3306 ｜ PVE 管理 8006(https)**。
    → A 卷考 HTTP=80，B 卷考 FTP=21 / HTTPS=443 / PVE=8006——全在这一条里。

## 存储 / 网络（5 条）

14. **RAID**：RAID0 条带（0 冗余）；RAID1 镜像（**最少 2 块**）；RAID5 分布式校验（**最少 3 块**，允许坏 1 块）。
15. **/24 网段** = 256 个地址 − 网络地址 − 广播地址 = **可用 254**。
16. **网络号** = 主机位全 0（192.168.5.0/24 → 网络号 192.168.5.0）；**广播** = 主机位全 1（…255）；第一个可用主机 = …1。
17. **网关** = 跨网段转发数据的出口；**DNS** = 解析域名；**DHCP** = 自动分配 IP。
18. **静态 IP 重启不变**；DHCP 租约到期续租**可能变**。

## PVE / Docker / yum（5 条）

19. **PVE = KVM（完全虚拟化）+ LXC（容器）**，基于 Debian。
20. **PVE Web 管理界面：`https://IP:8006`**——必须 https、必须 8006。
21. **Qemu Guest Agent 作用** = 让宿主机与虚拟机协同（获取虚拟机 IP、安全关机等）。
22. **Docker**：**Dockerfile = 构建镜像**；**Docker Compose = 编排多容器**。
23. **本地 yum 源**：repo 文件的 baseurl 指向**挂载目录**，如 `baseurl=file:///mnt/cdrom`。

## 题库易错提醒（官方 226 题里的冷门坑）

- "Linux 返回上一级目录"：官方题库标答选 **cd...**（题库如此标注；实际命令是 `cd ..`，考试以题库为准）。
- "端口组到达其他 VLAN"：VLAN ID 填 **4095**。
- 多选题**全对才得分**，少选错选都 0 分——读题先圈"正确 / 不正确"。
- 判断题常考："混合云=公有+私有"（对）、"私有云必须付费"（错）、"DHCP 分配的 IP 永久不变"（错）。

---

# 第二部分 · 官方理论题库刷题法（226 题 = 154 单选 + 34 多选 + 38 判断）

1. 打开 `理论刷题台（含答案·勿外发）\理论刷题台.html`
2. 只刷单选 154 题 → 错题重练 → 官方题库模考 **≥ 80 分**才算过关
3. 再过多选 34 + 判断 38（晚上各 20 分钟）
4. 最后刷「A 卷理论模考」「B 卷理论模考」各 2 遍，**≥ 36/40**

---

# 第三部分 · 数字总表 ⭐⭐（整卷的命根子，必须一字不差）

## A 卷数字（练习卷）

| 项目 | A 卷数值 |
|---|---|
| PVE 管理密码 | `SkillCmpe@2025` |
| PVE IP | `10.23.15.【50+座位号】`（座位 12 → .62） |
| PVE 网关 | `10.23.15.1` |
| PVE 主机名 | `pve-[工位号].skillcmpe` |
| PVE 邮箱 | `[工位号]@SkillCmpe.local` |
| 网络名 / 桥接 | `PrivateNet` / `Null` |
| VM ID / 名称 | `1001` / `WebServer` |
| CPU | **4 颗 2 核**（sockets 4 × cores 2） |
| 内存 | **8GB**，最小内存 **1GB**（balloon 1024） |
| 磁盘 | **120GB** |
| 网站 IP | `10.23.15.【60+座位号】`（座位 12 → .72） |
| 网站网关 | `10.23.15.1` |
| 首页标题 | `Welcome to WebServer` |

## B 卷数字（正式比赛卷 · 网段全变）

| 项目 | B 卷数值 |
|---|---|
| PVE 管理密码 | `CloudComp@2026` |
| PVE IP | `10.23.16.【80+座位号】`（座位 12 → .92） |
| PVE 网关 | `10.23.16.1` |
| PVE 主机名 | `pveb-[工位号].cloudcomp` |
| PVE 邮箱 | `[工位号]@CloudComp.local` |
| 网络名 / 桥接 | `CloudNet` / `Null` |
| VM ID / 名称 | `2002` / `WebServerB` |
| CPU | **2 颗 4 核**（sockets 2 × cores 4） |
| 内存 | **4GB**，最小内存 **1GB**（balloon 1024） |
| 磁盘 | **100GB** |
| 网站 IP | `10.23.16.【90+座位号】`（座位 12 → 10.23.16.102） |
| 网站网关 | `10.23.16.1` |
| 首页标题 | `Welcome to WebServerB` |

## 两卷相同 · 永不变的数字

| 项目 | 数值 |
|---|---|
| 安装 Country / Time Zone / Keyboard | `China` / `Asia/Shanghai` / `U.S. English` |
| DNS 服务器 | `114.114.114.114` |
| PVE 管理入口 | `https://IP:8006`（用户 root） |
| 上传镜像名 | `CentOS-7-x86_64-DVD-1908` |
| PVE ISO | `proxmox-ve_6.xx.iso` |
| 报告命名 | `任务交付报告-{工位号}.pdf` → 存 `D:\提交\` |

> **记忆口诀**：A 卷 = 15 网段、50/60 基数、1001、4×2、8G、120G；
> B 卷 = 16 网段、80/90 基数、2002、2×4、4G、100G。**B 卷每个数都比 A 卷"换个位置"。**

---

# 第四部分 · 模块A · PVE 安装 7 步（顺序背死）

1. **开模拟考场** → 打开 `PVE模拟考场.html`，选卷、填工位号
2. **A1 挂 ISO**：选 `proxmox-ve_6.xx.iso` → 挂载方式选**虚拟光驱** → 点挂载 → 截图（20 分）
   ⚠️ 不要错选 CentOS 镜像
3. **装 PVE**：参数按第三部分数字表逐项填（Country=China → 密码 → 邮箱 → 主机名 → IP → 网关 → DNS 114.114.114.114）
4. **建网络**：名称 PrivateNet（A）/ CloudNet（B），桥接端口 `Null`
5. **关防火墙**：数据中心 → 防火墙 → 选项 → 输入防火墙 = **否**；或命令行：
   ```bash
   systemctl stop pve-firewall && systemctl disable pve-firewall
   systemctl status pve-firewall      # 截图：inactive (dead)
   ```
6. **浏览器访问**：`https://10.23.15.6X:8006`（A）/ `https://10.23.16.8X:8006`（B）→ 登录 root + 卷密码 → 截图（50 分）
7. **自检三问**：是不是 https？带没带 ：8006？IP 基数是 50+号（A）/ 80+号（B）吗？

---

# 第五部分 · 模块B · CentOS 六步命令（逐字背诵）

> 每步 = 「命令 → 验证 → 截图」。考场网卡名以 `ip addr` 实际为准（练习机是 eth1）。

## 第 1 步 · 配静态 IP（10 分）

```bash
vi /etc/sysconfig/network-scripts/ifcfg-eth1
```
改/写这几行（A 卷座位 12 示例，B 卷网段换 16、基数 90）：
```ini
TYPE=Ethernet
BOOTPROTO=static
NAME=eth1
DEVICE=eth1
ONBOOT=yes
IPADDR=10.23.15.72
PREFIX=24
GATEWAY=10.23.15.1
```
```bash
systemctl restart network
ip addr show eth1                # 看到目标 IP → 截图
```

## 第 2 步 · 挂光盘 + 本地 yum 源（10 分）

```bash
mkdir -p /mnt/cdrom
mount /dev/cdrom /mnt/cdrom
ls /mnt/cdrom                    # 看到 Packages/ repodata/ = 挂对
cat > /etc/yum.repos.d/local.repo <<'EOF'
[local]
name=local
baseurl=file:///mnt/cdrom
enabled=1
gpgcheck=0
EOF
yum clean all && yum makecache && yum repolist    # repolist 里有 local → 截图
```

## 第 3 步 · 装 Web 并启动（10 分）

```bash
yum install -y httpd
systemctl enable --now httpd     # enable + start 一步到位
systemctl status httpd           # active (running) → 截图
```

## 第 4 步 · 防火墙放行（10 分）

```bash
firewall-cmd --permanent --add-service=http
firewall-cmd --reload            # 少了这步 = 白做
firewall-cmd --list-all          # services 含 http → 截图
```

## 第 5 步 · 部署首页（10 分）

```bash
echo '<h1>Welcome to WebServer</h1>' > /var/www/html/index.html   # B卷写 WebServerB
curl -I http://127.0.0.1/        # 自测 200
curl -I http://10.23.15.72/      # 用比赛 IP 再测 → 截图这张
```
最后用**本机浏览器**开 `http://网站IP/` 截图（10 分的关键证据）。

## 第 6 步 · FTP 附加任务 + 维护两项（B11/B12）

```bash
yum install -y vsftpd
systemctl enable --now vsftpd
systemctl status vsftpd          # active → 截图
firewall-cmd --permanent --add-service=ftp && firewall-cmd --reload
```
B11 资源利用率：PVE 概要页截图，或 `top` / `free -h` / `df -h`。
B12 访问日志：`cat /var/log/httpd/access_log`（最好先让浏览器访问一次，日志里有记录再截）。

## 自评分（每周练完必跑）

```bash
bash /root/grade.sh A 12         # 卷 A；B 卷：bash /root/grade.sh B 12
bash /root/reset_env.sh          # 练完还原，再练下一遍
```

---

# 第六部分 · B 卷排错专项（10 分 · 裁判埋 2 处故障）

**五步口诀（顺序查，5 分钟修完）：`IP → 服务 → 防火墙 → 首页文件 → 端口/权限`**

```bash
ip addr                                          # ① IP 还在吗？网段对吗？ONBOOT=yes 吗？
systemctl status httpd                           # ② 服务活着吗？enabled 吗？
firewall-cmd --list-all && firewall-cmd --get-default-zone   # ③ http 放行了吗？zone 是不是 block？
cat /var/www/html/index.html                     # ④ 首页文件还在吗？
ss -ltn | grep -E ':80|:8080' ; ls -ld /var/www/html         # ⑤ 端口是不是 80？权限是不是 755？
```

**8 种预埋故障 → 修法对照**（背这张表，现象→修法）：

| 故障 | 现象 | 修法 |
|---|---|---|
| httpd 被停 | status inactive | `systemctl enable --now httpd` |
| 防火墙撤了 http | --list-all 没有 http | `firewall-cmd --permanent --add-service=http && firewall-cmd --reload` |
| 首页被删 | cat 报 No such file | 重新 `echo '<h1>Welcome to WebServerB</h1>' > /var/www/html/index.html` |
| IP 改错网段 | ip addr 不是 10.23.16.9X | 改回 ifcfg-eth1 正确值 → `systemctl restart network` |
| ONBOOT=no | 重启后网卡没 IP | ifcfg 里改 `ONBOOT=yes` → `systemctl restart network` |
| **监听改 8080** | 服务正常但 curl 80 拒绝连接；ss -ltn 见 8080 | httpd.conf 改回 `Listen 80` → `systemctl restart httpd` |
| **zone=block** | 服务+放行都正常，页面打不开；--get-default-zone = block | `firewall-cmd --set-default-zone=public` |
| **目录权限 700** | curl 返回 **403 Forbidden** | `chmod 755 /var/www/html` |

**现象速查（30 秒定位）**：
连接拒绝 → 查服务+端口（1/6）；超时 → 查防火墙（2/7）；403 → 查权限（8）；404 → 查首页文件（3）；IP 不对 → 查网段+ONBOOT（4/5）。

**验收**（修完必做）：`curl -s -o /dev/null -w '%{http_code}' http://10.23.16.9X/` 返回 **200**，或本机浏览器打开截图。
注意：埋的是 **2 处**故障——修好一处别停手，五步全查完。查看故障库清单：`bash /root/fault_lib.sh list`。

---

# 第七部分 · 20 条陷阱（每条都真实扣过分）

1. PVE 管理 = **https + 8006**，写 http 或漏端口 = 白屏 0 分
2. CentOS 的 Web 服务叫 **httpd**（apache2 是 Ubuntu 的）
3. A1 挂载选 **proxmox-ve_6.xx.iso**，错选 CentOS 镜像全错
4. IP 主机位 = **基数 + 座位号**；A 卷 50/60、B 卷 80/90；网关固定 `.1`
5. B 卷网段 **10.23.16.x**——照抄 A 卷 10.23.15 全错
6. `4 颗 2 核` = sockets 4 × cores 2；`2 颗 4 核` = sockets 2 × cores 4——**别填反**
7. PVE **没有 --minmemory** 参数；最小内存用 balloon（`--memory 8192 --balloon 1024`）
8. `--permanent` 必须跟 `--reload`，只做一半 = 规则不生效
9. 服务要 **enable + start**（用 `enable --now` 一步到位），漏 enable 重启就丢
10. VM ID：A=**1001**，B=**2002**；名称 WebServer / **WebServerB**
11. 首页标题带卷名：`Welcome to WebServer` / `Welcome to WebServerB`
12. 本地源 baseurl = `file:///mnt/cdrom`（三个斜杠：file:// 协议 + / 绝对路径）
13. 没挂本地源就 yum install = Could not resolve 报错（考场无外网）
14. FTP：控制 **21**、数据 **20**；HTTPS **443**；SSH **22**
15. /24 可用主机 = **254**；网络号主机位全 0，广播全 1
16. 理论"不包括"题：选**最反着**的那个选项
17. 截图**只截命令 + 返回结果**，不截全屏；**错误结果不得分**——先确认对再截
18. 做一步截一步，别攒到最后；`$`/`{ }` 里的变量先替换成实际值
19. 报告另存 PDF：`任务交付报告-{工位号}.pdf` → 存 `D:\提交\`
20. 排错别急着重装——四步口诀查完（埋 2 处故障，修 1 处≠完成）

---

# 附 · 考前 5 分钟速览卡（打印或抄在手心）

```text
【A卷】 PVE=10.23.15.(50+号) 站=10.23.15.(60+号) 密码SkillCmpe@2025
        ID1001 WebServer 4颗2核 8G/1G 120G  首页 Welcome to WebServer
【B卷】 PVE=10.23.16.(80+号) 站=10.23.16.(90+号) 密码CloudComp@2026
        ID2002 WebServerB 2颗4核 4G/1G 100G 首页 Welcome to WebServerB
【同】  网关.1 DNS 114.114.114.114 管理 https://IP:8006(root)
        ISO=proxmox-ve_6.xx.iso  镜像=CentOS-7-x86_64-DVD-1908
【端口】HTTP80 HTTPS443 SSH22 FTP21/20 MySQL3306 PVE8006
【B6-10】vi ifcfg-eth1 → restart network → mount /dev/cdrom → local.repo
        → yum install httpd → enable --now → --permanent --add-service=http
        → --reload → echo 首页 → curl 200 → 浏览器截图
【FTP】 yum install vsftpd → enable --now → add-service=ftp → --reload
【排错】 ip addr → status httpd → --list-all+zone → cat index.html → ss -ltn+ls -ld（8种2处查全）
【自评】 bash /root/grade.sh A|B <座位>   还原 bash /root/reset_env.sh
【铁律】 做一步截一步｜只截命令+结果｜错误不截｜报告存 D:\提交\ 命名带工位号
```
