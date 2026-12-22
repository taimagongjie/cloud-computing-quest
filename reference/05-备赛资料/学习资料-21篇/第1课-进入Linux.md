# 第 1 课 · 进入 Linux，完成你的第一个任务

> 目标：**5 分钟内，独立完成一个 Linux 任务**，建立手感。
> 环境：`linux-lab`（双击 `进入Linux练习.bat`）
> 对应比赛：L1 评分点的基础操作（后续备份脚本、服务配置全靠这些）

---

## 第 1 步：进入 Linux

双击 `进入Linux练习.bat`，看到这样的提示就说明进去了：

```
root@a6d688662d54:~#
```

> 如果还是闪退打不开：按键盘 `Win + R`，输入 `cmd` 回车，在黑窗口里粘贴
> `docker exec -it linux-lab bash` 再回车。

---

## 第 2 步：敲 7 条命令（一条一条敲，每敲一条按回车）

### ① 我是谁？

```bash
whoami
```

看到 `root` —— 说明你是最高权限管理员。比赛里所有操作都靠这个身份。

### ② 我在哪？

```bash
pwd
```

看到 `/root` —— 这是你当前所在的目录（root 用户的家目录）。

### ③ 这里有什么？

```bash
ls
```

列出当前目录的文件。可能是空的，正常。

### ④ 建一个文件夹

```bash
mkdir wodexiangmu
```

`mkdir` = make directory（建目录）。现在你有自己的项目文件夹了。

### ⑤ 进去

```bash
cd wodexiangmu
```

`cd` = change directory（切换目录）。再用 `pwd` 确认一下，你会看到 `/root/wodexiangmu`。

### ⑥ 写一个文件

```bash
echo "我要学会云计算" > note.txt
```

`echo` 把文字打印出来，`>` 把它**写进文件** `note.txt`。

### ⑦ 看文件内容

```bash
cat note.txt
```

屏幕上出现 `我要学会云计算` —— **恭喜，你完成了第一个 Linux 任务。**

---

## 第 3 步：验收

能完整做出下面这一串，就说明你已经掌握了 Linux 最核心的 7 个操作：

```bash
whoami          # 我是谁
pwd             # 我在哪
ls              # 有什么
mkdir test      # 建目录
cd test         # 进目录
echo "hi" > a.txt   # 写文件
cat a.txt       # 读文件
```

---

## 为什么这 7 条这么重要

比赛里所有花哨的操作，拆开都是这 7 条的组合：

| 比赛任务 | 拆解后 |
|---|---|
| 写备份脚本 | `mkdir` 建目录 + `tar` 打包 + `echo` 写日志 |
| 配 nginx 网站 | `cd` 到配置目录 + 改文件 + 重启服务 |
| 部署应用 | `mkdir` 放代码 + `echo` 写配置 + 启动 |
| 排错 | `ls` 看文件 + `cat` 看日志 |

**地基打牢，后面全是组合。**

---

## 下一课预告

第 2 课：装虚拟机（VirtualBox + Ubuntu 24.04），因为比赛的评分脚本需要 systemd，容器跑不了。装好后我们做 L1 的第 1 个真实评分点：**把主机名改成 `cloudlab`**。

> 卡住就把屏幕截图发我，我一直在。
