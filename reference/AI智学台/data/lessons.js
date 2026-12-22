/* 概念课：零基础从「这是什么」讲起，每课一个类比 + 关键点 + 必会命令 + 自测
   字段：id 唯一编号 / t 标题 / what 这是什么 / analogy 生活类比 / points 关键点
        / cmds 关联命令（去命令库高亮）/ try 建议动手的命令 / quiz 自测题 */
window.LESSONS = [

  { subj: "linux", name: "Linux", items: [
    { id: "lx1", t: "Linux 是什么，终端又是什么",
      what: "Linux 是一套操作系统内核，服务器上跑的几乎都是它。终端是你敲命令的黑框，Shell 是替你把命令翻译给系统听的那个程序（最常见的是 bash）。",
      analogy: "Linux 像一栋没有装修的房子——所有房间、水电都在，但你得自己动手。终端就是你的对讲机：你说一句，它做一件。",
      points: [
        "提示符 [user@host ~]$ 表示「我在等你输入」，$ 说明你是普通用户，# 说明你是 root。",
        "路径分两种：绝对路径从根开始写（/etc/nginx），相对路径从当前目录算（../logs）。",
        "~ 代表你的家目录，. 代表当前目录，.. 代表上一级。",
        "命令的通用格式：命令 [选项] [参数]，选项常以 - 或 -- 开头。"
      ],
      cmds: ["pwd", "ls -l", "cd ~", "cd ..", "uname -a", "cat /etc/os-release"],
      try: "pwd && ls -l && uname -a",
      quiz: [
        { q: "提示符里出现 # 而不是 $，说明你现在是谁？", opts: ["普通用户", "root 超级用户", "访客", "系统服务"], a: 1,
          why: "# 表示 root，权限最大；$ 是普通用户。" },
        { q: "cd .. 的作用是什么？", opts: ["回到上一级目录", "回到家目录", "删除当前目录", "查看当前目录"], a: 0,
          why: ".. 是上一级目录，~ 才是家目录。" }
      ] },

    { id: "lx2", t: "文件与目录：一切皆文件",
      what: "在 Linux 里，目录、硬件、进程接口都被当成文件处理，所以「操作文件」是所有运维工作的基本功。",
      analogy: "目录像抽屉，文件像抽屉里的纸。mkdir 是买新抽屉，cp 是复印，mv 是搬走或改名，rm 是撕掉——撕了就没了。",
      points: [
        "mkdir -p 能一次建多层目录，最常用。",
        "cp 复制目录必须加 -r；mv 既是移动也是改名。",
        "rm -rf 递归强删，没有回收站，删之前先 ls 看清楚路径。",
        "ln -s 建的是软链接，相当于 Windows 的快捷方式。"
      ],
      cmds: ["mkdir -p a/b/c", "cp -r 源 目标", "mv 源 目标", "rm -rf 目录", "touch 文件", "ln -s 目标 链接名", "du -sh 目录", "df -h"],
      try: "mkdir -p ~/lab/try/a/b && ls -l ~/lab/try && du -sh ~/lab",
      quiz: [
        { q: "想一次建出 /data/app/logs 三层目录，用哪条？", opts: ["mkdir /data/app/logs", "mkdir -p /data/app/logs", "touch -p /data/app/logs", "cd -p /data/app/logs"], a: 1,
          why: "-p 表示父目录不存在就一起建。" },
        { q: "cp 一个目录时忘了加 -r 会怎样？", opts: ["自动递归复制", "报错说它是目录", "只复制权限", "会清空目标目录"], a: 1,
          why: "不加 -r，cp 拒绝复制目录并报错。" }
      ] },

    { id: "lx3", t: "看文件与搜内容",
      what: "查日志、找配置、统计行数，全靠这几个命令。运维排障 80% 的时间都在看日志。",
      analogy: "cat 是把整本书摊开；less 是翻页看；head/tail 是只看头尾；grep 是拿荧光笔把关键词划出来。",
      points: [
        "tail -f 实时跟日志，是看服务报错的第一条命令。",
        "grep -rn 递归搜整个目录并带行号，找配置在哪个文件里。",
        "wc -l 数行数，配合 grep -c 可以快速统计。",
        "less 里按 / 搜索、按 q 退出。"
      ],
      cmds: ["cat 文件", "tail -f 日志", "head -n 20 文件", "grep -rn \"关键词\" 目录", "wc -l 文件", "less 文件", "grep -c"],
      try: "tail -n 5 ~/lab/logs/app.log && grep -c ERROR ~/lab/logs/app.log",
      quiz: [
        { q: "想实时盯着一个正在写入的日志看，用什么？", opts: ["cat", "head", "tail -f", "wc -l"], a: 2,
          why: "-f 表示 follow，持续跟踪新追加的内容。" },
        { q: "grep -rn 里那个 r 是什么意思？", opts: ["反向匹配", "递归进子目录", "正则表达式", "只显示文件名"], a: 1,
          why: "r = recursive 递归；n 是显示行号；v 才是反向。" }
      ] },

    { id: "lx4", t: "权限：谁能动这个文件",
      what: "Linux 每个文件都有属主、属组、其他三类权限，每类用 rwx（读/写/执行）表示。",
      analogy: "像公司文件柜：属主是主人，属组是同部门同事，其他人是外人。r 是能看，w 是能改，x 是能运行。",
      points: [
        "ls -l 开头那串 -rwxr-xr-x 就是权限：属主 rwx、属组 r-x、其他 r-x。",
        "数字法：r=4 w=2 x=1，所以 755 = rwx r-x r-x，644 = rw- r-- r--。",
        "脚本跑不了，十有八九是忘了 chmod +x。",
        "chown 改属主属组；sudo 临时提权；usermod -aG 把人加进组（-a 不能漏）。"
      ],
      cmds: ["chmod 755 文件", "chmod +x 脚本", "chown 用户:组 文件", "sudo -i", "usermod -aG 组 用户", "id", "whoami"],
      try: "ls -l ~/lab/scripts && chmod +x ~/lab/scripts/hello.sh && ~/lab/scripts/hello.sh",
      quiz: [
        { q: "数字权限 644 表示什么？", opts: ["所有人可读写执行", "属主读写，其他只读", "属主只读，其他读写", "所有人只读"], a: 1,
          why: "6=r+w，4=r，所以属主 rw-，属组和其他 r--。" },
        { q: "下载的脚本执行时报 Permission denied，最可能的原因？", opts: ["磁盘满了", "没有执行权限", "路径写错", "内存不足"], a: 1,
          why: "chmod +x 加上执行权限即可。" }
      ] },

    { id: "lx5", t: "进程、服务与日志",
      what: "进程是正在跑的程序；服务是开机自启、长期跑的后台进程（用 systemctl 管）；日志是它们留下的记录。",
      analogy: "进程像正在上班的员工，服务像常驻岗位，日志是打卡记录。kill 是请他走，systemctl restart 是让他重新上岗。",
      points: [
        "ps aux 列出所有进程；top 实时看谁最吃 CPU 和内存。",
        "kill -15 先礼后兵，kill -9 强杀（数据可能丢）。",
        "systemctl enable --now 既设开机自启又立刻启动，改完配置常用。",
        "journalctl -u 服务 -f 看这个服务的实时日志；服务起不来先看 status 和日志。"
      ],
      cmds: ["ps aux", "top", "kill -9 PID", "systemctl status 服务", "systemctl enable --now 服务", "journalctl -u 服务 -f", "systemctl daemon-reload"],
      try: "ps aux | head -8 && echo '---' && uptime",
      quiz: [
        { q: "服务重启后还是老配置，原因最可能是？", opts: ["没执行 daemon-reload", "磁盘满了", "没加 sudo", "机器没联网"], a: 0,
          why: "改完 unit 文件要 systemctl daemon-reload 才会生效。" },
        { q: "kill -9 和 kill -15 的区别？", opts: ["没区别", "-9 强杀，-15 让进程自己退出", "-15 强杀，-9 温柔退出", "-9 只杀子进程"], a: 1,
          why: "-15 发 TERM 让进程优雅收尾；-9 发 KILL 无法忽略。" }
      ] },

    { id: "lx6", t: "管道、重定向与文本处理",
      what: "管道 | 把上一条命令的输出喂给下一条；重定向 > 把输出写进文件。这两样是 Linux 最强大也最常考的能力。",
      analogy: "管道像流水线：上一道工序做完的东西直接传给下一道；> 像把流水装进桶里，>> 是往桶里继续倒。",
      points: [
        "> 覆盖写，>> 追加写，2>&1 把错误也一起收进同一个文件。",
        "sort 排序，uniq -c 去重计数（必须先 sort），这两个组合是统计访问量的标准套路。",
        "awk 按列切分，sed 做替换，cut 取字段。",
        "tar -czf 打包压缩，tar -xzf 解压，C 是创建，x 是解压，z 是 gzip，f 是文件名。"
      ],
      cmds: ["uniq -c", "sort -n", "awk '{print $1}'", "sed -i 's/旧/新/g' 文件", "echo 内容 >> 文件", "命令 > out.log 2>&1", "tar -czf 包名.tar.gz 目录", "tar -xzf 包名.tar.gz"],
      try: "awk '{print $1}' ~/lab/logs/access.log | sort | uniq -c | sort -rn",
      quiz: [
        { q: "想把错误信息也写进同一个日志文件，该怎么写？", opts: ["命令 > log 2>1", "命令 > log 2>&1", "命令 >> log 2", "命令 2> log"], a: 1,
          why: "2>&1 表示把标准错误也指向标准输出所在的位置。" },
        { q: "uniq -c 之前必须先做什么？", opts: ["先 sort", "先 wc", "先 cut", "先 cat"], a: 0,
          why: "uniq 只合并相邻的重复行，所以必须先排序。" }
      ] }
  ]},

  { subj: "docker", name: "Docker", items: [
    { id: "dk1", t: "镜像和容器到底是什么",
      what: "镜像是只读的模板（装着系统、运行时、你的代码和依赖）；容器是镜像跑起来之后的一个活实例。",
      analogy: "镜像是菜谱，容器是照着菜谱做出来的那盘菜。同一份菜谱可以做出很多盘，每盘互不影响。",
      points: [
        "docker images 看本地有哪些镜像；docker pull 从仓库拉（这条要联网）。",
        "docker ps 看正在跑的容器，docker ps -a 连停掉的也看（排障必用）。",
        "容器删了，容器里改动的东西就没了——数据要单独挂出去。",
        "镜像名字带标签：nginx:alpine，不写标签默认 latest。",
        "本机已经缓存好 nginx:alpine、ubuntu、mysql、redis 等镜像，断网也能跑。"
      ],
      cmds: ["docker images", "docker pull nginx:alpine", "docker ps", "docker ps -a", "docker version", "docker info"],
      try: "docker version --format '{{.Server.Version}}' && docker images | head -5",
      quiz: [
        { q: "docker ps -a 比 docker ps 多了什么？", opts: ["更多字段", "已退出的容器", "镜像列表", "网络配置"], a: 1,
          why: "-a 表示 all，包含已停止的容器。" },
        { q: "镜像和容器的关系是？", opts: ["一样", "镜像是模板，容器是它的运行实例", "容器是模板，镜像是实例", "互不相关"], a: 1,
          why: "一个镜像可以启动出多个容器。" }
      ] },

    { id: "dk2", t: "跑起第一个容器：docker run",
      what: "docker run 是 Docker 最重要的一条命令，后面跟的一串参数决定了容器怎么跑。",
      analogy: "docker run 像开店：-d 是把店开到后台，--name 是给店起名，-p 是开哪个门对外营业，-e 是贴的营业须知。",
      points: [
        "-d 后台运行；不加就占着终端。",
        "-p 宿主端口:容器端口 写反了外面就访问不到。",
        "-e 注入环境变量（数据库密码常用它传）。",
        "--restart always 让容器挂了自动重启。"
      ],
      cmds: ["docker run -d --name web -p 8080:80 nginx:alpine", "docker run -it --rm ubuntu bash", "docker run -e 变量=值", "docker run -v 宿主:容器", "docker run --restart always"],
      try: "docker run -d --name study-nginx -p 8090:80 nginx:alpine && docker ps",
      quiz: [
        { q: "-p 8080:80 哪个是容器里的端口？", opts: ["8080", "80", "两个都是", "随机"], a: 1,
          why: "格式是 宿主:容器，宿主 8080 转发到容器 80。" },
        { q: "想让容器退出后自动重启，加哪个参数？", opts: ["--restart always", "-d", "-it", "--rm"], a: 0,
          why: "--restart always 会在容器退出或宿主机重启后自动拉起。" }
      ] },

    { id: "dk3", t: "看容器、进容器、查原因",
      what: "容器跑起来了，出问题怎么办？先看日志，再进去看，最后看配置。",
      analogy: "docker logs 是看监控录像，docker exec 是亲自进店里看，docker inspect 是翻这家店的工商档案。",
      points: [
        "docker logs -f --tail 100 实时看最后 100 行日志。",
        "docker exec -it 容器 bash 进去交互排查；只想跑一条命令就不加 -it。",
        "docker inspect 能查到 IP、挂载、环境变量，排查网络和配置必用。",
        "docker stats 实时看每个容器吃多少 CPU 和内存。"
      ],
      cmds: ["docker logs -f --tail 100 容器", "docker exec -it 容器 bash", "docker exec 容器 命令", "docker inspect 对象", "docker stats", "docker top 容器"],
      try: "docker logs study-nginx | head -5",
      quiz: [
        { q: "想查容器分配到的 IP 地址，用哪条？", opts: ["docker ps", "docker inspect 容器", "docker images", "docker logs"], a: 1,
          why: "inspect 返回完整 JSON，里面有 NetworkSettings。" },
        { q: "docker exec 后面加 -it 是为了什么？", opts: ["更快", "交互式终端", "后台运行", "删除容器"], a: 1,
          why: "-i 保持输入，-t 分配伪终端，合起来才能交互。" }
      ] },

    { id: "dk4", t: "数据不丢：端口映射与数据卷",
      what: "容器本身是临时的，删了数据就没。要保数据必须把宿主机目录或数据卷挂进容器。",
      analogy: "数据卷像给容器配了个保险柜，容器拆了柜子还在。挂载目录则是直接用你硬盘上的一个文件夹。",
      points: [
        "-v 宿主路径:容器路径 做目录挂载；-v 卷名:容器路径 用命名卷。",
        "docker volume create 建卷；docker volume ls 看卷。",
        "数据库容器必须挂卷，否则删容器等于删库。",
        "挂载路径写错不会报错，只会静默不生效——用 docker inspect 确认。"
      ],
      cmds: ["docker volume ls", "docker volume create 卷名", "docker volume inspect 卷名", "docker run -v 宿主:容器"],
      try: "docker volume create study-vol && docker volume ls",
      quiz: [
        { q: "MySQL 容器不挂卷直接删掉，会怎样？", opts: ["数据还在", "数据一起没了", "自动备份", "只丢表结构"], a: 1,
          why: "容器内的可写层随容器一起销毁。" },
        { q: "docker volume inspect 能看到什么关键信息？", opts: ["容器日志", "卷在宿主机上的真实路径", "镜像大小", "端口映射"], a: 1,
          why: "Mountpoint 就是卷在宿主机上的位置。" }
      ] },

    { id: "dk5", t: "容器之间怎么说话：网络",
      what: "默认的 bridge 网络里，容器之间只能用 IP 互访，IP 还会变。自定义网络里可以直接用容器名互相访问。",
      analogy: "自定义网络像一个公司内部通讯录：不用记工位号，直接喊名字就能找到人。",
      points: [
        "docker network create 建自定义网络。",
        "同一个自定义网络里的容器，可以用容器名当主机名互访。",
        "docker network inspect 能看到这网络里有哪些容器和 IP。",
        "docker run --network 网络名 指定接入哪个网络。"
      ],
      cmds: ["docker network ls", "docker network create 网络名", "docker network inspect 网络名", "docker network connect 网络 容器"],
      try: "docker network create study-net && docker network ls",
      quiz: [
        { q: "想让容器 A 用名字访问容器 B，最省事的做法？", opts: ["写死 IP", "放进同一个自定义网络", "用 --link", "开端口映射"], a: 1,
          why: "自定义网络自带 DNS，容器名可直接解析。" },
        { q: "--link 为什么现在不推荐？", opts: ["太慢", "已被自定义网络取代", "会断网", "不支持 TCP"], a: 1,
          why: "官方已把它标为旧特性。" }
      ] },

    { id: "dk6", t: "自己造镜像：Dockerfile",
      what: "Dockerfile 是一份构建说明书，docker build 照着它一层层做出镜像。写好它就能把「环境搭建」变成一条命令。",
      analogy: "Dockerfile 像装修图纸：FROM 是选毛坯房，RUN 是施工，COPY 是搬家具，CMD 是开门营业时默认做的事。",
      points: [
        "FROM 必须是第一条，指定基础镜像。",
        "RUN 在构建时执行并固化成一层；CMD 是容器启动时的默认命令。",
        "EXPOSE 只是声明端口，真正对外还得靠 docker run -p。",
        "多阶段构建（FROM ... AS build）能把编译产物单独拎出来，镜像小很多。"
      ],
      cmds: ["docker build -t 镜像名:TAG .", "FROM 基础镜像", "WORKDIR /app", "COPY 源 目标", "RUN 命令", "CMD [\"可执行\",\"参数\"]", "EXPOSE 80", "ENV 键=值"],
      try: "mkdir -p ~/lab/docker && cd ~/lab/docker && printf 'FROM nginx:alpine\\nCOPY index.html /usr/share/nginx/html/index.html\\n' > Dockerfile && echo '<h1>study</h1>' > index.html && cat Dockerfile",
      quiz: [
        { q: "Dockerfile 里哪条指令必须是第一条？", opts: ["RUN", "COPY", "FROM", "CMD"], a: 2,
          why: "FROM 指定基础镜像，是构建的起点。" },
        { q: "EXPOSE 80 写上之后外面就能访问 80 端口了吗？", opts: ["能", "不能，还要 docker run -p 映射", "要看镜像", "只在容器内生效"], a: 1,
          why: "EXPOSE 只是声明，不做端口转发。" }
      ] }
  ]},

  { subj: "aws", name: "AWS", items: [
    { id: "aw1", t: "云是什么，区域和可用区",
      what: "云就是把别人的服务器按小时租给你用。区域（Region）是一个地理大区，可用区（AZ）是区域内互相隔离的独立机房。",
      analogy: "区域像城市，可用区像城市里不同片区的变电站。一个片区停电，另一个片区照常供电——这就是高可用的基础。",
      points: [
        "比赛基本固定用 us-east-1，命令里用 --region 指定。",
        "一个区域里有多个可用区，可用区之间网络互通但故障隔离。",
        "跨可用区部署是「高可用」的第一道门槛。",
        "aws configure 配好 AK/SK 和默认区域，之后就不用每次都写 --region。"
      ],
      cmds: ["aws configure", "aws configure list", "aws sts get-caller-identity", "aws ec2 describe-availability-zones", "--region us-east-1"],
      try: "aws sts get-caller-identity && aws ec2 describe-availability-zones --output table",
      quiz: [
        { q: "「高可用」最基本的一步是什么？", opts: ["买更大的机器", "把资源部署到多个可用区", "多装几个软件", "每天重启"], a: 1,
          why: "单可用区挂了服务就中断，多可用区才能容灾。" },
        { q: "aws configure list 的作用？", opts: ["列出所有服务", "看当前用的凭证和区域", "删除配置", "列出区域"], a: 1,
          why: "排查「为什么命令发到了别的区」时第一眼看它。" }
      ] },

    { id: "aw2", t: "VPC、子网与路由表：云上的地基",
      what: "VPC 是你在云上圈的一块私有网络；子网是 VPC 里再切的小网段；路由表决定数据包往哪走。",
      analogy: "VPC 是你盖的小区，子网是小区里的楼，路由表是路牌。Internet 网关是小区大门——只有路牌指向大门的楼才叫公有子网。",
      points: [
        "CIDR 写法：10.0.0.0/16 表示这个网段有 65536 个地址。",
        "公有子网 = 路由表里有 0.0.0.0/0 指向 Internet 网关。",
        "建实例前必须先有 VPC 和子网。",
        "subnet 属于且只属于一个可用区。"
      ],
      cmds: ["aws ec2 create-vpc --cidr-block", "aws ec2 create-subnet", "aws ec2 create-internet-gateway", "aws ec2 attach-internet-gateway", "aws ec2 create-route-table", "aws ec2 create-route", "aws ec2 associate-route-table", "aws ec2 describe-vpcs", "aws ec2 describe-subnets"],
      try: "aws ec2 describe-vpcs --output table",
      quiz: [
        { q: "子网怎么才算「公有子网」？", opts: ["名字里有 public", "路由表有 0.0.0.0/0 指向 Internet 网关", "开了 80 端口", "在 us-east-1a"], a: 1,
          why: "关键在路由，不在名字。" },
        { q: "一个子网能跨多个可用区吗？", opts: ["能", "不能，一个子网只属于一个可用区", "看区域", "只有大网段才行"], a: 1,
          why: "子网是可用区级别的。" }
      ] },

    { id: "aw3", t: "安全组：云上的门卫",
      what: "安全组是实例级别的虚拟防火墙，控制哪些端口、从哪些 IP 能进来（入站）和出去（出站）。",
      analogy: "安全组像小区门卫：默认谁都不让进，你得明确说「80 端口对所有人开放、22 端口只对办公室 IP 开放」。",
      points: [
        "默认入站全拒、出站全放，所以连不上先查安全组。",
        "入站规则要同时给协议、端口、来源 CIDR。",
        "0.0.0.0/0 表示对全公网开放，生产环境慎用。",
        "改安全组立即生效，不用重启实例。"
      ],
      cmds: ["aws ec2 create-security-group", "aws ec2 authorize-security-group-ingress", "aws ec2 revoke-security-group-ingress", "aws ec2 describe-security-groups"],
      try: "aws ec2 describe-security-groups --output table",
      quiz: [
        { q: "网页打不开但服务在机器上正常监听，最先怀疑什么？", opts: ["磁盘满", "安全组没放行 80 端口", "镜像不对", "区域选错"], a: 1,
          why: "这是云上最常见的「能 ping 通但访问不了」原因。" },
        { q: "0.0.0.0/0 是什么意思？", opts: ["本机", "整个 VPC", "全公网", "私有网段"], a: 2,
          why: "它代表任意来源 IP。" }
      ] },

    { id: "aw4", t: "EC2：云主机",
      what: "EC2 就是云上的虚拟机，你选镜像（AMI）、规格、密钥对、网络和安全组，它几分钟就给你一台能 SSH 的机器。",
      analogy: "AMI 是预装好系统的装机盘，实例规格是选配（几核几 G），密钥对是进门钥匙——私钥丢了就进不去门了。",
      points: [
        "run-instances 是创建实例；describe-instances 是查。",
        "密钥对创建时要立刻保存私钥，之后再也拿不到。",
        "打标签（Name）既是规范也是比赛评分点。",
        "stop 只是关机保留磁盘，terminate 才是销毁。"
      ],
      cmds: ["aws ec2 run-instances", "aws ec2 describe-instances", "aws ec2 start-instances --instance-ids", "aws ec2 stop-instances --instance-ids", "aws ec2 terminate-instances --instance-ids", "aws ec2 create-key-pair --key-name", "aws ec2 create-tags --resources --tags", "aws ec2 describe-images --owners amazon --filters"],
      try: "aws ec2 describe-images --owners amazon --filters \"Name=name,Values=al2023-ami-*\" --query 'Images[0].ImageId' --output text",
      quiz: [
        { q: "stop-instances 和 terminate-instances 的区别？", opts: ["没区别", "stop 关机保留磁盘，terminate 销毁", "stop 销毁，terminate 关机", "stop 更快"], a: 1,
          why: "terminate 会连根卷一起删（默认）。" },
        { q: "创建密钥对后私钥什么时候能再拿到？", opts: ["随时", "只能在创建那一刻保存一次", "从控制台重下", "找客服"], a: 1,
          why: "AWS 只在创建时返回一次私钥。" }
      ] },

    { id: "aw5", t: "S3：对象存储",
      what: "S3 是存文件的服务，没有目录概念，只有「桶（bucket）+ 键（key）」。它天然高可用、几乎无限容量。",
      analogy: "S3 像一个巨大的寄存柜：桶是柜区，键是柜门编号，文件是里面放的东西。存进去之后可以直接给个链接让人下载。",
      points: [
        "桶名全球唯一；mb 建桶，cp 传下载，sync 增量同步，rm 删。",
        "sync 加 --delete 会删掉桶里多余文件，慎用。",
        "要开静态网站，先关掉「阻止公开访问」再挂桶策略。",
        "presign 能生成带有效期的临时下载链接。"
      ],
      cmds: ["aws s3 mb s3://桶名", "aws s3 ls", "aws s3 cp 本地 s3://桶/", "aws s3 sync 目录 s3://桶 --delete", "aws s3 rm s3://桶/ --recursive", "aws s3 presign s3://桶/对象 --expires-in", "aws s3 website s3://桶 --index-document"],
      try: "aws s3 ls && aws s3 ls s3://lab-bucket/",
      quiz: [
        { q: "aws s3 sync 加 --delete 会做什么？", opts: ["删除桶", "删掉桶里本地已不存在的文件", "清空本地目录", "什么都不做"], a: 1,
          why: "让桶和本地目录完全一致，本地没有的会被删。" },
        { q: "桶策略挂上去了但还是 403，最可能忘了什么？", opts: ["忘了建桶", "忘了关「阻止公开访问」", "忘了传文件", "忘了设区域"], a: 1,
          why: "默认开启的阻止公开访问会压过桶策略。" }
      ] },

    { id: "aw6", t: "高可用三件套：负载均衡、弹性伸缩、RDS",
      what: "ELB 把流量分给多台机器；ASG 按负载自动加减机器；RDS 是托管数据库。它们合起来才是完整的高可用架构。",
      analogy: "ELB 是前台接待，把客人分给空闲的店员；ASG 是排班经理，忙时多叫几个人；RDS 是请专业公司管的账本，不用自己操心。",
      points: [
        "ALB 需要至少两个可用区的子网，否则不满足高可用。",
        "目标组健康检查失败，流量就不会发过去——502 先查它。",
        "ASG 的三个数：最小、最大、期望。",
        "RDS 开多可用区（--multi-az）才是高可用，单实例不是。"
      ],
      cmds: ["aws elbv2 create-load-balancer", "aws elbv2 create-target-group", "aws elbv2 register-targets", "aws elbv2 create-listener", "aws elbv2 describe-target-health", "aws autoscaling create-auto-scaling-group", "aws autoscaling set-desired-capacity", "aws rds create-db-instance", "aws rds modify-db-instance --multi-az"],
      try: "aws elbv2 describe-load-balancers --output table",
      quiz: [
        { q: "网站返回 502，后端机器上服务是好的，先查什么？", opts: ["安全组和目标组健康检查", "磁盘空间", "镜像版本", "域名解析"], a: 0,
          why: "502 通常是 ELB 到后端不通：安全组、健康检查、端口。" },
        { q: "RDS 怎么才算高可用？", opts: ["买大规格", "开启多可用区 --multi-az", "每天备份", "加读副本"], a: 1,
          why: "多可用区会在另一个 AZ 同步 standby，主库故障自动切换。" }
      ] },

    { id: "aw7", t: "IAM 与 CloudWatch：谁能做什么、机器现在怎样",
      what: "IAM 管身份和权限（用户、角色、策略）；CloudWatch 管监控和告警（指标、日志、报警）。",
      analogy: "IAM 是公司门禁卡系统：给谁发卡、卡能开哪些门。CloudWatch 是中控室的监控大屏，指标异常就拉响警报。",
      points: [
        "给 EC2 访问 S3，正确做法是挂 IAM 角色，而不是把 AK/SK 写进机器。",
        "排查「没权限」第一步永远是 sts get-caller-identity 确认你是谁。",
        "告警三要素：指标、阈值、连续几个周期。",
        "角色要挂到实例上，必须经过「实例配置文件」这座桥。"
      ],
      cmds: ["aws iam create-user", "aws iam attach-user-policy", "aws iam create-role", "aws iam attach-role-policy", "aws iam create-instance-profile", "aws cloudwatch put-metric-alarm", "aws cloudwatch describe-alarms", "aws cloudwatch get-metric-statistics"],
      try: "aws iam list-users --output table && aws cloudwatch describe-alarms --output table",
      quiz: [
        { q: "EC2 上的程序要读写 S3，最推荐的做法？", opts: ["把 AK/SK 写进代码", "给实例挂 IAM 角色", "用 root 账号", "开公网读"], a: 1,
          why: "角色自动轮换凭证，不落盘，最安全。" },
        { q: "命令报 AccessDenied，第一步该做什么？", opts: ["重试", "sts get-caller-identity 确认身份", "换区域", "删策略"], a: 1,
          why: "先搞清楚「我是谁」，才知道是哪个策略没给够。" }
      ] }
  ]},

  { subj: "sql", name: "SQL", items: [
    { id: "sq1", t: "数据库、表、行、列",
      what: "数据库是存放数据的仓库，里面一张张表就是结构化的数据表：每一行是一条记录，每一列是一个字段。",
      analogy: "库像档案室，表像档案柜里的一本表格，行是表格里的一行，列是表头那一格。DESC 就是看一眼表头。",
      points: [
        "SHOW DATABASES / USE / SHOW TABLES / DESC 是进门四件套。",
        "每张表最好有一个自增主键 id。",
        "字段类型要选对：数字用 INT/ DECIMAL，文本用 VARCHAR，日期用 DATE。",
        "SQL 语句以分号结尾，关键字习惯大写。"
      ],
      cmds: ["SHOW DATABASES;", "USE lab;", "SHOW TABLES;", "DESC 表名;", "CREATE TABLE 表名 (字段 类型 约束);", "PRIMARY KEY", "AUTO_INCREMENT", "NOT NULL"],
      try: "SHOW TABLES; DESC students;",
      quiz: [
        { q: "想看 students 表有哪些字段和类型，用哪条？", opts: ["SELECT * FROM students;", "DESC students;", "SHOW TABLES;", "USE students;"], a: 1,
          why: "DESC（describe）看结构，SELECT 看数据。" },
        { q: "自增主键一般怎么写？", opts: ["id INT PRIMARY KEY AUTO_INCREMENT", "id VARCHAR(20)", "id INT NULL", "id TEXT"], a: 0,
          why: "主键 + 自增是最标准的写法。" }
      ] },

    { id: "sq2", t: "查数据：SELECT 与 WHERE",
      what: "SELECT 是「我要看哪些列」，FROM 是「从哪张表」，WHERE 是「只要满足条件的行」。",
      analogy: "SELECT 像点菜（要哪些菜），FROM 是选哪家店，WHERE 是加备注（不要香菜）。",
      points: [
        "SELECT * 是全列，生产环境尽量写清列名。",
        "字符串条件要用单引号：city = '潍坊'。",
        "AND / OR / IN / BETWEEN / LIKE 是最常用的条件组合。",
        "判断空值必须用 IS NULL，写 = NULL 永远不成立。"
      ],
      cmds: ["SELECT * FROM 表;", "SELECT 列1, 列2 FROM 表;", "WHERE 条件", "AND / OR", "IN (值1, 值2)", "BETWEEN a AND b", "LIKE '%关键词%'", "IS NULL / IS NOT NULL", "DISTINCT", "AS 别名"],
      try: "SELECT name, city, score FROM students WHERE city='潍坊' AND score>80;",
      quiz: [
        { q: "WHERE score = NULL 会查出什么？", opts: ["所有空值行", "什么都查不出", "报语法错", "查所有行"], a: 1,
          why: "NULL 不能用等号比较，必须写 IS NULL。" },
        { q: "LIKE '张%' 里的 % 表示什么？", opts: ["一个字符", "任意多个字符", "必须是数字", "结尾符"], a: 1,
          why: "% 匹配任意长度字符，_ 才匹配恰好一个。" }
      ] },

    { id: "sq3", t: "排序与分页：ORDER BY 和 LIMIT",
      what: "ORDER BY 决定结果怎么排，LIMIT 决定只取多少条。两者常一起用，是「取前几名」「做分页」的标准写法。",
      analogy: "ORDER BY 是按成绩排名次，LIMIT 是只念前三名。分页就是「从第 6 名开始念 5 个」。",
      points: [
        "默认升序 ASC，DESC 才是降序。",
        "多列排序：先按第一列，相同再按第二列。",
        "LIMIT n 取前 n 条；LIMIT 偏移, 条数 做分页，偏移从 0 开始。",
        "取最大值那条：ORDER BY 某列 DESC LIMIT 1。"
      ],
      cmds: ["ORDER BY 列;", "ORDER BY 列 DESC;", "ORDER BY 列1, 列2 DESC;", "LIMIT n;", "LIMIT 偏移, 条数;", "ORDER BY ... LIMIT 1;"],
      try: "SELECT name, score FROM students ORDER BY score DESC LIMIT 3;",
      quiz: [
        { q: "LIMIT 5, 5 是什么意思？", opts: ["取 5 条重复 5 次", "从第 6 行开始取 5 条", "取前 5 条", "跳过 5 条取 5 条但从第 5 行算"], a: 1,
          why: "偏移从 0 开始算，所以 5 表示跳过前 5 行。" },
        { q: "想拿成绩最高的那一个学生，怎么写最省事？", opts: ["ORDER BY score DESC LIMIT 1", "WHERE score = MAX(score)", "LIMIT 1", "ORDER BY score LIMIT 1"], a: 0,
          why: "降序取第一条即可。" }
      ] },

    { id: "sq4", t: "统计：聚合函数与分组",
      what: "COUNT/SUM/AVG/MAX/MIN 把多行压成一个值；GROUP BY 把行按某列分成若干组，每组算一个值。",
      analogy: "聚合像把一沓发票算成总额；分组像先按部门把发票分堆，再分别算每个部门的总额。",
      points: [
        "COUNT(*) 数行数；COUNT(列) 数非空值个数。",
        "GROUP BY 之后，SELECT 里只能出现分组列和聚合函数。",
        "HAVING 筛组，WHERE 筛行——顺序上 WHERE 在前、HAVING 在后。",
        "统计不同值的个数用 COUNT(DISTINCT 列)。"
      ],
      cmds: ["COUNT(*)", "SUM(列)", "AVG(列)", "MAX(列) / MIN(列)", "GROUP BY 列", "HAVING 条件", "COUNT(DISTINCT 列)", "ROUND(x, 2)"],
      try: "SELECT city, COUNT(*) AS 人数, AVG(score) AS 均分 FROM students GROUP BY city;",
      quiz: [
        { q: "想筛掉「人数少于 2 的城市」，条件该写在哪？", opts: ["WHERE", "HAVING", "ORDER BY", "LIMIT"], a: 1,
          why: "这是对分组后的结果筛选，必须用 HAVING。" },
        { q: "SELECT city, name FROM students GROUP BY city; 有什么问题？", opts: ["语法错", "name 不在分组列里也不在聚合函数里，结果不确定", "没问题", "会报错 1055"], a: 1,
          why: "MySQL 严格模式下会直接报 1055 错误。" }
      ] },

    { id: "sq5", t: "多表：JOIN 是什么",
      what: "关系数据库把数据拆在多张表里，JOIN 按关联条件把它们重新拼起来。",
      analogy: "JOIN 像把两张表格按学号对齐后粘在一起。INNER JOIN 只留两边都有的行，LEFT JOIN 左边全留、右边缺的填空。",
      points: [
        "ON 后面写关联条件，通常是外键对主键。",
        "多表查询一定要给表起别名，否则列名会歧义。",
        "LEFT JOIN 常用来找「左边有、右边没有」的行（配合 IS NULL）。",
        "三表联查就是再 JOIN 一张，条件别漏。"
      ],
      cmds: ["JOIN ... ON", "LEFT JOIN ... ON", "表别名", "子查询（标量）", "子查询（IN）", "EXISTS", "三表联查"],
      try: "SELECT s.name, c.title, e.grade FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id LIMIT 5;",
      quiz: [
        { q: "想找出「没选任何课的学生」，该用哪种连接？", opts: ["INNER JOIN", "LEFT JOIN 配合 IS NULL", "RIGHT JOIN", "UNION"], a: 1,
          why: "左连接保留全部学生，选课表那边是 NULL 的就是没选课。" },
        { q: "多表查询时最常见的报错是什么？", opts: ["语法错", "列名歧义（Column is ambiguous）", "权限不足", "连接超时"], a: 1,
          why: "两张表都有 id 列时不加表名就会歧义。" }
      ] },

    { id: "sq6", t: "改数据与事务",
      what: "INSERT 增、UPDATE 改、DELETE 删；事务保证一组操作要么全成功、要么全回滚。",
      analogy: "事务像转账：扣钱和加钱必须同时成功，否则整笔撤销，不然钱就凭空消失了。",
      points: [
        "UPDATE 和 DELETE 不写 WHERE 就是全表操作——这是最危险的事故来源。",
        "写条件前先用同样的 WHERE 跑一遍 SELECT 确认范围。",
        "BEGIN 开事务，COMMIT 提交，ROLLBACK 回滚。",
        "TRUNCATE 清空表比 DELETE 快，但不可回滚。"
      ],
      cmds: ["INSERT INTO 表 (列) VALUES (值);", "INSERT 多行", "UPDATE 表 SET 列=值 WHERE 条件;", "DELETE FROM 表 WHERE 条件;", "BEGIN; / COMMIT; / ROLLBACK;", "TRUNCATE TABLE 表名;"],
      try: "INSERT INTO students (name,class,city,score) VALUES ('练习生','高一1班','潍坊',99); SELECT * FROM students WHERE name='练习生';",
      quiz: [
        { q: "UPDATE students SET score=100; 忘了写 WHERE 会怎样？", opts: ["只改一行", "全表所有人的成绩都被改成 100", "报错", "什么都不改"], a: 1,
          why: "没有 WHERE 就是全表更新。" },
        { q: "事务里发现算错了，怎么撤销？", opts: ["DELETE", "ROLLBACK", "COMMIT", "TRUNCATE"], a: 1,
          why: "ROLLBACK 撤销本次事务内的所有改动。" }
      ] }
  ]}
];
