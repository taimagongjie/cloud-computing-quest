# Docker 命令速记卡（考前 10 分钟）

## 一句话总纲

**镜像管“包”，容器管“跑”，网络管“通”，卷管“存”，Compose 管“多”，system 管“盘”。**

## 六类对象

| 对象 | 命令 |
|---|---|
| 镜像 | `pull images tag inspect history build commit save load rmi` |
| 容器 | `run ps exec logs stop start restart rm cp top stats inspect pause unpause` |
| 网络 | `network create ls inspect connect disconnect rm` |
| 数据卷 | `volume create ls inspect rm` |
| 编排 | `compose up down ps logs scale exec` |
| 系统 | `system df prune info`、`version`、`events` |

## 高频 12 条

```bash
docker ps -a                      # 看所有容器
docker logs --tail 50 -f 名称      # 看日志
docker exec -it 名称 sh            # 进容器
docker inspect 名称                # 看配置
docker run -d --name n -p 8080:80 镜像
docker run --rm 镜像 echo hi       # 一次性
docker stop 名称 && docker rm 名称  # 停＋删
docker build -t 名字:标签 .
docker tag 源 新名字:标签
docker save 镜像 -o a.tar && docker load -i a.tar
docker system df                  # 看占用
docker compose -p 项目 up -d --scale web=3
```

## run 参数口诀

**d 后台，i 交互，t 终端，rm 退出删；p 端口，e 变量，v 挂载，name 起名；restart 自启，memory／cpus 限资源，network 选网络。**

## Dockerfile 口诀

**FROM 起底，WORKDIR 定目录，COPY 拷文件，RUN 装东西；ENV 设变量，EXPOSE 只是声明，CMD 启动时跑，ENTRYPOINT 固定入口，USER 别用 root，HEALTHCHECK 保健康。**

**RUN 是构建时跑一次，CMD 是每次启动都跑。**

## 排障四步

**先 `ps` 看状态 → 再 `logs` 看报错 → 再 `inspect` 看配置 → 最后 `exec` 进去验证。**

## 五个必背陷阱

1. `EXPOSE` 不发布端口，必须 `-p`。
2. 默认 bridge 没有容器名 DNS，要建自定义网络。
3. `docker rm` 不能删运行中容器，先 `stop` 或加 `-f`。
4. `exec` 里用管道／重定向要写 `sh -c "..."`。
5. `system prune -a --volumes` 会删卷，比赛只删指定对象。

## 比赛映射

| 比赛能力 | Docker 对应 |
|---|---|
| 服务自启 | `--restart unless-stopped` |
| 健康检查 | `--health-cmd` + `inspect .State.Health` |
| 共享日志 | 命名卷／NFS |
| 跨 AZ 互通 | 自定义 network |
| 自动扩容 | `compose --scale` |
| 资源与成本 | `--memory` `--cpus` `system df` |
