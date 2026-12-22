# 04 · DeepRacer 攻略：3 天进阶路线

> 适用：AWS DeepRacer / DeepRacer Student League / 企业联赛。核心资源先收藏：
> - https://github.com/caroso1222/awesome-deepracer （资源总目录，必看）
> - https://github.com/aws-deepracer-community/deepracer-educational-resources （社区教育合集）
> - https://github.com/aws-deepracer-community （日志分析工具 DREM 等全家桶）

## Day 1：跑通全流程

1. 注册 https://studentleague.awsdeepracer.com（学生免费）或 https://aws.amazon.com/deepracer/
2. 选一条新手赛道（如 2022 Championship 赛道），**先训练一个默认模型**（1-2 小时，目的只是熟悉流程）
3. 提交到 Virtual Race，体会「评估」「完赛率」「单圈时间」三个指标
4. 阅读：奖励函数有哪些参数——官方文档 Reward Function Input Parameters

## Day 2：换模板奖励函数（从「能跑」到「能看」）

### 铁律（违反任何一条 = 白训）

1. **reward 必须恒 > 0**：PPO 对负奖励极其敏感，微小负值就会策略退化（社区实测结论）
2. **先保证完赛，再提速度**：完赛率 <95% 之前不要激进调速度
3. **过拟合预警**：模拟器完赛率 >95% 但总在同一个弯道失误 → 泛化差，奖励函数太贴特定赛道
4. 用 **waypoints 分段**而不是全程一个公式：直道给速度奖励、弯道给方向奖励

### 模板（可直接改）

```python
import math

def reward_function(params):
    track_width = params['track_width']
    distance_from_center = params['distance_from_center']
    speed = params['speed']
    steering_angle = params['steering_angle']      # [-30, 30]
    waypoints = params['waypoints']
    closest = params['closest_waypoints']
    heading = params['heading']

    # 1) 居中奖励：离中心线越近越高
    marker = 0.1 * track_width
    if distance_from_center <= marker:
        reward = 1.0
    elif distance_from_center <= 2 * marker:
        reward = 0.5
    else:
        reward = 1e-3   # 别给 0，更别给负数

    # 2) 航向奖励：车头朝向 vs 赛道方向
    prev_pt = waypoints[closest[0]]
    next_pt = waypoints[closest[1]]
    track_dir = math.degrees(math.atan2(next_pt[1] - prev_pt[1],
                                        next_pt[0] - prev_pt[0]))
    diff = abs(track_dir - heading) % 360
    if diff > 180:
        diff = 360 - diff
    if diff > 30:               # 偏角过大
        reward *= 0.5

    # 3) 速度奖励：直道快、弯道稳（乘法叠加）
    reward *= speed / params['max_speed']

    # 4) 抑制画龙：大转角轻微惩罚（仍是正数）
    if abs(steering_angle) > 20:
        reward *= 0.8

    return float(reward)
```

进阶方向（社区高分套路）：按 waypoints 索引给分段目标速度（弯道限速、直道全速）→ 参考 CSDN 系列教程「航点分析优化奖励函数」「Ace Speedway 赛道解析」；数学原理版：https://blog.csdn.net/weixin_29775479/article/details/161758774

### 超参速查（默认够用，进阶再动）

| 超参 | 起点 | 说明 |
|---|---|---|
| Learning rate | 0.0003 | 大了震荡、小了学不动 |
| Batch size | 64 | — |
| Training epochs | 10 | — |
| Entropy | 0.01 | 探索度，前期 0.01-0.02 |
| Discount factor | 0.9-0.999 | 越大越「看长远」 |
| Loss type | MSE / Huber | Huber 更稳 |

## Day 3：用数据说话（社区选手与新手拉开差距的地方）

1. **日志分析**：把训练日志丢进社区工具（deepracer-community 的 log-analysis SageMaker notebook / DREM），画出每步位置热图、转弯角分布，找到「失分弯道」
2. 针对失分点改奖励函数 → 再训练 2 小时 → 对比单圈时间
3. 学习别人的完整实战复盘：https://github.com/iamv1n/Deepracer （作者 3 年 Student League 经验）https://github.com/TYJUN1201/AWS_DeepRacer_Student_League ｜ 高分项目：https://github.com/henry2-9/AWS-DeepRacer
4. 线下/实车赛前必读：避坑指南（过拟合识别 + 现场分工）——中文社区(builder.aws.com / CSDN)搜「DeepRacer 线下赛避坑」

## 比赛日 Checklist

- [ ] 提前 24h 训练完，留足评估与提交时间（评估排队可能很久）
- [ ] 备份两三个不同激进度的模型，看官方赛道再交哪个
- [ ] 训练成本：Student League 免费；个人账号训练约 $3.5/h，设时长上限
