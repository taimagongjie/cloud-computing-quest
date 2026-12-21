# Linux 与 AWS 下载命令速查卡（零基础·比赛常用）

> 怎么练：打开 **http://127.0.0.1:8766/download**（下载命令专项 · 10 项判分）。
> 前 6 项在「Linux 窗口」里做，后 4 项在「AWS 窗口」里做。

---

## 一、Linux 每天都会用到的高频命令

| 想干什么 | 命令（例） | 一句话记住 |
|---|---|---|
| 我在哪 / 有什么 | `pwd`、`ls -l`、`ls -la` | 先看位置再看文件 |
| 进目录 / 回上级 | `cd /opt/lab`、`cd ..` | cd = change directory |
| 建文件夹 | `mkdir -p /opt/lab` | -p：没有就建，有也不报错 |
| 建空文件 / 写内容 | `touch a.txt`、`echo hello > a.txt`、`echo two >> a.txt` | `>` 覆盖，`>>` 追加 |
| 复制 / 改名 / 删除 | `cp 源 目标`、`mv 旧 新`、`rm -f 文件` | 删前看清路径，别乱用 `rm -rf` |
| 看文件 | `cat 文件`、`head -n 20 文件`、`tail -n 20 文件`、`tail -f 文件` | `-f` 一直盯着新日志 |
| 搜索 | `grep 关键词 文件`、`grep -c 关键词 文件`、`grep -rn 关键词 目录` | `-c` 只数行数，`-r` 连子目录 |
| 统计行数 | `wc -l 文件` | lines |
| 找文件 | `find /var/log -name "*.log"` | find 目录 -name 模式 |
| 软链接 | `ln -s 源 链接名` | 快捷方式 |
| 改权限 | `chmod 600 文件`、`chmod 755 脚本.sh` | 600 只有自己能读写；755 可执行 |
| 改属主 / 建用户 | `chown 用户 文件`、`useradd -m 用户名`、`id 用户名` | -m 顺手建家目录 |
| 看进程 / 内存 / 磁盘 | `ps -ef`、`free -m`、`df -h`、`du -sh 目录` | 排查卡顿四件套 |
| 看 IP / 端口 | `ip a`、`ss -tlnp`（或 `netstat -tlnp`） | 端口有没有在听 |
| 测网络 | `ping -c 4 地址`、`curl -s http://地址/health` | 先通不通，再看返回 |
| 服务管理 | `systemctl status 服务`、`start`、`stop`、`restart`、`is-active`、`enable` | 改完配置先 restart 再看 status |
| 看服务日志 | `journalctl -u 服务 -n 50 --no-pager` | -u 指定服务，-n 行数 |
| 重启让配置生效 | `systemctl daemon-reload` | 改过 unit 文件才需要 |
| 磁盘与挂载 | `df -hT`、`lsblk`、`findmnt 挂载点`、`mount 设备 目录`、`umount 目录` | 挂没挂上先 findmnt |
| 压缩 / 解压 | `tar -czf 包.tar.gz 目录`、`tar -xzf 包.tar.gz -C 目录`、`tar -tzf 包.tar.gz` | c 打包 x 解压 t 只看 z=gzip f=文件 |
| 远程登录 | `ssh root@IP -p 22222` | 端口大写 `-p` |
| 包管理（知识） | Ubuntu：`apt update && apt install -y 包名`；CentOS：`yum install -y 包名` | 本机训练容器没装 wget，用 curl |

---

## 二、Linux 下载命令（重点）

| 场景 | 命令 | 说明 |
|---|---|---|
| 下载并自己起名 | `curl -L -o 新名字.zip http://地址/文件.zip` | `-o` 小写 = 自己命名 |
| 下载并保留原文件名 | `curl -LO http://地址/文件.tar.gz` | `-O` 大写 = 用网址最后的文件名 |
| 跟随 301/302 跳转 | `curl -L ...` | 不跟跳转只会下到一个空页面 |
| 只看响应头（大小、类型） | `curl -I http://地址/文件` | HEAD 请求 |
| 只看状态码 | `curl -s -o /dev/null -w "%{http_code}" URL` | 200 成功，404 地址错，503 服务忙或挂了 |
| 断点续传 | `curl -C - -O URL` | 下载中断后再跑一遍接着下 |
| 带账号密码 | `curl -u 用户:密码 -O URL` | Basic 认证 |
| 带请求头 | `curl -H "Authorization: Bearer 令牌" URL` | Token / 鉴权头 |
| wget 写法（通用知识） | `wget URL`、`wget -O 文件名 URL`、`wget -c URL` | 本机训练容器没装 wget，用 curl 替代 |
| 检查是否下坏 | `sha256sum 文件`；`sha256sum -c SHA256SUMS` | 与官方给的哈希值一字不差才算好 |
| 解压 tar.gz | `tar -xzf 包.tar.gz -C 目录` | `-C` 目录要提前存在 |
| 查看压缩包里有什么 | `tar -tzf 包.tar.gz` | 只列不解 |
| 传到 / 拉自另一台机器 | `scp 本地文件 root@IP:/tmp/`，`scp root@IP:/var/log/a.log ./` | 目录加 `-r`，端口用 `-P 22222` |
| 增量同步（推荐） | `rsync -avz root@IP:/var/log/efs/ ./logs/` | 只传变化的文件；反着写就是上传 |
| 临时开个下载服务器 | `python3 -m http.server 8088` | 在哪个目录运行，哪个目录就能被下载 |

**下载后三步走**：`curl -O` 下载 → `sha256sum` 校验 → `tar -xzf` 解压。

---

## 三、AWS CLI 下载与传输（重点）

本机 AWS 窗口已经把 `aws` 指向本地 `us-east-1`（127.0.0.1:5001），命令格式永远是：`aws 服务 动作 参数`。

| 场景 | 命令 | 说明 |
|---|---|---|
| 看有哪些桶 | `aws s3 ls` | 列 S3 存储桶 |
| 看桶里有什么 | `aws s3 ls s3://桶名/`；`aws s3 ls s3://桶名/ --recursive --human-readable --summarize` | 递归 + 人类可读大小 |
| 下载单个文件 | `aws s3 cp s3://桶/文件 本地路径` | `s3://` 在前 = 下到本地 |
| 下载整个目录 | `aws s3 cp s3://桶/前缀 本地目录 --recursive` | cp 拉目录要加 `--recursive` |
| 同步整个桶到本地（推荐） | `aws s3 sync s3://桶 本地目录` | 增量：本地已有且没变的不重下 |
| 上传单个文件 | `aws s3 cp 本地文件 s3://桶/名字` | 本地在前 = 上传 |
| 上传整个目录 | `aws s3 cp 本地目录 s3://桶/前缀 --recursive` | |
| 上传并只传变化 | `aws s3 sync 本地目录 s3://桶` | 备份最常用 |
| 生成临时下载链接 | `aws s3 presign s3://桶/文件 --expires-in 600` | 10 分钟有效，不用 AWS 账号也能下 |
| 直接调接口下载 | `aws s3api get-object --bucket 桶 --key 文件 本地文件名` | 底层 API 写法 |
| 排除 / 只挑某些文件 | `aws s3 cp s3://桶 本地 --recursive --exclude "*.log" --include "*.tar.gz"` | 先 exclude 再 include |
| 先看会做什么不真做 | 任意命令后加 `--dryrun` | 空跑演练 |
| 删除对象 | `aws s3 rm s3://桶/文件`（批量加 `--recursive`） | 删前先 `ls` 看清 |
| 只取某个字段 / 变表格 | `--query 'Vpcs[].VpcId' --output table`（或 `json`、`text`） | 结果太乱时用 |
| 看调用者身份 | `aws sts get-caller-identity` | 配好账号后第一句验证 |
| 认比赛资源（只读） | `aws ec2 describe-vpcs`、`describe-subnets`、`describe-instances`、`describe-security-groups`、`aws rds describe-db-instances`、`aws elbv2 describe-load-balancers`、`aws autoscaling describe-auto-scaling-groups` | 加 `--output table` 更好读 |

**方向口诀：`s3://` 在前面就是下载，本地路径在前面就是上传。**

---

## 四、比赛里下载 / 传输的常见用法

1. **下载安装包 / 镜像**：`curl -LO 地址` → `sha256sum 文件` 核对官方哈希 → `tar -xzf` 解压 → 跑起来。
2. **集中日志备份**：`tar -czf /tmp/logs.tar.gz /var/log/efs` → `scp` 或 `aws s3 cp` 传走 → 再 `sha256sum` 留证。
3. **数据库备份**：`mysqldump -h gameday-rds -ugameday -p test > backup.sql` → 打包压缩 → 上传归档。
4. **把成果交给别人**：`aws s3 cp` 上传 → `aws s3 presign` 生成临时链接 → 把链接发出去。
5. **交付前验证**：本地和 S3 各算一次哈希，一致才算传完整。

---

## 五、最容易踩的坑

- `curl -o` 小写是「自己起名」，`-O` 大写是「用原来的名字」，少写 `-L` 遇到跳转只会下到空页面。
- `tar -xzf` 只认 `.tar.gz`；`.tar` 不带 `z`；`-C` 后面跟的目录必须先存在。
- `aws s3 cp` 复制整个目录要加 `--recursive`；`sync` 是整桶对齐，不用加。
- `aws s3 cp` 的顺序就是方向：`s3://` 在前＝下载。
- 下载完先 `sha256sum`，再解压再安装——这是运维和比赛都考的好习惯。
- 路径有空格要加引号；写文件 `>` 是覆盖、`>>` 是追加。

---

## 六、配套练习入口

| 练什么 | 地址 |
|---|---|
| 下载命令专项（10 项判分） | http://127.0.0.1:8766/download |
| 手把手带学（一次一步） | http://127.0.0.1:8766/coach |
| Linux 实训（23 项） | http://127.0.0.1:8766/linux |
| AWS CLI 实训（10 项） | http://127.0.0.1:8766/aws-cli |
| 学习中心（五科讲解＋进度） | http://127.0.0.1:8766/study |