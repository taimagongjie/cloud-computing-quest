# Linux 主线精要：从系统基础到机房硬件与安全加固

> 本册是"云计算与 Linux 整合研究"系列的第 2 册，把 knowledge-commons 仓库中散落在 tutorial / knowledge / room / cloudlab 四处的 Linux、操作系统、网络服务、机房硬件、排障与加固内容，按"能照着做"的顺序重排成一条主线。
> 适用读者：已经能开一台 Linux 机器、准备打世界技能大赛（云计算/IT 网络系统管理）或做初级运维的人；也适合当"忘了某个命令就翻一页"的手册。

## 来源与口径

- 源仓库：`D:/Desktop/学习/kcgit`（下文所有 `docs/...` 路径都相对于该仓库根）
- 主要来源：`docs/tutorial/01|02|03|04|05|06|07|09|15|17|18-*.md`、`docs/knowledge/01|02|03-*.md`、`docs/room/02|03|04|05|06-*.md`、`docs/cloudlab/tasks/L1-Linux.md`、`docs/cloudlab/grade/grade_l1.sh`
- 合并原则：同主题在多份源文件中重复时合并为一节，命令取最完整版本，数值取源文件原文；每节末尾标注来源。
- 未在源文件中出现的结论，一律标注"（源文件未覆盖，属外部补充）"，不作为已验证事实。
- 命令与配置片段保留源文件原始写法（含 Ubuntu 系 `apt` 与 RHEL 系 `dnf` 的差异说明）。

---

## 0. 一页速览

| # | 主题 | 核心结论（一句话） | 对应源文件 |
|---|------|------------------|-----------|
| 1 | Linux 系统基础 | 一切从 `/` 开始；权限=644/755/600 三档打天下；服务用 systemctl + journalctl 看 | `docs/tutorial/01-Linux零基础-保姆级.md`、`docs/knowledge/01-基础-Linux与操作系统.md` |
| 2 | 网络与 DNS/HTTPS/负载均衡 | 排障顺序固定：网卡→IP/网关→DNS→端口/防火墙；证书三件套 key/csr/crt；VIP 靠 VRRP | `docs/tutorial/02-网络零基础-保姆级.md`、`04-HTTPS与证书-保姆级.md`、`05-DNS实战-保姆级.md`、`06-负载均衡与高可用-保姆级.md`、`docs/knowledge/02-网络工程.md` |
| 3 | 企业服务全栈 | Web/邮件/文件/目录/PKI/LDAP/Samba 七件套，考的是"证书不报错、匿名能读、认证能写" | `docs/tutorial/03-服务器实战-保姆级.md`、`docs/knowledge/03-企业服务全栈.md` |
| 4 | Shell 与自动化 | set -euo pipefail + trap 是脚本及格线；awk/sed/grep 三把刀处理日志 | `docs/tutorial/09-Shell脚本进阶-保姆级.md`、`docs/room/04-部署与自动化修炼.md` |
| 5 | 机房硬件 | 电冷火网柜铁装置维预账；RAID ≠ 备份；带外管理绝不暴露公网 | `docs/tutorial/17-机房管理-保姆级.md`、`18-装机从零到极致-保姆级.md`、`docs/room/02-基础设施修炼.md`、`03-服务器与存储修炼.md` |
| 6 | 运维监控 | 日检/周检/月检三张表 + 3-2-1 备份 + 变更五步 | `docs/room/05-运维与监控修炼.md`、`docs/tutorial/17-机房管理-保姆级.md` |
| 7 | 安全加固 | 先备份再改 sshd，`sshd -t` 校验，别关当前会话；最小权限 + 审计留痕 | `docs/tutorial/15-安全加固-保姆级.md`、`docs/room/06-安全与合规修炼.md` |
| 8 | 故障排查 | 三条铁律 + 六步破案 + 18 个高频案例；先看日志再猜原因 | `docs/tutorial/07-故障排查专题-保姆级.md` |
| 附 | 实验与评分 | CloudLab L1 共 16 个评分点 100 分，60 及格 85 优秀，`grade_l1.sh` 自动判分 | `docs/cloudlab/tasks/L1-Linux.md`、`docs/cloudlab/grade/grade_l1.sh` |

> **分两段读**：第 1-4 章是「基础系统 + 网络 + 服务 + 自动化」（约 1400 行），第 5-8 章是「机房硬件 + 运维 + 安全 + 排障」（约 660 行）。中间以第 5 章机房硬件为界，适合拆成两个学习阶段。

---

# 第 1 章 Linux 系统基础

本章目标：把"命令 → 文件 → 权限 → 服务 → 脚本 → 磁盘"这条最小闭环打通。学完应能独立完成一台服务器从裸机到"能跑 Web 服务并自启"的全过程。

## 1.1 为什么服务器用 Linux

源文件给出的四条理由：免费（无授权费，可批量部署）、稳定（长时间运行不重启）、省资源（无图形界面，同一台机器能跑更多服务）、安全（权限模型 + 开源审计）；外加一条工程理由——命令行强，所有操作可脚本化、可远程、可复现。

学 Linux 只需盯三件事：**命令**（怎么操作）、**文件**（东西放在哪）、**服务**（程序怎么常驻）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.2 准备一台可练手的机器

| 方案 | 关键参数 | 适合谁 |
|------|---------|--------|
| VMware Workstation Player + Ubuntu 22.04 LTS 镜像 | 磁盘 20GB+、内存 4096MB、2 核、网络适配器选 **NAT**；镜像从清华源 `mirrors.tuna.tsinghua.edu.cn/ubuntu-releases` 下（约 4GB） | 有本地机器，想随便折腾、随时快照回滚 |
| 云服务器（学生机/轻量应用服务器） | 2 核 2GB 约 10–25 元/月；记下公网 IP / 用户名 / 密码；Windows 用 FinalShell / Xshell / PuTTY，手机用 Termius；连 **22** 端口 | 想练"真远程"，且需要公网验证域名/证书 |
| WSL2 | 管理员 PowerShell 执行 `wsl --install` 后重启 | 只想练命令行，不碰服务 |

新手五个坑（源文件明确列出）：

1. BIOS 里没开 Intel VT-x / AMD SVM → 虚拟机起不来；
2. 内存给太小（<2GB）→ 装系统就卡死；
3. 镜像没下完（4GB 的文件下到 2GB 就双击）→ 安装器报错；
4. 云服务器**安全组没放行 22** → SSH 连不上（这是"云上第一坑"）；
5. WSL 报错先 `wsl --update`。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.3 命令行基本功

提示符 `student@ubuntu:~$` 拆解：`用户名@主机名:当前目录$`；`$` = 普通用户，`#` = root。

| 动作 | 命令 | 备注 |
|------|------|------|
| 补全 | `Tab` | 连按两次列出所有候选 |
| 历史 | `↑` / `history` | 找回上一条命令 |
| 查手册 | `man ls` / `ls --help` | man 里按 `q` 退出 |
| 清屏 | `clear` 或 `Ctrl+L` | |
| 中断 | `Ctrl+C` | 命令卡住/刷屏时的救命键 |

命令结构统一为 `命令名 [选项] [操作对象]`，例如 `ls -l /home`、`cp -r 目录A 目录B`。报错 `hello: command not found` 的含义见 1.9 节（PATH 问题）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.4 文件系统：一棵树，没有盘符

Linux 只有一棵以 `/` 为根的树（FHS 标准）：

| 路径 | 放什么 | 典型用途 |
|------|--------|---------|
| `/home/用户名`（简写 `~`） | 用户家目录 | 自己的脚本、练习文件 |
| `/etc` | 所有配置文件 | nginx.conf、sshd_config、fstab |
| `/var/log` | 日志 | syslog、auth.log、nginx/ |
| `/tmp` | 临时文件（重启可能清空） | 解压、测试 |
| `/usr`、`/bin`、`/sbin` | 程序与命令 | /usr/bin/ls |
| `/root` | root 的家目录 | 仅 root 可进 |
| `/dev` | 设备文件 | /dev/sda、/dev/null |

绝对路径以 `/` 开头；相对路径靠 `.`（当前）和 `..`（上一层）定位。

```bash
pwd                  # 我在哪
ls -l                # 首列 d=目录 -=普通文件 l=软链接
ls -a                # 显示隐藏文件（.bashrc）
ls -lh               # 人类可读大小：4.0K / 1.2M
cd /var/log          # 绝对路径进入
cd ~                 # 回家目录
cd ..                # 上一层
cd -                 # 回到上一个目录（在两个目录间来回跳）
```

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.5 文件操作六件套

```bash
mkdir test1
mkdir -p a/b/c            # 递归建多层；不加 -p 直接建三层会报错
touch hello.txt           # 建空文件（也用于更新 mtime）
cp hello.txt hello_backup.txt
cp hello.txt /tmp/
cp -r lab /tmp/           # 复制目录必须 -r（新手最常忘）
mv hello.txt world.txt    # 同目录改名
mv world.txt /tmp/        # 移动
mv lab /tmp/              # 移动目录不用 -r（与 cp 相反）
rm hello_backup.txt       # ⚠️ Linux 没有回收站
rm -r lab                 # 删目录
rm -rf lab                # 强制删，不问
```

两条铁律（源文件原文）：敲完 `rm -rf` 手指离开回车，先瞪 3 秒确认路径；绝不执行来源不明的 `rm -rf`（包括网上教程里的）。

看内容：

```bash
cat poem.txt          # 小文件全打印
cat -n poem.txt       # 带行号
less /etc/services    # 大文件分页：空格翻页、b 上翻、/关键词 搜索、q 退出
head -5 poem.txt      # 前 5 行
tail -20 /var/log/syslog   # 排错第一命令
tail -f /var/log/syslog    # 实时跟踪，Ctrl+C 退出
wc -l poem.txt        # 行数（最常用）
```

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.6 权限：三种人 × 三种动作

三种人：`u`（owner 主人）、`g`（同组）、`o`（others 其他人），加一个万能身份 root。
三种动作：`r` 读（目录=可列目录）、`w` 写（目录=可增删文件）、`x` 执行（目录=可 cd 进入）。

```
-rw-r--r-- 1 student student 62 Sep 16 10:20 poem.txt
↑ ↑↑↑ ↑↑↑ ↑↑↑
①  ②   ③   ④      ① 类型  ② u  ③ g  ④ o
```

数字法记忆表（背下来）：

| 权限 | 数字 | 权限 | 数字 |
|------|-----|------|-----|
| `---` | 0 | `r--` | 4 |
| `--x` | 1 | `r-x` | 5 |
| `-w-` | 2 | `rw-` | 6 |
| `-wx` | 3 | `rwx` | 7 |

规则：r=4、w=2、x=1，要什么加起来。

```bash
chmod 644 poem.txt     # 普通文件标准权限
chmod 755 myscript.sh  # 脚本/目录标准权限
chmod 600 secret.txt   # 只有主人读写（私钥、密码文件）
chmod 700 myfolder     # 只有主人能进
chmod u+x script.sh    # 符号法：给主人加执行
chmod +x script.sh     # 等价于 u+x，最常用
sudo chown -R www-data:www-data /var/www/html   # 改属主属组（-R 递归）
```

`sudo` 四个要点：用户须在 sudoers 名单（安装系统时创建的第一个用户默认在）；输密码**无回显**（不是键盘坏了）；默认 15 分钟内免重复输；见 `Permission denied` 先想"是不是该加 sudo"。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.7 装软件：apt / dnf 包管理器

软件仓库机制解决三件事：自动找最新版、自动装依赖、一键升级卸载。

```bash
sudo apt update            # 刷新软件目录（装任何软件前先跑，铁律）
sudo apt install nginx
sudo apt install -y nginx  # -y 自动确认（脚本里常用）
sudo apt remove nginx
sudo apt upgrade
apt search nginx           # 搜包
apt show nginx             # 看版本/大小/说明
nginx -v                   # 装完验证：nginx version: nginx/1.18.0 (Ubuntu)
```

RHEL 系对应 `dnf install/remove/upgrade`（旧版 `yum`），Debian 系另有 `dpkg -l` 查已装包。

四个典型报错：

| 报错 | 原因 | 处置 |
|------|------|------|
| `Could not get lock /var/lib/dpkg/lock-frontend` | 另一个 apt 在跑（常见系统自动更新） | 等 2 分钟重试，或按提示 kill 相关进程 |
| 下载很慢/超时 | 没换国内源 | 换清华/阿里源；云服务器通常已配好 |
| `E: Unable to locate package xxx` | 名字拼错，或忘了 `apt update` | 先 update 再装 |
| 提示 `apt --fix-broken install` | 上次安装中断 | 按提示跑修复 |

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.8 进程与服务：systemctl + journalctl

进程 = 正在运行的程序（有 PID、有属主、占资源）；服务 = 开机自动在后台常驻的进程。

```bash
ps aux                 # 快照：USER PID %CPU %MEM VSZ RSS TTY STAT START TIME COMMAND
ps aux | grep nginx    # 只看某程序
top                    # 动态排行，q 退出；htop 更好看（apt install htop）
kill 12345             # 礼貌结束
kill -9 12345          # 强杀（最后手段，相当于拔电源）
```

systemctl 六个动作（以 nginx 为例）：

```bash
sudo systemctl start nginx
sudo systemctl stop nginx
sudo systemctl restart nginx     # 改配置后用
sudo systemctl status nginx      # ★最常用
sudo systemctl enable nginx      # 开机自启
sudo systemctl disable nginx
sudo systemctl enable --now ssh  # 装好并立即启动（一句顶两句）
journalctl -u nginx --no-pager | tail -20   # 看该服务日志
```

`status` 输出怎么读：`Active: active (running)` = 活着；`inactive (dead)` = 死了；`failed` = 启动失败（往下翻有原因）。

完整闭环练习（源文件原样）：

```bash
sudo systemctl status nginx      # active (running)
curl http://localhost            # 输出 Welcome to nginx!
sudo systemctl stop nginx
curl http://localhost            # Connection refused —— 服务停了，门关了
sudo systemctl start nginx
sudo systemctl enable nginx
```

四个典型故障：status 显示 failed → `journalctl -u 服务名 | tail -30`；`curl: (7) Failed to connect` → 先查状态再查监听 `ss -tlnp | grep 80`；`Job for xxx.service failed` → 多半配置语法错，`sudo nginx -t` 检查；改完配置没生效 → 九成忘了 restart。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.9 管道与重定向（本节最重要）

三条通道：0 标准输入、1 标准输出、2 标准错误。

```bash
echo "第一行" > note.txt        # > 覆盖写（会清空原内容）
echo "第二行" >> note.txt       # >> 追加
ls /no/such/dir 2> error.txt    # 只把错误写进文件
ls /no/such/dir 2> /dev/null    # 错误丢黑洞（天天见）
some_command > all.log 2>&1     # 正常+错误都进同一文件
wc -l < note.txt                # 从文件喂输入
```

管道 `|` 把左边输出交给右边：

```bash
ps aux | grep nginx
cat /etc/passwd | wc -l           # 这台机器有几个账号
history | grep apt | tail -5      # 我刚才那条 apt 敲了什么
ls -l /usr/bin | wc -l            # /usr/bin 里有多少个命令
```

Linux 哲学：每个小命令只干好一件事，用管道拼起来干大事。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.10 查找与文本处理：find / grep / sed / awk

```bash
find /etc -name "nginx.conf"
find ~ -name "*.txt"
find / -name "*.log" 2>/dev/null        # 全盘找，藏掉没权限的报错
find ~ -type d -name "lab"              # 只找目录
find /tmp -mtime +7                     # 7 天前修改过的
find ~/lab -name "*.txt" -exec wc -l {} ;   # 找到后逐个执行（{} 是文件名，\; 结束）

grep "error" /var/log/syslog
grep -i "error" app.log     # 忽略大小写
grep -n "error" app.log     # 带行号
grep -r "hello" ~/lab       # 递归搜目录 ★
grep -v "info" app.log      # 反选
grep -c "error" app.log     # 只数匹配行数
```

```bash
sed 's/旧/新/' file.txt      # 只在屏幕改
sed 's/旧/新/g' file.txt     # 整行所有替换
sed -i 's/abc/xyz/g' file.txt    # ★ -i 才真正写回文件
sed -n '10,20p' file.txt     # 打印 10-20 行
sed '/^#/d' file.conf        # 删掉注释行

awk '{print $1}' file.txt             # 第 1 列
awk '{print $1, $3}' file.txt
awk -F: '{print $1}' /etc/passwd      # 指定冒号分隔
awk -F: '$3 >= 1000 {print $1}' /etc/passwd   # UID≥1000 = 真人用户
ps aux | awk '{print $2, $11}' | head         # PID + 程序名
```

`which python3`（命令在哪）、`whereis nginx`（相关文件都在哪）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.11 编辑文件：nano 与 vim

| 编辑器 | 操作 | 适用 |
|--------|------|------|
| nano | 直接打字；`Ctrl+O` 保存（回车确认）、`Ctrl+X` 退出、`Ctrl+W` 搜索、`Ctrl+K` 剪切行 | 临时改几行配置 |
| vim | `i` 进入编辑、`Esc` 回普通模式、`:wq` 保存退出、`:q!` 不保存强退 | 比赛环境只有 vim 时 |

vim 存活口诀：**"i 进去，Esc 出来，:wq 保存，:q! 逃跑。"**

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.12 环境变量与 PATH

环境变量是"系统里的全局便利贴"：

```bash
echo $HOME      # /home/student
echo $USER
echo $PATH      # /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
MY_NAME="张三"  # 等号两边不能有空格（新手高频错误）
```

`command not found` 的真相：命令不在 PATH 列出的任何目录里。三种修法：

```bash
/opt/myapp/start.sh                      # 1. 完整路径
export PATH=$PATH:/opt/myapp             # 2. 临时（只对本窗口有效）
echo 'export PATH=$PATH:/opt/myapp' >> ~/.bashrc && source ~/.bashrc   # 3. 永久
echo 'alias ll="ls -lh"' >> ~/.bashrc    # 顺手加个别名
```

`~/.bashrc` 每次开新终端都会执行一遍，所以 PATH、别名、提示符都写这里；改完 `source ~/.bashrc` 立即生效。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.13 第一个 Bash 脚本（自动化之门）

```bash
#!/bin/bash
# 这是注释，井号开头的行不会被执行
echo "脚本开始运行"
echo "当前用户: $USER"
echo "当前时间: $(date)"
```

```bash
chmod +x hello.sh && ./hello.sh
```

三个知识点：`#!/bin/bash`（shebang，脚本第一行必须有）；`#` 注释；`$(命令)` 把命令输出嵌进来。

三种结构：

```bash
NAME="小明"; echo "你好，$NAME"

if [ -f /etc/passwd ]; then      # 中括号内侧必须有空格
    echo "文件存在"
else
    echo "文件不存在"
fi                                # fi = if 倒过来写

for i in 1 2 3 4 5; do
    echo "第 $i 次"
done
for f in ~/lab/lesson1/*.txt; do echo "文件: $f"; done
```

实战脚本（一键备份，源文件原样）：

```bash
#!/bin/bash
BACKUP_DIR="/tmp"
NAME="lab-backup-$(date +%Y%m%d).tar.gz"
echo "开始备份..."
tar -czf "$BACKUP_DIR/$NAME" ~/lab
echo "备份完成: $BACKUP_DIR/$NAME"
ls -lh "$BACKUP_DIR/$NAME"
```

源文件特别提示：世界赛 Module A 评分点里就有一条"检查备份脚本正确"——这个脚本形态与比赛要求同构。

四个典型报错：`Syntax error`（if 缺 fi / for 缺 done / 中括号空格）；变量输出空（赋值等号后有空格或漏 `$`）；中文乱码（文件非 UTF-8，`file 脚本名` 检查）；`$'\r': command not found`（Windows 换行符，`sudo apt install dos2unix && dos2unix 脚本名`）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.14 打包压缩：tar 两个动作走天下

```bash
tar -czvf backup.tar.gz ~/lab          # c=create z=gzip f=文件名 v=显示过程
tar -xzvf backup.tar.gz                # x=extract 解包
tar -xzvf backup.tar.gz -C /tmp/       # 解到指定目录
tar -tzvf backup.tar.gz                # 只看包里有什么（t=list）
```

口诀：压缩 `-czvf`，解压 `-xzvf`（c 变 x，其余不变）。其他格式：`.zip`（zip/unzip）、`.tar`（只打包）、`.gz`（单文件）、`.7z/.rar`（服务器少见）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.15 SSH 与文件互传

```bash
sudo apt install -y openssh-server
sudo systemctl enable --now ssh
ssh 用户名@服务器地址          # 首次连接输 yes 记录指纹
exit                          # 退出远程

ssh-keygen -t ed25519         # 生成密钥对（一路回车）
ssh-copy-id root@47.103.xx.xx # 公钥装到服务器
ssh root@47.103.xx.xx         # 验证免密

scp 本地文件 root@服务器:/目标路径/    # 上传
scp root@服务器:/远程文件 ./           # 下载
scp -r 本地文件夹 root@服务器:/目标/   # 传目录
```

原理：私钥自己留着（`~/.ssh/id_ed25519`，无 .pub 后缀）**永不外传**；公钥放服务器当锁。私钥=身份证，谁拿到谁就是你。

源文件提示：世界赛还有更高级的 SSH 证书认证（CA 签发用户证书，Module A 评分点 **A11**），进阶篇再练。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md

## 1.16 磁盘、挂载与 fstab

```bash
df -h                  # 每块盘用了多少，Use% 到 100% 是服务器最常见事故之一
du -sh ~/lab           # 某目录总大小
du -sh /var/log/*      # 谁在吃磁盘
lsblk                  # 有哪些块设备
sudo mount /dev/sdb1 /mnt     # 挂载（Linux 没有盘符，挂到目录上）
df -h | grep mnt              # 验证
sudo umount /mnt              # 卸载
cat /etc/fstab                # 开机自动挂载表：设备→挂载点→类型→选项
```

**改错 fstab 会导致系统开不了机**——源文件明确要求"今天只看不碰"。但这是考点：世界赛 Module A 评分点 **A10-01** 检查 fstab 配置（配合 A10 的备份脚本）。

> 来源：docs/tutorial/01-Linux零基础-保姆级.md、docs/knowledge/01-基础-Linux与操作系统.md

## 1.17 系统知识地图（knowledge 分册的"应有全景"）

`docs/knowledge/01-基础-Linux与操作系统.md` 给的是"一个合格 Linux 工程师应该会什么"的清单，本册按它校对覆盖度：

- **文件与文本**：ls/cd/cp/mv/rm/find/stat/ln；cat/less/head/tail/grep/sed/awk/cut/sort/uniq/wc/diff/patch；tar/gzip/xz/zip/unzip
- **权限与账号**：chmod/chown/chgrp/umask + SUID/SGID/Sticky；useradd/usermod/userdel/groupadd/passwd；/etc/passwd、/etc/shadow、/etc/group
- **进程与服务**：ps/top/htop/kill/pkill/nice/renice/jobs/bg/fg/nohup；systemd 与 journalctl、rsyslog/journald/logrotate、cron/systemd timer/at
- **启动链**：BIOS/UEFI → GRUB → systemd → target
- **存储**：ext4/xfs/btrfs、LVM（PV/VG/LV）、RAID、fstab、quota、setfacl/getfacl
- **开发工具链**：gcc/make/cmake、LD_LIBRARY_PATH/ldd/strace
- **性能与网络诊断**：vmstat/iostat/sar/free/top/iotop；ss -tlnp/tcpdump/mtr/nslookup
- **超前内容**：perf/eBPF、namespace/cgroup、SELinux/AppArmor/auditd/CIS、sysctl（net.core.somaxconn、tcp_tw_reuse）
- **竞赛对应**：世界赛 Module A 共 52 个评分点，其中 A10（fstab + 备份脚本）、A11（SSH 证书）、A15（Ansible）与本册强相关

> 来源：docs/knowledge/01-基础-Linux与操作系统.md

---


# 第 2 章 网络、DNS、HTTPS 与负载均衡

本章把"两台机器怎么通、域名怎么变 IP、浏览器怎么确认你是你、流量怎么分到多台"四件事讲透。这是云计算赛项 Module A 的核心区（A04 双栈 DNS、A06 SNAT、A07 WireGuard、A12 反向代理/HTTPS/VIP）。

## 2.1 网络最小模型（先把比喻换成概念）

源文件用"快递"比喻把一组概念串起来：

| 概念 | 快递比喻 | 真实含义 |
|------|---------|---------|
| IP 地址 | 收件地址 | 主机在网络中的编号 |
| 端口 | 门牌号/窗口 | 同一台机器上不同服务的编号 |
| 物理介质 | 公路 | 网线、光纤、无线 |
| 协议 | 快递公司规则 | TCP/UDP/HTTP 等约定 |
| 分包 | 拆成多个包裹 | 大文件切成多个数据包 |
| TCP | 挂号信（要签收） | 可靠、有序、有重传 |
| UDP | 平信（不签收） | 快、不保证送达（DNS/视频） |

必须记住的地址常识：

- 私有地址：`192.168.0.0/16`、`10.0.0.0/8`、`172.16.0.0/12`（内网用，公网不路由）
- `127.0.0.1` = 本机回环；`0.0.0.0` = "本机所有网卡"（服务监听写它表示对外全开）
- 掩码 `/24` = `255.255.255.0`，可用主机 **254** 个（256 − 网络地址 − 广播地址）；`/16`、`/8` 同理放大

端口表（源文件"著名端口"清单）：

| 端口 | 服务 | 端口 | 服务 |
|------|------|------|------|
| 22 | SSH | 143 / 993 | IMAP / IMAPS |
| 80 | HTTP | 3306 | MySQL |
| 443 | HTTPS | 6379 | Redis |
| 53 | DNS | 8080 | 常见备用 HTTP |
| 25 / 465 / 587 | SMTP / SMTPS / 提交 | 112 | VRRP（Keepalived） |

> 来源：docs/tutorial/02-网络零基础-保姆级.md

## 2.2 查看与配置网络

```bash
ip addr                 # 看本机地址（找 inet 那行）
hostname -I             # 快速看本机 IP
curl ifconfig.me        # 看自己的公网出口 IP
ip route                # 看路由表，重点看 default via <网关>
ss -tlnp                # ★ 看谁在监听哪些端口（LISTEN / 0.0.0.0:22）
cat /etc/resolv.conf    # 看 DNS 服务器（Ubuntu 桌面常见 nameserver 127.0.0.53）
```

NAT 的作用（"门卫"比喻）：内网多台机器共用一个公网 IP 出去，回来时按端口映射找回各自的连接。SNAT 改源地址（内网上网）、DNAT 改目的地址（端口发布），MASQUERADE 是"自动取出口网卡地址"的 SNAT。

> 来源：docs/tutorial/02-网络零基础-保姆级.md、docs/knowledge/02-网络工程.md

## 2.3 排障四层法（网络问题的固定顺序）

源文件给的顺序，**不要跳步**：

1. **物理/网卡层**：`ip addr` 有没有 IP、网线/虚拟机网络模式对不对
2. **IP/网关层**：`ping -c 4 <网关>`
3. **DNS 层**：`ping 8.8.8.8`（通）但 `ping 域名` 不通 → 100% 是 DNS
4. **目标服务/防火墙层**：`curl -I`、`ss -tlnp`、`traceroute`、`tcpdump`

判断口诀（源文件原话）：网关不通 = 本地问题；网关通但 `8.8.8.8` 不通 = 出口/路由问题；`8.8.8.8` 通但域名不通 = DNS 问题。

常用工具：

```bash
ping -c 4 8.8.8.8
traceroute 目标域名
curl -I http://站点          # 只看响应头 + 状态码
curl -v http://站点          # 排障圣经：握手、请求头、响应全看见
tcpdump -i any port 80 -c 5  # 抓 5 个包
dig 域名 / nslookup 域名 8.8.8.8
```

HTTP 状态码速查：200 成功、301/302 跳转、403 无权限、404 找不到、500 服务端错误、502 网关后面的后端挂了、503 服务不可用。

> 来源：docs/tutorial/02-网络零基础-保姆级.md、docs/tutorial/07-故障排查专题-保姆级.md

## 2.4 防火墙：ufw / firewalld / iptables

```bash
# Ubuntu（ufw）
sudo apt install ufw
sudo ufw status
sudo ufw allow 22
sudo ufw allow 80,443/tcp
sudo ufw enable
sudo ufw status numbered
sudo ufw delete 3                 # 按编号删规则

# RHEL（firewalld）
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --reload
firewall-cmd --query-service=http

# 通用排查
sudo iptables -L -n -v
sudo nft list ruleset
```

**血教训（源文件原文）**：云上先放行 22 再 `ufw enable`，否则把自己锁在外面。云平台安全组 + 服务器本机防火墙是"两道门"，部署后访问不了，**90% 是漏了一道**。虚拟机 VMware NAT 模式下宿主机访问不了服务 → 改桥接。

> 来源：docs/tutorial/02-网络零基础-保姆级.md

## 2.5 DNS：递归 vs 权威、区域文件、主从

两种角色：**递归服务器**（替客户端一路问到答案，如 8.8.8.8、运营商 DNS）；**权威服务器**（保管某个区域的记录，是答案的最终来源，如我们自建的 BIND）。

记录类型（必须全认）：

| 类型 | 作用 | 例子 |
|------|------|------|
| A | 域名→IPv4 | `www IN A 192.168.1.20` |
| AAAA | 域名→IPv6 | `www IN AAAA 2001:db8::20` |
| CNAME | 别名 | `blog IN CNAME www` |
| MX | 邮件服务器 | `@ IN MX 10 mail` |
| TXT | 文本（SPF/验证） | `@ IN TXT "v=spf1 mx -all"` |
| NS | 本区权威服务器 | `@ IN NS ns1` |
| PTR | 反向解析 IP→域名 | `20 IN PTR www.mycompany.local` |
| SOA | 区起始授权（含序列号） | 见下 |

安装与主配置：

```bash
sudo apt install -y bind9 bind9utils dnsutils
```

`/etc/bind/named.conf.local`：

```conf
zone "mycompany.local" {
    type master;
    file "/etc/bind/zones/db.mycompany";
};
zone "1.168.192.in-addr.arpa" {      // 反向区：网络号倒着写
    type master;
    file "/etc/bind/zones/db.192.168.1";
};
```

正向区文件骨架：

```conf
$TTL 604800
@   IN  SOA ns1.mycompany.local. admin.mycompany.local. (
        2026091601 ; Serial  ← 改记录必须 +1
        604800     ; Refresh
        86400      ; Retry
        2419200    ; Expire
        604800 )   ; Negative Cache TTL
@   IN  NS   ns1.mycompany.local.
ns1 IN  A    192.168.1.10
@   IN  A    192.168.1.10
www IN  A    192.168.1.20
mail IN A    192.168.1.20
blog IN CNAME www
@   IN  MX  10 mail.mycompany.local.
```

**三个必记坑（源文件原话）**：

1. 只有带点的才是完整域名——写 `ns1` 会被自动补成 `ns1.mycompany.local.mycompany.local`；
2. `@` 代表区域名本身；
3. 改完记录序列号（Serial）必须 +1，否则从服务器不更新。

验证与主从：

```bash
sudo named-checkconf
sudo named-checkzone mycompany.local /etc/bind/zones/db.mycompany
sudo systemctl restart bind9
dig @127.0.0.1 www.mycompany.local
dig -x 192.168.1.20 @127.0.0.1        # 反向解析
dig MX mycompany.local
dig +trace www.baidu.com              # 从根开始追
```

主从复制：主区加 `allow-transfer { 192.168.1.11; };`；从区 `type slave;`、`masters { 192.168.1.10; };`、`file "/var/cache/bind/db.mycompany.slave";`。

dig 输出判读：`aa` 标志 = 权威回答；`NOERROR` 成功；`NXDOMAIN` 域名不存在；`SERVFAIL` 服务器故障（多为配置/转发问题）。TTL 缓存会导致"改了不生效"，等 TTL 过期或清缓存。

双栈与竞赛：`docs/knowledge/02-网络工程.md` 明确 A04 要求 IPv4/IPv6 双栈（GUA/ULA/LL 地址、SLAAC/NDP）并含**双栈反向区（A04-05）**，A16 有 UDP/53、TCP/80、443 端口转发要求。

> 来源：docs/tutorial/05-DNS实战-保姆级.md、docs/knowledge/02-网络工程.md

## 2.6 HTTPS 与证书：从加密原理到自己当 CA

三种东西要分清：**对称加密**（一把钥匙，快）、**非对称加密**（公私钥，慢但能证明身份）、**证书**（CA 用私钥给你的公钥签名，证明"这个公钥确实属于这个域名"）。浏览器信任的是 CA 链，不是你的自签名证书。

自建 CA 全流程（源文件原样，可直接抄）：

```bash
mkdir -p ~/ca && cd ~/ca
# 1. 根 CA 私钥 + 自签根证书（10 年）
openssl genrsa -out root-ca.key 2048
openssl req -x509 -new -nodes -key root-ca.key -sha256 -days 3650 \
  -out root-ca.crt -subj "/C=CN/ST=Beijing/O=MyCompany/CN=MyCompany Root CA"
openssl x509 -in root-ca.crt -noout -text | head -30

# 2. 服务私钥 + CSR
openssl genrsa -out mycompany.key 2048
openssl req -new -key mycompany.key -out mycompany.csr \
  -subj "/C=CN/O=MyCompany/CN=mycompany.local"
```

SAN 配置 `san.cnf`（现代浏览器只看 SAN，不看 CN）：

```ini
[req]
distinguished_name = dn
req_extensions = v3_req
[dn]
[v3_req]
subjectAltName = @alt_names
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
[alt_names]
DNS.1 = mycompany.local
DNS.2 = www.mycompany.local
IP.1  = 127.0.0.1
```

```bash
openssl req -new -key mycompany.key -out mycompany.csr -config san.cnf
openssl x509 -req -in mycompany.csr -CA root-ca.crt -CAkey root-ca.key \
  -CAcreateserial -out mycompany.crt -days 365 -sha256 \
  -extfile san.cnf -extensions v3_req
openssl verify -CAfile root-ca.crt mycompany.crt        # 必须输出 OK
openssl x509 -in mycompany.crt -noout -subject -issuer -dates
```

Nginx 侧（HTTPS + 强制跳转）：

```nginx
server {
    listen 80;
    server_name mycompany.local;
    return 301 https://$host$request_uri;      # HTTP 全跳 HTTPS
}
server {
    listen 443 ssl;
    server_name mycompany.local;
    ssl_certificate     /etc/nginx/ssl/mycompany.crt;
    ssl_certificate_key /etc/nginx/ssl/mycompany.key;
    root /var/www/mycompany;
}
```

```bash
sudo mkdir -p /etc/nginx/ssl && sudo cp mycompany.* /etc/nginx/ssl/
sudo chmod 600 /etc/nginx/ssl/mycompany.key     # 私钥必须 600
sudo nginx -t && sudo systemctl reload nginx
curl -k https://localhost                        # -k 跳过校验先验证能通
```

让系统信任自建 CA（否则 `curl` 报证书错误）：

```bash
sudo cp root-ca.crt /usr/local/share/ca-certificates/
sudo update-ca-certificates
curl https://mycompany.local          # 不再报错
curl --cacert root-ca.crt https://mycompany.local   # 或指定 CA
```

公网真证书（Let's Encrypt，90 天有效期）：

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d example.com -d www.example.com
sudo certbot renew --dry-run          # 演练续期
systemctl list-timers | grep certbot  # 看自动续期定时器
```

排障表（源文件 5 条）：

| 浏览器报错 | 根因 | 处置 |
|-----------|------|------|
| `ERR_CERT_COMMON_NAME_INVALID` | 证书里的名字和访问的域名不一致 | 补 SAN，重签 |
| `ERR_CERT_AUTHORITY_INVALID` | 签发它的 CA 不被信任 | 装根证书，或换公网 CA |
| 证书已过期 | 超过 notAfter | 重签/续期 |
| `SSL_ERROR_RX_RECORD_TOO_LONG` | 用 https 访问了 http 端口 | 改协议/改端口 |
| `ERR_SSL_PROTOCOL_ERROR` | 协议版本/加密套件不匹配 | 查 ssl_protocols |

命令行验证证书（排障必背）：

```bash
echo | openssl s_client -connect mycompany.local:443 -servername mycompany.local 2>/dev/null \
  | openssl x509 -noout -subject -dates
```

> 来源：docs/tutorial/04-HTTPS与证书-保姆级.md、docs/tutorial/07-故障排查专题-保姆级.md

## 2.7 负载均衡与高可用：HAProxy + Keepalived

两个概念先分清：**负载均衡**解决"一台扛不住"（多台分流）；**高可用**解决"调度员自己挂了"（主备接管）。组合拳 = HAProxy（调度）+ Keepalived（VIP 漂移）。

演练环境（源文件给的地址规划）：

| 角色 | 主机名 | IP | 装什么 |
|------|--------|-----|--------|
| Web 1 | web1 | 192.168.1.21 | Nginx |
| Web 2 | web2 | 192.168.1.22 | Nginx |
| 调度员 | lb1 | 192.168.1.30 | HAProxy |
| 备用调度员 | lb2 | 192.168.1.31 | HAProxy + Keepalived |
| 浮动 IP | — | 192.168.1.100 | VIP |

两台 Web 先做区分：

```bash
echo "我是 web1" | sudo tee /var/www/html/index.html    # web1 上
echo "我是 web2" | sudo tee /var/www/html/index.html    # web2 上
```

`tee` 技巧：`sudo echo x > file` 不生效（重定向由 shell 执行，shell 没有 sudo 权限），必须 `echo x | sudo tee file`。面试常问。

HAProxy 配置（万能模板）：

```haproxy
global
    log /dev/log local0
    maxconn 2000

defaults
    log     global
    mode    http
    timeout connect 5s
    timeout client  30s
    timeout server  30s

frontend stats
    bind *:8404
    stats enable
    stats uri /stats
    stats refresh 5s

frontend web_front
    bind *:80
    default_backend web_servers

backend web_servers
    balance roundrobin
    server web1 192.168.1.21:80 check
    server web2 192.168.1.22:80 check
```

要点：`frontend` = 从哪来，`backend` = 到哪去，`balance roundrobin` 轮询（还有 `leastconn`、`source`），`check` = 健康检查（挂了自动剔除、恢复自动加回）。

验证：

```bash
sudo haproxy -c -f /etc/haproxy/haproxy.cfg     # 语法检查（等同 nginx -t）
sudo systemctl restart haproxy
for i in 1 2 3 4 5 6; do curl -s http://192.168.1.30; done   # 应交替出现 web1/web2
sudo systemctl stop nginx      # 在 web2 上停掉
for i in 1 2 3 4 5 6; do curl -s http://192.168.1.30; done   # 全部变成 web1（自动剔除）
```

统计面板：`http://192.168.1.30:8404/stats`（连接数、健康状态、流量）。

Keepalived 做 VIP 漂移（VRRP 组播心跳）：

```conf
vrrp_instance VI_1 {
    state MASTER              # 备机写 BACKUP
    interface ens33           # ★ 用 ip addr 查真实网卡名（ens33/eth0/ens160）
    virtual_router_id 51      # 主备必须一致
    priority 100              # 主 100 > 备 90
    advert_int 1              # 每秒喊话
    virtual_ipaddress {
        192.168.1.100         # VIP
    }
}
```

```bash
sudo systemctl restart keepalived
ip addr | grep 192.168.1.100      # 主上能看到 VIP
sudo systemctl stop keepalived    # 主"猝死"
ip addr | grep 192.168.1.100      # 备机上出现了 VIP
curl http://192.168.1.100         # 业务无感知
```

排错 5 坑：HAProxy 起不来 → `haproxy -c -f`；VIP 不通 → 网卡名错/ `virtual_router_id` 不一致 / 防火墙拦了 **VRRP 112**；流量全给一台 → 另一台 `check` 失败被踢；VIP 乱跳 → 两台 priority 相同；改配置必须 `restart`（新版支持 `-sf` 平滑）。

进阶：`option httpchk GET /health` 专用健康页；HTTPS 前端 `bind *:443 ssl crt /path/证书+私钥合并.pem`。

真题对应：世界赛 Module A **A12**——反向代理监听 80/443、真实负载均衡验证、header 注入、HTTPS 跳转、证书正确、**VIP 响应**，本章全覆盖；Module B 是 Windows 版 NLB；韩国赛/葡萄牙赛是云上 NLB/ALB + 多 AZ。

> 来源：docs/tutorial/06-负载均衡与高可用-保姆级.md、docs/knowledge/02-网络工程.md

---

# 第 3 章 企业服务全栈（Web / 数据库 / 邮件 / 文件 / 目录 / PKI）

竞赛和企业环境里的"服务"不是单个软件，而是一组互相咬合的组件。本章按"对外提供什么"排序：先 Web 与后端，再数据库，再邮件，最后目录与文件共享。

## 3.1 一台服务器的真实形态

源文件的架构图（这是所有互联网系统的骨架）：

```
用户浏览器 ──80/443──▶ Nginx（前台接待）
                          │ 静态文件自己给；动态请求转给后端
                          ▼
                       你的程序（Python/Go/Java）
                          │ 需要存数据时
                          ▼
                       MySQL/PostgreSQL（仓库）
```

> 来源：docs/tutorial/03-服务器实战-保姆级.md

## 3.2 Nginx：从"会开"到"会配"

配置大本营（Debian/Ubuntu 布局）：

| 路径 | 作用 |
|------|------|
| `/etc/nginx/nginx.conf` | 主配置（一般不直接改） |
| `/etc/nginx/sites-available/` | 可用站点（"仓库"） |
| `/etc/nginx/sites-enabled/` | 已启用站点（"货架"，软链接） |
| `/var/www/html/` | 默认站点目录 |
| `/var/log/nginx/` | access.log / error.log |

设计妙处：写好的站点先放 available，上线就在 enabled 建软链接；**下线一个网站 = 删软链接，配置文件不丢**。

完整站点配置：

```bash
sudo mkdir -p /var/www/mycompany
sudo nano /var/www/mycompany/index.html     # 写首页
sudo nano /etc/nginx/sites-available/mycompany.conf
```

```nginx
server {
    listen 80;
    server_name mycompany.local;
    root /var/www/mycompany;
    index index.html;

    location / {
        try_files $uri $uri/ =404;      # 先找文件→再找同名目录→都没有就 404
    }

    access_log /var/log/nginx/mycompany.access.log;
    error_log  /var/log/nginx/mycompany.error.log;
}
```

```bash
sudo ln -s /etc/nginx/sites-available/mycompany.conf /etc/nginx/sites-enabled/
sudo nginx -t                    # ① 语法检查（必须养成习惯）
sudo systemctl reload nginx      # ② reload 比 restart 平滑，不断已有连接
curl -H "Host: mycompany.local" http://localhost    # ③ 本机模拟域名访问
```

浏览器真访问：改 hosts（Windows `C:\Windows\System32\drivers\etc\hosts`，管理员权限编辑）加一行 `服务器IP mycompany.local`。

**这就是虚拟主机**：同一台机器、同一个 80 端口，按域名返回不同网站——全世界几十万网站共用服务器的原理。

日志是排障第一现场：

```bash
sudo tail -f /var/log/nginx/mycompany.access.log
# 127.0.0.1 - - [16/Sep/2026:11:00:01 +0800] "GET / HTTP/1.1" 200 615 "-" "curl/7.81.0"
#   谁访问 → 时间 → 请求 → 状态码 → 字节数
sudo tail -f /var/log/nginx/mycompany.error.log
```

Nginx 高频 5 坑：

| 现象 | 原因 | 处置 |
|------|------|------|
| `[emerg] unknown directive` | 配置拼写错/少分号 | `nginx -t` 会指到行号 |
| 访问到 Welcome to nginx | server_name 没匹配 | 查域名拼写、hosts、是否 reload |
| 改完不生效 | 忘了 reload | "改配置→nginx -t→reload→验证"肌肉记忆 |
| 403 Forbidden | 文件读权限不对/无 index.html | 查权限、补首页 |
| 404 Not Found | `root` 路径里真没这个文件 | `ls` 去看 |

> 来源：docs/tutorial/03-服务器实战-保姆级.md

## 3.3 部署后端服务 + systemd 托管 + 反向代理

先用 Python 标准库写个最小 API（`~/apps/memo.py`，监听 `0.0.0.0:8000`，把内容追加写入 `memo.txt`，支持 `?action=add&text=...` 与 `?action=list`），跑起来：

```bash
python3 memo.py &                                   # & 扔到后台
curl "http://localhost:8000/?action=add&text=今天学会了nginx"
curl "http://localhost:8000/?action=list"
```

业余做法（关窗口就死）升级为正规服务：

```ini
# /etc/systemd/system/memo.service
[Unit]
Description=Memo API Service
After=network.target

[Service]
User=student
WorkingDirectory=/home/student/apps
ExecStart=/usr/bin/python3 /home/student/apps/memo.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload      # 改 unit 文件后必做
sudo systemctl start memo
sudo systemctl status memo        # active (running)
sudo systemctl enable memo        # 开机自启
```

这个模板通用于所有服务：`[Unit]` 说明与依赖、`[Service]` 怎么跑（`Restart=always` 崩了自动重启）、`[Install]` 开机自启的固定写法。

反向代理（比赛高频，A12 的起点）：

```nginx
location /memo/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

```bash
sudo nginx -t && sudo systemctl reload nginx
curl -H "Host: mycompany.local" "http://localhost/memo/?action=list"
```

意义：外部 80/443 进 → Nginx 转发 → 内部各种服务。世界赛 A12（HAProxy 反向代理与负载均衡）、韩国赛 Ingress/ALB，本质都是这件事的变体。

> 来源：docs/tutorial/03-服务器实战-保姆级.md

## 3.4 MySQL：建库建表与最小权限

```bash
sudo apt install -y mysql-server
sudo systemctl status mysql
sudo mysql                      # 管理员进入（提示符变 mysql>，exit 退出）
```

```sql
CREATE DATABASE company CHARACTER SET utf8mb4;
USE company;
CREATE TABLE employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    dept VARCHAR(50),
    salary INT
);
INSERT INTO employees (name, dept, salary) VALUES
('张三','技术部',15000),('李四','市场部',12000),('王五','技术部',18000);
SELECT * FROM employees;
SELECT name, salary FROM employees WHERE dept = '技术部';
SELECT dept, AVG(salary) FROM employees GROUP BY dept;   -- 分组算平均，比赛常见
```

应用专用低权限账号（**绝不用 root 连库**）：

```sql
CREATE USER 'memo_user'@'localhost' IDENTIFIED BY 'Memo123!';
GRANT SELECT, INSERT, UPDATE, DELETE ON company.* TO 'memo_user'@'localhost';
FLUSH PRIVILEGES;
```

验证：用 `memo_user` 登录能查，但 `DROP DATABASE company` 应被拒绝——"看到权限不足那一刻，你就理解了权限管理的意义"。

备份与恢复（评分点、实务必备）：

```bash
mysqldump -u root company > ~/apps/company-$(date +%Y%m%d).sql
mysql -u root -e "CREATE DATABASE company2"
mysql -u root company2 < ~/apps/company-20261102.sql
mysql -u root -e "SELECT COUNT(*) FROM company2.employees"    # 应仍是 3 条
```

> 来源：docs/tutorial/03-服务器实战-保姆级.md

## 3.5 企业服务七件套（竞赛视角的全景）

`docs/knowledge/03-企业服务全栈.md` 把企业环境要搭的服务列成清单，本册按它校对：

| 服务 | 关键要求 | 评分点 |
|------|---------|--------|
| **Web（Nginx/Apache/IIS）** | HTTPS 访问无证书错误；虚拟主机；反向代理 | Module A 多处 |
| **PKI（Root CA + 子 CA）** | 根 CA 离线，子 CA `services.pem` 按服务签发 web/mail 证书；`openssl verify` 通过；X.509/CSR/CRL/OCSP | **A02** |
| **LDAP（OpenLDAP）** | DIT 树、schema（core/cosine/nis）、DN 与 RDN、`slapd`、LDIF、`ldapadd/ldapmodify/ldapsearch`、`ou=Employees` 结构；nslcd/sssd + PAM 接入登录 | **A01** |
| **Samba 文件共享** | 公共匿名只读 + 认证可写两种共享；smbclient 验证 | **A03** |
| **邮件（Postfix + Dovecot）** | Postfix 队列/别名；Dovecot IMAP/POP3 + STARTTLS（查 **143** 端口 STARTTLS）；swaks/sendmail 发信验证；SPF/DKIM/DMARC | **A09**、**A16-03** |
| **目录/文件（AD DS + DFS）** | 域/林/OU/AGDLP、Fine-Grained Password Policy（HR 组）、PowerShell 批量建用户、子域 `lyon.paris.local`、REMOTE 安全组；DFS `\\paris.local\CSDrive\Common\|MKT\|SALES\|HR\|TECH`、Quota、可执行文件限制、DFSR | Module B |
| **高可用（HAProxy + Keepalived）** | 见第 2.7 节 | **A12** |

AD 侧还有一整套 GPO 全家桶：登录横幅、GPP Environment、禁本地管理员、NoLMHash、GPP 计划任务、禁 cmd/powershell/Run、登录脚本；以及 RRAS/DHCP Relay、NPS、RemoteApp。Windows 侧内容属另一分册，本册只保留与 Linux 交叉的部分（Samba 加入域、Linux 用 LDAP/Kerberos 认证）。

> 来源：docs/knowledge/03-企业服务全栈.md

## 3.6 邮件服务的最小可用链路（Linux 侧）

```bash
sudo apt install -y postfix dovecot-imapd dovecot-pop3d
sudo systemctl status postfix dovecot
# 发信测试
sudo apt install -y swaks
swaks --to user@example.com --server 127.0.0.1 --auth LOGIN --auth-user u --auth-password p
# 收信端口验证（A16-03 考的就是这条）
openssl s_client -connect mail.example.com:143 -starttls imap
```

三件套关系：Postfix 负责 SMTP 投递（25/465/587），Dovecot 负责 IMAP/POP3 取信（143/993/110/995），证书来自第 2.6 节的 PKI。反垃圾三件套 SPF（TXT 记录）、DKIM（签名）、DMARC（策略）缺一不可。

> 来源：docs/knowledge/03-企业服务全栈.md（源文件对 Postfix/Dovecot 只给到配置要点与端口验证，具体配置文件未展开）

---


# 第 4 章 Shell 脚本与自动化

> 手工做一次是本事，写脚本做一百次是工程。本章从语法讲到"装一百台机器"的流水线。

## 4.1 语法核心（够用且必须准）

```bash
#!/bin/bash
TODAY=$(date +%F)                    # 命令替换：把命令输出变成值
echo "今天是 $TODAY"
echo $(( 3 + 5 * 2 ))                # 算术展开 = 13（先乘后加）
```

字符串处理四件套（处理文件名/路径高频）：

```bash
f=/var/log/nginx/access.log
echo ${f%.log}      # 去最短后缀 → /var/log/nginx/access
echo ${f##*/}       # 去最长前缀 → access.log（等价 basename）
echo ${f:0:6}       # 取前 6 个字符 → /var/l
echo ${#f}          # 长度
```

退出码：`echo $?` —— **0 表示成功，非 0 表示失败**，这是所有自动化判断的基础。

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md

## 4.2 流程控制与函数

```bash
# 函数：local 变量、return 0/1
log() { echo "[$(date '+%F %T')] $*"; }
check_service() {
    local svc=$1
    if systemctl is-active --quiet "$svc"; then
        log "OK   $svc"; return 0
    else
        log "FAIL $svc"; return 1
    fi
}

# 数组
SERVICES=(nginx mysql ssh cron)
echo ${#SERVICES[@]}          # 元素个数 → 4
for s in "${SERVICES[@]}"; do check_service "$s"; done

# 两种 for
for i in {1..5}; do echo $i; done
for ((i=0; i<5; i++)); do echo $i; done

# while 读文件（最稳的逐行读法）
while IFS= read -r line; do
    echo "行: $line"
done < /etc/hosts
```

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md

## 4.3 文本三剑客：grep / sed / awk

```bash
# grep：找
grep -r "listen" /etc/nginx/          # 递归
grep -i "error" app.log               # 忽略大小写
grep -n "root" /etc/passwd            # 带行号
grep -v "^#" nginx.conf               # 反选（去掉注释）
grep -c "404" access.log              # 计数

# sed：改
sed -n '10,20p' file                  # 只打印 10-20 行
sed '/^#/d' file                      # 删注释行
sed 's/old/new/g' file                # 全局替换
sed -i.bak 's/80/8080/g' nginx.conf   # 原地改并留 .bak（生产必备）

# awk：按列处理（日志分析核心）
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -10   # Top10 来源 IP
awk '$9 == 404 {print $7}' access.log | sort | uniq -c | sort -rn    # 404 最多的路径
awk -F: '$3 >= 1000 {print $1, $3}' /etc/passwd                      # 真人账号
awk '$3 > 1000 {sum += $3} END {print "总计:", sum}' nums.txt
```

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md、docs/tutorial/01-Linux零基础-保姆级.md

## 4.4 脚本健壮性五件套（业余和专业的差别）

```bash
set -euo pipefail        # e=出错即停 u=未定义变量报错 o pipefail=管道任一环失败即失败
trap 'rm -f /tmp/tmp.$$' EXIT     # 退出时清理，无论正常还是异常
echo "错误信息" >&2               # 错误走 stderr
if ! mysqldump -u root db > /tmp/db.sql; then echo "备份失败" >&2; exit 1; fi
bash -n script.sh        # 语法检查（不执行）
bash -x script.sh        # 逐行跟踪（调试神器）
```

反面教材：不写 `set -e` 的脚本在 `cd` 失败后继续 `rm -rf`，一次事故就够记一辈子。

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md

## 4.5 参数解析（getopts）

```bash
while getopts "e:v:h" opt; do
    case $opt in
        e) ENV=$OPTARG ;;
        v) VERBOSE=1 ;;
        h) echo "用法: $0 -e 环境 -v"; exit 0 ;;
        *) exit 1 ;;
    esac
done
echo "环境=$ENV 详细=$VERBOSE"
```

配套的"缺参保护"：`${1:?用法: $0 <目标>}` —— 不传参直接报错退出，不往下跑。

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md

## 4.6 三个可直接抄的实战脚本

**① 每日巡检**

```bash
#!/bin/bash
set -uo pipefail
echo "===== 系统巡检 $(date '+%F %T') ====="
echo "负载: $(uptime | awk -F'load average:' '{print $2}')"
free -h | awk '/Mem:/ {print "内存: 已用", $3, "/", $2}'
df -h / | awk 'NR==2 {print "根分区: 已用", $5, " 剩余", $4}'
journalctl -p err --since "1 hour ago" --no-pager | tail -20 || true
```

**② 批量备份 + 自动清理**

```bash
#!/bin/bash
set -euo pipefail
SRC=/var/www
DEST=/backup
KEEP_DAYS=7
tar -czf "$DEST/www-$(date +%F).tar.gz" "$SRC"
find "$DEST" -name "www-*.tar.gz" -mtime +$KEEP_DAYS -print -delete
echo "备份完成，保留最近 $KEEP_DAYS 天"
```

**③ 一键部署站点**

```bash
#!/bin/bash
set -euo pipefail
DOMAIN=${1:?用法: $0 <域名>}
cat <<EOF | sudo tee /etc/nginx/sites-available/$DOMAIN.conf > /dev/null
server {
    listen 80;
    server_name $DOMAIN;
    root /var/www/$DOMAIN;
    index index.html;
}
EOF
sudo mkdir -p /var/www/$DOMAIN
sudo ln -sf /etc/nginx/sites-available/$DOMAIN.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
echo "部署完成: http://$DOMAIN"
```

注意最后一步的固定套路：**改配置 → 语法检查 → reload → 打印结果**，任何自动化里都不能省 `nginx -t`。

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md

## 4.7 定时任务：cron 与 systemd timer

```bash
crontab -e      # 编辑当前用户任务
crontab -l      # 列出
crontab -l -u root   # 看 root 的（评分脚本就这么查）
```

五字段格式：`分 时 日 月 周 命令`

| 写法 | 含义 |
|------|------|
| `30 2 * * *` | 每天 02:30 |
| `0 * * * *` | 每小时整点 |
| `*/5 * * * *` | 每 5 分钟 |
| `0 9 * * 1-5` | 工作日 09:00 |

**四条铁律**：① 命令写绝对路径（cron 的 PATH 很短）；② 输出重定向 `>> backup.log 2>&1` 留执行记录；③ 脚本里再写一层日志；④ 改完 `crontab -l` 复核。

清理老备份：`find /backup -name "*.tar.gz" -mtime +7 -delete`。

systemd timer 是 cron 的现代替代（有日志、有依赖、可 `systemctl list-timers` 统一查看）：

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Daily backup
[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true
[Install]
WantedBy=timers.target
```

> 来源：docs/tutorial/09-Shell脚本进阶-保姆级.md、docs/tutorial/03-服务器实战-保姆级.md

## 4.8 自动化哲学（比工具重要）

五条原则（源文件原文）：

1. **幂等**：跑一遍和跑十遍结果一样。
2. **可重复**：任何人、任何时间执行结果相同，无手工前提。
3. **可审计**：谁改了什么、何时、结果如何（日志 + 版本管理）。
4. **最小惊讶**：行为可预测，不要"聪明"的隐藏逻辑。
5. **失败要响**：错误必须让人知道（退出码/告警），**静默失败是原罪**。

成长路线（不要跳级）：

```
手工 → 单机脚本 → 带参数的脚本库 → 批量执行（Ansible）→ 声明式平台（GitOps 风格）
```

> 没有脚本经验的团队直接上平台 = 不会走就学跑。

> 来源：docs/room/04-部署与自动化修炼.md

## 4.9 批量装机流水线：PXE + Kickstart + Clonezilla

**为什么需要**：U 盘装 30 台要 2–3 天，PXE 装 40 台约 40 分钟。

工业级架构（一台装机服务器全包）：

```
dnsmasq（DHCP + TFTP + PXE 引导）
HTTP/NFS（镜像 + 应答文件 + 软件仓库）
引导菜单（多发行版/多角色）
  ① DHCP 响应：IP + next-server + bootfile
  ② TFTP 拉引导程序（pxelinux.0 / grubx64.efi）
  ③ 加载内核 + initrd
  ④ 读应答文件自动装（分区/账号/包/网络）
  ⑤ 首次启动脚本：注册监控、拉配置、登记资产
```

最小可用配置（tutorial/17 给的可直接抄版本）：

```bash
sudo apt install -y dnsmasq tftpd-hpa nginx
```

`/etc/dnsmasq.conf` 关键项：

```conf
interface=eth0
dhcp-range=192.168.1.200,192.168.1.250,12h
dhcp-boot=pxelinux.0,pxeserver,192.168.1.5
enable-tftp
tftp-root=/srv/tftp
dhcp-option=66,192.168.1.5      # TFTP 服务器
dhcp-option=67,pxelinux.0       # 引导文件名
```

两条引导链（必须分清）：

| 环境 | 引导文件 | 坑 |
|------|---------|-----|
| Legacy BIOS | `pxelinux.0` + `ldlinux.c32` | 老机器 |
| UEFI | `grubx64.efi` / `shimx64.efi` + grub.cfg | **新采购全是 UEFI**；`dhcp-boot` 指 `.efi` 或用 `dhcp-match` 按架构分流；Secure Boot 需签名 shim 或临时关闭 |

Kickstart 应答文件核心段（红帽系；Ubuntu 对应 preseed/autoinstall，Alpine 用 answerfile）：

```kickstart
#version=RHEL9
text
lang zh_CN.UTF-8
timezone Asia/Shanghai --utc
network --bootproto=dhcp --hostname=srv-template

ignoredisk --only-use=sda
clearpart --all --initlabel
part /boot --fstype=xfs --size=1024
part / --fstype=xfs --size=51200
part /data --fstype=xfs --grow --size=10240
part swap --size=8192

rootpw --iscrypted $6$.....        # 密码用哈希，绝不写明文
user --name=ops --groups=wheel

%packages
@^minimal-environment
vim, curl, chrony, zabbix-agent
%end

%post
systemctl enable chronyd
curl -s http://pxe.local/post-install.sh | sh
%end
```

**装机故障树**（卡住就逐层查，源文件原样）：

```
开机没进 PXE？        → BIOS 启动顺序没设网络启动 / 网卡 PXE ROM 被禁用
DHCP 拿到卡在 TFTP？  → dhcp-boot 文件名错或路径不对 / TFTP 没起 / 防火墙挡了 UDP 69
引导拿到卡在加载内核？→ 内核 initrd 路径错（HTTP 路径）/ UEFI 与 BIOS 引导文件不匹配
装起来但应答文件没生效？→ ks 文件 URL 错或 404 / 内核命令行没带 ks= 参数
```

克隆路线（同构批量更快）：母盘制作 → Clonezilla 存镜像 → 目标机网络启动恢复 → **脚本化改主机名/IP**。

母盘制作标准五步：干净系统最小化 → 清理临时文件/日志/历史 → **重置机器身份**（Linux 清 `/etc/machine-id`、SSH host key、网卡缓存；Windows 用 `sysprep /generalize`）→ 打快照并按 `base-ubuntu2404-v3.2-20260918.qcow2` 规范命名 → 版本管理（旧版留 N-1 份）。

分工口诀：**异构用 PXE（逐台装），同构用克隆（复制）**。

装机后"首次启动三件事"：注册资产进 CMDB → 接入监控 → 拉取配置（Ansible 接管）。

> 来源：docs/room/04-部署与自动化修炼.md、docs/tutorial/17-机房管理-保姆级.md

---

# 第 5 章 机房硬件：供电、制冷、机柜、RAID、带外与装机

## 5.1 机房全景：七子系统 + 十字口诀

| 子系统 | 比喻 | 关键指标 |
|--------|------|---------|
| 供配电 | 心脏 | 双路市电、UPS、接地 ≤1Ω |
| 制冷 | 呼吸 | 18-27°C、40-60%RH |
| 消防 | 免疫系统 | 烟感温感 + 气体灭火 |
| 安防 | 皮肤 | 门禁、视频、双门互锁 |
| 机柜布线 | 骨架 | 42U、CAT6、标签 |
| 计算存储 | 肌肉 | RAID、带外、固件 |
| 网络 | 神经 | 三网分离、VLAN |

口诀：**电、冷、火、网、柜、铁、装、维、预、账**（供电、制冷、消防、网络、机柜、硬件、装机、运维、预案、台账）。四件大事：稳定、安全、效率、成本。

> 来源：docs/tutorial/17-机房管理-保姆级.md、docs/room/02-基础设施修炼.md

## 5.2 供电：链路、UPS 容量、接地

链路：**市电（双路）→ ATS 自动切换 → UPS → PDU → 设备双电源**。

UPS 三型对比：

| 类型 | 切换时间 | 适用 |
|------|---------|------|
| 后备式 | 2–10 ms | 家用/单机 |
| 在线互动式 | 约 2–4 ms | 小型办公 |
| **双变换在线式** | **0 ms** | **机房标准**（全程逆变供电） |

容量算例（源文件原样，值得背）：

```
负载：20 台 × 350W + 2 台交换机 × 150W + 存储 800W = 8100W
× 1.3 余量 ≈ 10530W
÷ 功率因数 0.9 ≈ 11700VA  → 选 15kVA 机型
```

电池寿命 3-5 年必须更换；UPS 四类告警：市电中断、电池老化、过载、温度过高。接地电阻 **≤1Ω（A 级机房）/ ≤4Ω**；防雷 SPD 三级。用电纪律：PDU 不串接、强弱电分离、两端贴标签、禁止插线板级联、定期红外测温。

> 来源：docs/tutorial/17-机房管理-保姆级.md

## 5.3 制冷：温湿度与气流组织

- 温度 **18-27°C**、湿度 **40-60%RH**（源文件口径，多册一致）
- 经验：**温度每升 10°C，电子元件寿命减半**
- 精密空调 vs 普通空调：24×365 运行、显热比高（少除湿）、大风量小焓差、下送风、来电自启动、滤网压差告警、**N+1 冗余**
- 气流组织：冷热通道分离 + 空 U 位装盲板 + 理线不挡风
- 热点排查：手感测温/红外枪逐排扫；空调故障五步处置
- 阈值：**>32°C 认真处理，>40°C 保护性宕机**

> 来源：docs/tutorial/17-机房管理-保姆级.md

## 5.4 消防、安防与动环监控

- 探测：烟感 + 温感双探测；灭火用**气体灭火（七氟丙烷/IG541）**，**绝不用水/干粉**（会毁设备）；喷放前 30 秒倒计时**先撤人**
- 动环监控必接：温湿度、漏水绳、烟感、门禁、UPS、空调；告警通道 SNMP/短信/电话；**验收标准：故障 1 分钟内到手机**
- 物理安全五层：园区周界 → 建筑入口 → 机房门口（门禁+双门互锁+视频）→ 机柜锁 → 设备（带外网隔离/BIOS 密码/机箱锁）
- 审计三问：谁进来了（门禁+视频+登记）、谁动了设备（操作记录+视频+变更单）、谁改了配置（系统日志+堡垒机+变更台账）；门禁/视频**保存 ≥90 天**
- 等保 2.0 检查的本质是**证据**：不是"我们有门禁"，而是"这是近 3 个月的门禁记录 + 异常处理单"

> 来源：docs/tutorial/17-机房管理-保姆级.md、docs/room/06-安全与合规修炼.md

## 5.5 机柜与布线

- 标准 42U 机柜，**1U = 44.45mm**，42U ≈ 1.85 米 可用高度；宽 600mm，深 1000/1200mm；承重 500–1000kg
- **U 位从下往上数**（第 1U 在最下面）
- 上架八步：规划 U 位 → 装导轨 → 两人抬机 → 固定 → 双电源分接双 PDU → 网线/光模块 → 补盲板 → 登记台账
- 线缆：CAT5e 起步、CAT6/CAT6A 更佳，**铜缆单段 ≤100 米**；光纤不可直视端面、弯折半径 ≥30mm
- 理线：理线架 + 扎带留一指余量 + **两端贴标签**（不贴标签的线 = 未来的事故）
- 三张表：U 位表、端口表、变更记录表

> 来源：docs/tutorial/17-机房管理-保姆级.md

## 5.6 服务器硬件与 RAID

机型：塔式 / 机架 1U、2U、4U / 刀片 / 整机柜。看机要点：双路 CPU、ECC 内存与通道数、热插拔硬盘托架、RAID 卡（带缓存 + 电池/超级电容）、电源 1+1 冗余、独立带外管理口。

RAID 级别（源文件表，务必背下来）：

| 级别 | 空间利用率 | 容错 | 最少盘 |
|------|-----------|------|--------|
| RAID 0 | 100% | 0（坏一块全丢） | 2 |
| RAID 1 | 50% | 坏 1 块 | 2 |
| RAID 5 | (N-1)/N | 坏 1 块 | 3 |
| RAID 6 | (N-2)/N | 坏 2 块 | 4 |
| RAID 10 | 50% | 每组坏 1 块 | 4 |

三条铁律：**RAID ≠ 备份**；换盘必须**同规格或更大**；**重建期性能下降**，别在重建时做重活。

热插拔换盘六步：看故障灯 → 进 RAID 管理界面确认 → `smartctl -a /dev/sdX` 定位 → 拔盘 → 插新盘 → 观察 Rebuild 完成 → 记台账。

> 来源：docs/tutorial/17-机房管理-保姆级.md、docs/room/03-服务器与存储修炼.md

## 5.7 带外管理（IPMI / iDRAC / iLO）

| 厂商 | 带外口名称 |
|------|-----------|
| Dell | iDRAC |
| HPE | iLO |
| 联想 | XCC |
| 华为 | iBMC |
| 浪潮 | ISBMC |
| 通用协议 | **IPMI** |

```bash
ipmitool -H 10.0.0.11 -U admin -P '密码' power status     # 电源状态
ipmitool -H 10.0.0.11 -U admin -P '密码' power reset      # 硬重启（远程"按电源键"）
ipmitool -H 10.0.0.11 -U admin -P '密码' sdr              # 传感器（温度/风扇/电压）
ipmitool -H 10.0.0.11 -U admin -P '密码' sel list         # 硬件事件日志
ipmitool -H 10.0.0.11 -U admin -P '密码' sol activate     # 串口重定向（看启动过程）
```

安全红线：带外网必须独立管理 VLAN、**绝不暴露公网**；固件定期升级（先看说明、备份配置、约维护窗口）。

> 来源：docs/tutorial/17-机房管理-保姆级.md

## 5.8 单机装机：八大件、兼容性、12 步、点亮排查

**八大件**：CPU、主板、内存、固态硬盘、显卡、电源、CPU 散热器、机箱。

世界观：电脑 = 一座城市——CPU 市长办公室、内存办公桌、硬盘档案室、显卡美术团队、主板道路网、电源发电站、散热空调、机箱外壳。**木桶效应**：短板决定体验。

兼容性八查（下单前逐项打勾，10 分钟省一整天）：

| # | 检查项 | 翻车后果 |
|---|--------|---------|
| ① | CPU 插槽 ↔ 主板（LGA1700/LGA1851/AM5…） | 插不上，硬插弯针 |
| ② | 内存代数 ↔ 主板（DDR4/DDR5 物理不通用） | 插不进，硬插坏条 |
| ③ | 电源功率留 30% 余量 | 高负载黑屏重启 |
| ④ | 电源线材数量（CPU 8pin / 显卡 8pin） | 少一根点不亮 |
| ⑤ | 显卡长度 ↔ 机箱限长 | 装不进 |
| ⑥ | 散热器高度 ↔ 机箱限高 | 侧板盖不上 |
| ⑦ | M.2 长度（2280 主流） | 装不上/翘起 |
| ⑧ | 新 CPU 装老主板可能需刷 BIOS | 点不亮 |

电源功率公式（源文件原样）：

```
整机功率 ≈ CPU 满载 + 显卡满载 + 100W(主板/硬盘/风扇) + 30% 冗余
例：i5-14600KF(~180W) + RTX 4070(~200W) + 100W = 480W → 选 650W
```

装机 12 步骨架：**准备 → 开箱检查 → 装 CPU → 装散热器 → 装内存 → 装 M.2 → 主板进箱 → 装电源 → 装显卡 → 接线 → 理线 → 首次点亮**。

接线是最容易错的一步（逐根核对）：

```
24pin → 主板大宽口（防呆，唯一能插的）
CPU 8pin/4+4pin → 主板左上角 CPU_PWR（★ 别和显卡 8pin 混，插反会烧）
显卡 8pin/12VHPWR → 显卡（有几口接几口，听到卡扣声）
F_PANEL：PWR_SW/RESET_SW 不分正负；PWR_LED/HDD_LED 分正负
USB3.0 大蓝口 → F_USB3；USB2.0 9 针 → F_USB；HD_AUDIO → 音频针
CPU 风扇 → CPU_FAN（必须，否则报 CPU Fan Error）
```

**点不亮排查树（7 步）**：电源 IO 开关在 I 位？→ 插排有电？→ 内存重插换槽试单条 → 显卡重插+供电到位 → F_PANEL 接对？→ 散热器插 CPU_FAN？→ 最小系统法（只留 CPU+1 条内存+电源，逐个加回）。

BIOS/UEFI 六项：XMP/EXPO（不开=内存白买高频）、启动顺序、风扇曲线、Secure Boot（装 Win11 保持开）、VT-x/SVM（跑虚拟机/WSL2 要开）、BIOS 更新。

烤机四件套（新机必做，把 7 天内会暴露的缺陷逼出来）：

| 项目 | 工具 | 合格标准 |
|------|------|---------|
| CPU | OCCT / AIDA64 FPU | 满载 15 分钟不黑不蓝；<90°C 可接受，>100°C 查散热 |
| 内存 | MemTest86 | 一轮 0 错误（开 XMP 后再测一轮） |
| 显卡 | FurMark / 3DMark | 温度稳定、无花屏 |
| 硬盘 | CrystalDiskInfo / CrystalDiskMark | SMART 正常、速度达标称 |

装机故障速查：按开机键没反应（电源开关/插排/跳线）→ 风扇转但黑屏（内存/显卡/显示器线接主板而非显卡）→ 反复重启（电源不足/内存不稳/温度）→ 蓝屏（驱动/内存/系统）→ 游戏黑屏重启（电源峰值不够）→ 温度高噪音大（散热没装好/硅脂干）→ 开机进 BIOS 不进系统（启动顺序/掉盘）。

排查心法：**先软件后硬件、先简单后复杂、先替换后深入；每次只动一个变量**。

> 来源：docs/tutorial/18-装机从零到极致-保姆级.md

## 5.9 桌面场景选型：还原 / VDI / 混合

| 维度 | 传统 PC + 还原 | VDI 云桌面 | 混合（胖终端+集中管理） |
|------|---------------|-----------|----------------------|
| 前期成本 | 低 | 高 | 中 |
| 后续运维 | 逐台 | **集中维护，改一次全生效** | 半集中 |
| 性能体验 | 本地满血 | 依赖网络与并发 | 接近本地 |
| 数据安全 | 数据在终端 | **数据不出机房** | 混合 |
| 适合 | 普通上机课 | 考试/多终端一致性 | 高性能课程 |
| 断电影响 | 单机 | 全教室停课 | 部分 |

VDI 三个关键指标：并发密度、**启动风暴**（全班同时开机 → 链接克隆分摊 IO + 开机限流/错峰 + 缓存预热）、外设兼容性。还原方案选型四要点：还原粒度（每次重启 vs 按策略）、增量保存（作业要能"穿越还原"，存网络盘）、管理端（遥控解锁/批量更新/远程协助）、**考试保障模式**（完全保护+锁定）。

> 来源：docs/room/04-部署与自动化修炼.md

---


# 第 6 章 运维与监控

## 6.1 监控五层模型（从市电到订单）

```
第 5 层  业务指标     订单量/登录数/响应成功率       ← 老板关心的语言
第 4 层  服务可用性   API 200 率/端口存活/证书有效期  ← 应用团队的语言
第 3 层  系统资源     CPU/内存/磁盘/网络            ← 系统管理员的语言
第 2 层  硬件健康     RAID/风扇/电源/温度/SMART      ← 机房管理者的语言
第 1 层  基础设施     市电/UPS/空调/温湿度/漏水/门禁  ← 机房管理者的语言
```

关键认知：机房管理者至少对 **1–3 层**负直接责任；能从"RAID 卡电池失效"一路推到"数据库 IO 暴降 → 业务超时"，就是 L3+ 的思维。

工具选型（够用即可）：设施层用动环平台或 SNMP 采集进主监控；硬件层用带外轮询（`ipmitool`/Redfish）；系统/服务层用 Zabbix（老将）或 Prometheus + Grafana（云原生）；业务层由应用团队接入**同一平台**。

**统一告警出口**是设计精髓：不管哪层出事，告警都进**一个**通道，值班人不用盯五个屏幕。

阈值四代：静态阈值（CPU>90% 持续 5 分钟）→ 动态基线（白天 80% 正常、凌晨 80% 异常）→ 趋势预测（按斜率算"18 天后满"）→ 机房特化（温度 30/32/35°C 三档、UPS 负载 70%/80%、电池续航 <15 分钟=紧急）。

告警治理四原则：**分级**（P1 电话 / P2 推送 / P3 日报）、**收敛**（同源只发一次）、**责任**（每条告警有 Owner，无人认领=设计错误）、**复盘**（每周看误报榜）。

> 来源：docs/room/05-运维与监控修炼.md

## 6.2 巡检：从手工表到平台

三级跳：手工巡检表 → 巡检脚本（cron + 输出留档）→ 巡检平台（脚本+动环+监控汇聚，自动出报告）。

综合巡检脚本骨架（每天 8:30 由 cron 调用）：

```bash
#!/bin/sh
echo "════ 机房巡检报告 $(date '+%F %T') ════"
echo "── 磁盘 ──"
df -h 2>/dev/null | grep -vE 'tmpfs|udev' || echo "（df 不可用，检查挂载）"
du -sm /srv /var/log 2>/dev/null
echo "── 服务 ──"
for svc in nginx mariadb; do
  pgrep -x "$svc" >/dev/null 2>&1 && echo "OK  $svc" || echo "FAIL $svc"
done
echo "── 网络 ──"
ping -c1 -W2 127.0.0.1 >/dev/null 2>&1 && echo "loopback OK"
wget -q -T2 -O /dev/null http://127.0.0.1:8081/ && echo "HTTP OK" || echo "HTTP FAIL"
echo "── 最近登录 ──"
last -n 5 2>/dev/null || echo "（无 last 记录）"
```

结果管理比"跑脚本"更重要：输出留档（带日期文件名，能对比昨天/上周）、**看斜率不看绝对值**（40%→43%→47%）、FAIL 项主动推送通知。

系统层巡检的常用命令（来自排障工具箱）：`uptime`、`free -h`、`df -h`、`systemctl --failed`、`journalctl -p err --since "1 hour ago"`、`ss -s`、`dmesg | tail -50`。

> 来源：docs/room/05-运维与监控修炼.md、docs/tutorial/09-Shell脚本进阶-保姆级.md

## 6.3 备份体系：RPO / RTO / 3-2-1

先算两个数：

- **RPO**（最多丢多少数据）：能接受丢 1 小时 → 至少每小时备份一次
- **RTO**（多久恢复）：4 小时恢复 → 必须有演练过的"4 小时拉起"方案

```
RPO=24h   → 每晚全量/增量即可
RPO=15min → 需要持续复制/快照
RTO=4h    → 本地备份 + 换机重装流程
RTO=30min → 高可用/异地热备
```

3-2-1 落地：**3 份**（生产 + 本地备份 + 异地）、**2 种介质**（磁盘阵列 + 对象存储/磁带）、**1 份异地**（物理隔离——勒索病毒会顺着网络找备份删）。

概念澄清（最容易混淆的一节）：

| 概念 | 是备份吗 | 说明 |
|------|---------|------|
| RAID | ❌ | 防"盘坏"，不防"删库/加密/火灾" |
| 快照 | ⚠️ 半个 | 依赖原卷，原卷损毁快照一起完蛋 |
| 同机异盘备份 | ⚠️ 太弱 | 机器被偷/被烧一起没 |
| 异地独立副本 | ✅ | 真备份 |
| **恢复演练过** | ✅✅ | 真·真备份 |

月度检查清单：备份对象齐全（有没有漏一台"临时"服务器）、任务成功率 100%、**随机抽一个文件/库实际恢复一次**、异地副本校验和比对、介质健康（磁带轮换、磁盘 SMART）。

> 来源：docs/room/05-运维与监控修炼.md

## 6.4 容量管理与 DCIM

四维水位表（同一套 70%/80% 口径）：

| 维度 | 指标 | 警戒线 | 扩容触发 |
|------|------|--------|---------|
| 电力 | 已用/总量 | 70% | 80% 启动采购 |
| 空间 | U 位/机柜/面积 | 70% | 80% 规划新柜 |
| 网络 | 端口数/带宽利用率 | 70% | 80% 扩端口/升带宽 |
| 算力 | CPU/内存/存储分配率 | 70% | 80% 加节点 |

月度容量报告 = 四维水位 + 趋势预测（按增长率算"N 个月后触线"）+ 本期变化 + 下期建议。**用数据要预算，永远比"我觉得该扩容了"有效。**

DCIM 最小可行版本就是四张表：资产表（设备/序列号/型号/U 位/IP/管理口/维保到期）、端口表、电力表、变更记录。原则：**现场动过 = 当场登记**（"回头补"= 永远不补）；季度实物盘点找"幽灵资产"；维保到期提前 1 个月预警。

> 来源：docs/room/05-运维与监控修炼.md、docs/tutorial/17-机房管理-保姆级.md

## 6.5 变更管理与值班

```
申请（改什么/为何/影响/回滚）→ 评审（双人复核）→ 窗口执行（低峰、双人在场、先备份）
→ 验证（按清单逐项）→ 记录（变更台账）+ 观察期（次日回看监控）
```

黄金细节：**写不出回滚方案 = 没准备好**；大变更先测试环境彩排；变更后 24 小时不进下一个变更。

值班体系：交接班三句话（做了什么、发现什么、遗留什么）；事件分级 P1 立即升级/P2 当班处理/P3 排期；升级机制（P1 15 分钟无进展 → 通知主管）；值班手册（常见问题处置卡放在值班位）。

> 来源：docs/room/05-运维与监控修炼.md

## 6.6 日志体系：journald / rsyslog / logrotate

```bash
journalctl -u nginx --no-pager | tail -50     # 按服务看
journalctl -p err --since "1 hour ago"        # 按级别+时间
journalctl -xe                                # 最近错误 + 提示
journalctl --disk-usage                       # 日志占了多少
journalctl --vacuum-size=200M                 # 救急：只留 200M
dmesg | tail -50                              # 内核环形缓冲（硬件/OOM）
tail -100 /var/log/nginx/error.log            # 应用自己的日志
```

日志暴涨处置顺序：`ls -lhS /var/log | head` 找大户 → 看是哪个服务刷的 → 修根因 → 加 logrotate。

logrotate 关键参数（`/etc/logrotate.d/xxx`）：`daily`、`rotate 7`、`compress`、`missingok`、`notifempty`、`postrotate ... systemctl reload nginx ... endscript`。

> 来源：docs/tutorial/07-故障排查专题-保姆级.md、docs/tutorial/01-Linux零基础-保姆级.md

---

# 第 7 章 安全加固

## 7.1 三条原则与责任边界

网络安全在世界赛占约 **20% 权重**。三原则：**纵深防御**（一层被破还有下一层）、**最小权限**（能只读就别给写）、**零信任**（默认不信任，一律验证）。

物理侧同理（机房五层模型），并且每层都要问："假设前面 N 层已破，第 N+1 层还剩多少防护力？"

> 来源：docs/tutorial/15-安全加固-保姆级.md、docs/room/06-安全与合规修炼.md

## 7.2 SSH 加固六件套（最高性价比）

`/etc/ssh/sshd_config`：

```conf
Port 2222
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
LoginGraceTime 30
AllowUsers ubuntu
```

铁律：**先备份** `cp sshd_config sshd_config.bak` → 改 → `sshd -t` 校验 → reload → **不要关掉当前已登录会话**（否则可能把自己锁死）。

> 来源：docs/tutorial/15-安全加固-保姆级.md

## 7.3 入侵检测与封禁：fail2ban

```bash
sudo apt install -y fail2ban
sudo systemctl enable --now fail2ban
fail2ban-client status sshd                 # 看当前封了谁
fail2ban-client set sshd unbanip 1.2.3.4    # 手动解封
```

查"撬门"痕迹：

```bash
grep "Failed password" /var/log/auth.log | tail
grep "Accepted" /var/log/auth.log | tail
last | head -20
```

> 来源：docs/tutorial/15-安全加固-保姆级.md

## 7.4 防火墙与端口最小化

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22,80,443/tcp
sudo ufw enable
sudo ufw allow from 10.0.1.10 to any port 3306    # 只放行指定来源
```

服务最小化：`ss -tlnp` 看谁在听、`systemctl list-unit-files --state=enabled` 看谁开机自启——**没用的都关掉**，每个监听端口都是一个攻击面。

> 来源：docs/tutorial/15-安全加固-保姆级.md、docs/tutorial/02-网络零基础-保姆级.md

## 7.5 账号与口令策略

```bash
# 找"能登录"的账号（排除 nologin/false）
awk -F: '$7 !~ /(nologin|false)$/ {print $1, $7}' /etc/passwd
usermod -L 用户名            # 锁定账号

# 口令复杂度（pwquality）
sudo nano /etc/security/pwquality.conf
# minlen = 12
# dcredit = -1  ucredit = -1  lcredit = -1  ocredit = -1
```

`/etc/passwd` 应为 644、`/etc/shadow` 应为 640——这是等保/审计的固定检查项。

> 来源：docs/tutorial/15-安全加固-保姆级.md

## 7.6 权限审计四条命令

```bash
ls -l /etc/passwd /etc/shadow
find / -perm -o+w -type f 2>/dev/null        # 全局可写（危险）
find / -nouser -o -nogroup 2>/dev/null       # 孤儿文件
find / -perm -4000 -type f 2>/dev/null       # SUID 程序（提权面）
```

> 来源：docs/tutorial/15-安全加固-保姆级.md

## 7.7 审计与追溯：auditd

```bash
sudo apt install -y auditd
sudo auditctl -w /etc/passwd -p wa -k passwd_changes    # 监控写+属性变更
sudo ausearch -k passwd_changes                          # 查事件
sudo ausearch -m avc -ts recent                          # 查 SELinux 拒绝
```

安全事件调查永远问三个问题：**谁进来了？谁动了设备？谁改了配置？** 对应证据链：门禁记录+视频+登记 / 操作记录+视频+变更单 / 系统日志+堡垒机+变更台账。日志要**集中收集**——机器被入侵时本地日志最不可信。

> 来源：docs/tutorial/15-安全加固-保姆级.md、docs/room/06-安全与合规修炼.md

## 7.8 应用层：安全头、WAF、密钥

Nginx 安全响应头：

```nginx
add_header Strict-Transport-Security "max-age=31536000" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
server_tokens off;
```

WAF（云上）：启用 NoUserAgent_HEADER 规则（空 UA → 403）与 AWSManagedRulesCommonRuleSet。验证三连：

```bash
curl -A "" -I http://站点              # 期望 403
curl -I http://站点                    # 期望 200
curl "http://站点/?q=' OR '1'='1"      # 期望 403
```

密钥纪律：用 KMS / Secrets Manager，代码里禁止硬编码；上线前 `grep -r "AKIA" .` 自查 AWS Access Key。安全组审计：查 `0.0.0.0/0` 开放端口、数据库是否在私有子网、有无僵尸规则。

> 来源：docs/tutorial/15-安全加固-保姆级.md

## 7.9 数据与介质安全（物理维度）

| 方式 | 做法 | 适用 | 成本 |
|------|------|------|------|
| 数据覆写 | 全盘多次覆写 | 盘还要复用 | 低 |
| 消磁 | 强磁场破坏磁记录 | 磁带/机械盘（**SSD 无效**） | 中 |
| 物理粉碎 | 机械粉碎/打孔 | 高敏感，盘报废 | 中高 |

规则：**含敏感数据的盘只信"粉碎"**；SSD 因磨损均衡+预留块，逻辑覆写触达不到全部物理单元，必须加密后销毁或物理销毁。移动介质：禁止私接 U 盘（白名单）；备份**加密存储**，且**密钥与备份分开保管**（别放同一个保险柜）。

供应链与人员：外部人员**登记 + 陪同 + 工单**三者缺一不可；动火/动电审批 + 现场看护 + 灭火器就位；临时门禁卡当天收回；最小权限 + 双人原则（数据销毁/核心变更）+ 离岗当天回收权限；社会工程防范——**永远不通过电话/IM 给凭据**。

> 来源：docs/room/06-安全与合规修炼.md

## 7.10 加固落地清单（10 项，逐条可验收）

| # | 项目 | 验收方法 |
|---|------|---------|
| 1 | SSH 禁 root、禁密码、改端口 | `sshd -t`；`ssh -p 2222 root@host` 应被拒 |
| 2 | 防火墙默认拒绝入站 | `ufw status` / `firewall-cmd --list-all` |
| 3 | fail2ban 生效 | `fail2ban-client status sshd` |
| 4 | 系统补丁自动更新 | `unattended-upgrades` 配置 + 日志 |
| 5 | 账号口令策略 | `pwquality.conf` minlen=12 |
| 6 | 关键文件权限正确 | `ls -l /etc/passwd /etc/shadow` |
| 7 | 无全局可写/SUID 异常 | `find / -perm -o+w`、`find / -perm -4000` |
| 8 | 审计规则已下 | `auditctl -l` |
| 9 | 无多余监听端口 | `ss -tlnp` 逐条能解释 |
| 10 | Web 安全头与 WAF | `curl -I` 看响应头；空 UA 应 403 |

> 来源：docs/tutorial/15-安全加固-保姆级.md（清单为本册按该文与 07/06 篇整理）

---

# 第 8 章 故障排查

## 8.1 三条铁律与六步流程

**三条铁律**：① 先现象，后原因（不要一上来猜）；② 从下往上逐层排除（物理→网络→系统→服务→应用）；③ **相信日志**，不要相信"应该没问题"。

**六步破案**：收集现象 → 缩小范围 → 逐层验证 → 形成假设 → 验证假设 → 修复并复盘。

第一个分岔永远问：**"一个人不行，还是所有人不行？"** —— 一个人=客户端/权限/路径问题；所有人=服务端/网络/配置问题。

> 来源：docs/tutorial/07-故障排查专题-保姆级.md

## 8.2 工具箱速查（背下来，现场不慌）

```bash
ps aux | grep 进程名
systemctl status 服务
ss -tlnp | grep :端口
journalctl -u 服务 --no-pager | tail -50
tail -100 /var/log/nginx/error.log
df -h ; du -sh /* 2>/dev/null | sort -rh | head
free -h
top                # 进去按 P 排 CPU、按 M 排内存
ss -s              # 连接数总览
netstat -an | grep ESTAB
sudo tcpdump -i any port 端口 -c 20
sudo lsof /path    或  lsof -i :端口
dmesg | tail -50
journalctl -xe
```

> 来源：docs/tutorial/07-故障排查专题-保姆级.md

## 8.3 十八个经典案例：现象 → 根因 → 处置

| # | 现象 | 根因定位 | 处置 |
|---|------|---------|------|
| 1 | `curl: (7) Connection refused` | 服务没起/端口没听 | `systemctl status` → `journalctl` 看 `bind() to 0.0.0.0:80 failed` → `ss -tlnp \| grep :80` 发现 apache2 占用 → 停掉或改端口 |
| 2 | `curl: (28) Timeout`，卡在 Trying | 路由不通/防火墙 DROP | 查 iptables/nft/安全组，从网关逐跳 ping |
| 3 | `No space left on device` | 磁盘满 | `df -h` → `du -sh /var/* \| sort -rh \| head -10` → `journalctl --vacuum-size=200M` + logrotate |
| 4 | 进程莫名消失 | OOM Killer | `dmesg \| grep -i "killed process"`、`free -h` |
| 5 | CPU 100% | 死循环/挖矿 | `top` → `top -H -p PID` 找线程 → `perf top`；查 xmrig/kdevtmpfsi、`crontab -l`、`/tmp` |
| 6 | 服务 failed | 五查 | 配置语法（`nginx -t`/`named-checkconf`/`sshd -t`）、端口冲突、权限、依赖服务、磁盘/内存 |
| 7 | `Address already in use` | 端口被占 | `ss -tlnp \| grep :8080`、`lsof -i :8080` |
| 8 | `Permission denied` | 属主/权限/SELinux | `ls -l` → `whoami` → `sudo -u www-data ls` → `chown -R www-data:www-data` + `chmod -R 755`；SELinux 用 `ausearch -m avc -ts recent`，临时 `setenforce 0` 验证 |
| 9 | `unknown host` | DNS | `ping 8.8.8.8`（通）→ `dig 域名 @8.8.8.8` → `cat /etc/resolv.conf` → `resolvectl status`（127.0.0.53） |
| 10 | 证书过期告警 | 证书 notAfter 已过 | `openssl s_client` 看 `-dates` → `certbot renew` → `systemctl list-timers \| grep certbot` |
| 11 | 数据库连不上 | 三种典型 | `Access denied`（账号/权限）、`Can't connect`（服务/端口/防火墙）、`Too many connections`（连接数上限） |
| 12 | 端口该通不通 | 规则/安全组 | `iptables -L -n -v`、`nft list ruleset`、`ufw status verbose`、云安全组 |
| 13 | 时间不对 | 时区/NTP | `date`、`timedatectl status`、`timedatectl set-timezone Asia/Shanghai`、`chronyc sources -v`（`^*` 表示已同步）；**Kerberos 只有 5 分钟容差** |
| 14 | 改配置后不生效 | 语法/未 reload/改错文件 | `nginx -t` → 回滚 `cp nginx.conf.bak nginx.conf` |
| 15 | 日志暴涨 | 服务刷日志 | `ls -lhS /var/log \| head`、`journalctl --disk-usage` |
| 16 | SSH 连不上 | 服务/端口/认证/被封 | `systemctl status ssh`、`ss -tlnp \| grep :22`、`tail -50 /var/log/auth.log`、`fail2ban-client status sshd` / `unbanip` |
| 17 | IO 100% | 磁盘瓶颈 | `iostat -x 2`（看 %util）、`iotop` |
| 18 | 502 Bad Gateway | 依赖链断 | Nginx → 后端进程是否活 → 后端连 DB 是否正常（逐跳查） |

> 来源：docs/tutorial/07-故障排查专题-保姆级.md

## 8.4 排障纪律（比技巧重要）

1. **每次只改一个变量**，改完立即验证，否则永远不知道是哪一步修好的。
2. **改前备份**（`cp x x.bak`），改后可回滚。
3. **卡住 10 分钟就换思路或跳过**（比赛尤其如此：先易后难，修一个验一个）。
4. 复盘写下来：现象、根因、处置、如何预防——**同类故障不出现第二次**才算真修好。

> 来源：docs/tutorial/07-故障排查专题-保姆级.md

---

# 附录 A 全册验收检查清单（32 条）

**Linux 基础**
1. [ ] 能用 `ls -lh`/`cd`/`pwd` 说清绝对路径与相对路径
2. [ ] 会 `chmod 644/755/600` 与 `chown`，说得清 r/w/x = 4/2/1
3. [ ] 会 `find /var/log -name "*.log" -mtime -1`
4. [ ] 会 `tar -czvf` / `-xzvf` / `-tzvf` 三件套
5. [ ] 会 `df -h` 与 `du -sh`，知道 Use% 100% 是事故
6. [ ] 会写 systemd unit 并 `daemon-reload`/`enable`
7. [ ] 会 `journalctl -u 服务 --no-pager | tail -50`
8. [ ] 知道 `/etc/fstab` 改错会开不了机（A10-01 考点）
9. [ ] 会建用户/组、配 sudo（wheel 或 sudo 组）
10. [ ] 会配 SSH 密钥登录（`ssh-keygen -t ed25519` + `ssh-copy-id`）

**网络与 DNS/HTTPS**
11. [ ] 会 `ip addr`/`ip route`/`ss -tlnp` 三件套
12. [ ] 能算 /24 = 254 个可用地址
13. [ ] 会用"网关→8.8.8.8→域名"三步定 DNS 故障
14. [ ] 会写正向/反向区域文件并 `named-checkzone`
15. [ ] 记得"序列号 +1""带点才是全名""@ 是区域名"三坑
16. [ ] 会自建 CA 签服务证书并 `openssl verify` 出 OK
17. [ ] 会配 Nginx 80→443 跳转、私钥 600
18. [ ] 会用 `openssl s_client` 查证书有效期
19. [ ] 会配 HAProxy 前后端 + `haproxy -c` 语法检查
20. [ ] 会配 Keepalived VIP 并验证漂移

**服务与自动化**
21. [ ] 会 Nginx 虚拟主机 + `nginx -t` + reload + `curl -H "Host: ..."`
22. [ ] 会反向代理 `proxy_pass` 与 `X-Real-IP`
23. [ ] 会 MySQL 建库建表 + 最小权限账号 + `mysqldump` 备份恢复
24. [ ] 会 crontab 五字段并写绝对路径 + 日志重定向
25. [ ] 会 `set -euo pipefail` + `trap` + `bash -n/-x`
26. [ ] 会用 awk 做 Top10 IP / 404 路径统计
27. [ ] 会 PXE 四要素（DHCP/TFTP/镜像/应答文件）与故障树

**机房、运维、安全、排障**
28. [ ] 记得温湿度 18-27°C / 40-60%RH、UPS 在线式 0ms
29. [ ] 会算 UPS 容量（8100W ×1.3 ÷0.9 ≈ 11700VA → 15kVA）
30. [ ] 背得出 RAID 0/1/5/6/10 的利用率与容错
31. [ ] 会用 `ipmitool` 查电源状态与传感器
32. [ ] 会 `fail2ban-client status sshd`、`find / -perm -4000`、`auditctl -w`

# 附录 B 本册未覆盖 / 待补充

| 主题 | 状态 | 说明 |
|------|------|------|
| Windows Server / AD DS / GPO / DFS 细节 | 仅列要点 | 属"Windows 与域"分册，本册只保留与 Linux 交叉部分 |
| 容器与 Kubernetes | 未覆盖 | 属云计算/容器分册 |
| Ansible / Terraform 具体剧本 | 仅提路线 | 源文件只有"手工→脚本→Ansible→平台"的方法论，无具体 playbook |
| WireGuard / IPsec / GRE 配置 | 仅提概念 | `docs/knowledge/02` 提到 A07 要求，源未给完整配置片段 |
| IPv6 双栈实操（SLAAC/NDP/反向区） | 仅提要点 | A04/A16 要求，源只有考点描述 |
| iptables/nftables 规则语法细节 | 仅给排查命令 | 源文件侧重"怎么看/怎么查"，未系统讲规则编写 |
| SELinux/AppArmor 策略编写 | 仅给排查命令 | 源只覆盖 `ausearch`/`setenforce 0` 级别 |
| 邮件 Postfix/Dovecot 完整配置 | 仅给链路与端口验证 | 源文件只给要点，未展开 main.cf/dovecot.conf |
| 存储（SAN/NAS/分布式） | 仅提 RAID 与 3-2-1 | room/03 偏硬件与选型，未含协议实操 |

> 凡本册写"（源文件未覆盖，属外部补充）"处，均为常识性补白；其余内容均可回溯到对应源文件章节。



# 附录 C CloudLab L1 实验与评分（90 分钟实战，满分 100）

> 这是把第 1–8 章用到一台真实服务器上的验收实验。环境：Rocky 9 或 Ubuntu 24.04，虚拟盘 1G 做 /data。

## C.1 评分点与对应命令（16 点，100 分，60 及格，85 优秀）

| # | 评分点 | 分值 | 关键命令 |
|---|--------|------|---------|
| 1 | 主机名 cloudlab | 5 | `hostnamectl set-hostname cloudlab` |
| 2 | 时区 Asia/Shanghai | 5 | `timedatectl set-timezone Asia/Shanghai` |
| 3 | 用户 deployer | 5 | `useradd -m deployer` |
| 4 | sudo 权限 | 5 | `usermod -aG wheel deployer`（Ubuntu 用 `sudo` 组） |
| 5 | 公钥权限 600 属主 deployer | 5 | `chmod 600 ~deployer/.ssh/authorized_keys` |
| 6 | sshd 运行监听 22 | 5 | `systemctl is-active sshd`、`ss -ltn \| grep ":22 "` |
| 7 | 防火墙放行 http | 5 | `firewall-cmd --permanent --add-service=http && --reload`；Ubuntu `ufw allow 80/tcp` |
| 8 | nginx 运行 | 10 | `systemctl is-active nginx` |
| 9 | 本机 80 返回 200 | 10 | `curl -s -m 5 -o /dev/null -w '%{http_code}'` |
| 10 | 首页含 CloudLab | 5 | `grep CloudLab /var/www/html/index.html` |
| 11 | 自定义 systemd 服务 app 运行 | 10 | `/opt/cloudlab/bin/app.sh` + `app.service` + `daemon-reload` |
| 12 | /opt/backup.sh 存在可执行 | 5 | `tar /etc → /var/backups/backup-$(date +%Y%m%d).tar.gz` |
| 13 | /var/backups 有今日 tar.gz | 5 | 手动跑一次 `/opt/backup.sh` 验证产物；判分用 `ls /var/backups/*.tar.gz \| grep -q $(date +%Y%m%d)` |
| 14 | root crontab 每天 2 点备份 | 10 | `crontab -e -u root` 写 `0 2 * * * /opt/backup.sh`；判分用 `crontab -l -u root \| grep -q backup.sh` |
| 15 | /data 挂载生效 | 10 | `fdisk`/`parted` → `mkfs.xfs` → `mount` → 写入 `/etc/fstab`；判分用 `mountpoint -q /data` |
| 16 | /opt/sysinfo.sh 输出 uname -r | 5 | 脚本内 `uname -r` |

## C.2 自动判分脚本怎么判（grade_l1.sh 的实现口径）

- 判分函数族：`ok()` / `no()` / `chk()` / `svc()` / `port()` / `code()`
- `svc` 用 `systemctl is-active`；`port` 用 `ss -ltn | grep ":$1 "`；`code` 用 `curl -s -m 5 -o /dev/null -w '%{http_code}'`
- 防火墙分支：firewalld → `firewall-cmd --query-service=http`；ufw → `ufw status | grep "80/tcp"`
- /data 验收用 `mountpoint -q /data`；计划任务用 `crontab -l -u root | grep -q backup.sh`；备份产物用 `ls /var/backups/*.tar.gz | grep -q $(date +%Y%m%d)`
- 评级：≥85 优秀（退出 0）、≥60 及格（退出 0）、否则不及格（退出 1）

## C.3 使用

```bash
sudo bash grade_l1.sh          # 自动判分
bash grade_l1.sh -v            # 详细输出，逐项复盘
```

跑完拍快照，再执行 `docs/cloudlab/fault/make_fault_l1.sh` 制造故障练排错（对应第 8 章）。

> 来源：docs/cloudlab/tasks/L1-Linux.md、docs/cloudlab/grade/grade_l1.sh
