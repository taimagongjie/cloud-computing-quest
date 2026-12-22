# 故障答案 · 别提前看

先写完你的四行日记，再往下翻。

---

<br><br><br><br><br><br>

## 故障 1 · 后端 A 掉线

**现象**：18080 只返回 WEB 2，但从没出现过 WEB 1。

**第一反应通常是**：Nginx 配置坏了。

**真正原因**：`docker stop lc-web1`，容器没了。Nginx 连不上会把它摘除，剩下的一台照常服务——所以**服务仍然可用**，这正是负载均衡的意义。

**怎么一眼看出来**
```
docker ps                              # 看 lc-web1 在不在
curl -s http://127.0.0.1:18080/ | grep WEB   # 连续两次看是否恒定一台
```

**这题考的是**：区分"服务降级"和"服务不可用"。少一台后端不是故障，是设计里预期会发生的事。

**修复**：`docker start lc-web1 && docker restart lc-nginx`

---

## 故障 2 · Nginx 上游端口写错（80 → 81）

**现象**：18080 直接返回 502 Bad Gateway。

**第一反应通常是**：后端挂了。

**真正原因**：upstream 写的是 `web1:81`，但 httpd 监听 80。连接被拒绝。

**怎么一眼看出来**
```
docker exec lc-nginx nginx -T | grep -A3 upstream    # 看实际用的端口
docker logs lc-nginx --tail 5                         # 会看到 connect() failed
```

**502 与 504 的区别**（面试和比赛都爱问）
- 502 Bad Gateway：连上了，但对方返回了无效响应，或连接被拒绝
- 504 Gateway Timeout：连上了，但等太久没回应

**修复**：把 81 改回 80，`docker restart lc-nginx`

---

## 故障 3 · Redis 停止

**现象**：6379 端口连不上。

**第一反应通常是**：端口被占用 / 防火墙。

**真正原因**：容器停了。**注意：这种情况 Nginx 和网页都还正常**，因为这条链路上没人依赖 Redis。

**怎么一眼看出来**
```
docker ps -a | findstr redis
```

**这题考的是**：判断"这个组件到底谁在用"。如果业务没用到 Redis，它挂了就不该影响主流程——反过来，如果你发现网页挂了，却先怀疑 Redis，说明你不清楚链路。

**修复**：`docker start lc-redis`

---

## 故障 4 · MySQL 停止

**现象**：3306 连不上，`Connection refused`。

**真正原因**：容器停了。

**怎么一眼看出来**
```
docker ps -a | findstr mysql
docker logs lc-mysql --tail 20      # 如果是启动失败，这里会写原因
```

**"Connection refused" v1s "Connection timed out"**
- refused：机器活着，端口没开或进程没监听
- timeout：包发出去了但没回，通常是防火墙丢了或者地址错

**修复**：`docker start lc-mysql`

---

## 故障 5 · Nginx 超时配置 + zone 被删

**现象**：18080 能返回，但变慢；而且不再轮询，一直打同一台。

**真正原因**：两处同时被改
1. `proxy_read_timeout` 从 5s 改成 1s —— 后端稍慢就断开重试，表现为变慢
2. `zone backend 64k;` 被删 —— 每个 worker 独立计数，多核下永远打第一台

**怎么一眼看出来**
```
docker exec lc-nginx nginx -T | grep -E "zone|timeout"
docker logs lc-nginx --tail 10        # 会看到 upstream timed out
```

**这题考的是**：一个现象可能对应多个原因叠加。只修一个，问题还在。

**修复**：把 zone 加回去、timeout 改回 5s，`docker restart lc-nginx`

---

## 通用排查顺序（背下来）

```
1. 进程在不在      docker ps / systemctl status
2. 端口通不通      telnet / Test-NetConnection
3. 有没有报错日志  docker logs / journalctl / nginx error.log
4. 配置对不对      nginx -T / 看实际生效值，不是看文件
5. 依赖通不通      从容器内部去 ping 上游，而不是从宿主机
```

第 4 步和第 5 步是分水岭。新手看文件，老手看"实际生效的配置"和"从对方角度看通不通"。