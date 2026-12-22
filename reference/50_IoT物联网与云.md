# IoT 物联网与云（2026，ELI5）

## 1. 什么是 IoT
**ELI5**：把日常物品（传感器、设备、机器）连到互联网，让它们能收集数据、远程控制、自动决策。云是 IoT 的"大脑"，负责存储、分析、决策。

## 2. IoT 云平台对比 (2026)
| 平台 | 厂商 | 特点 | 状态 |
|---|---|---|---|
| **AWS IoT Core** | AWS | MQTT/HTTP、规则引擎、设备管理、Greengrass 边缘 | 活跃 |
| **Azure IoT Hub** | Azure | 设备孪生、消息路由、DPS 预配、Edge | 活跃 |
| **Google Cloud IoT** | GCP | **已停用**（2023 年 8 月停服） | 已停 |
| **Particle** | 第三方 | 端到端 IoT 平台 | 活跃 |
| **ThingsBoard** | 开源 | 开源 IoT 平台 | 活跃 |

> 注意：Google Cloud IoT Core 已于 2023 年 8 月停服，GCP 用户需迁移到第三方或自建方案。

## 3. IoT 云架构
```
设备层 (传感器/执行器)
    ↓ MQTT/HTTP/CoAP
边缘层 (Greengrass/IoT Edge)
    ↓
云平台 (IoT Core/IoT Hub)
    ↓ 规则引擎/路由
数据层 (S3/Blob/BigQuery)
    ↓
分析层 (Kinesis/Stream Analytics/Dataflow)
    ↓
应用层 (Dashboard/Alert/控制)
```

## 4. 核心组件
- **设备管理**：注册、认证、OTA 更新、设备孪生 (Device Twin)。
- **消息代理**：MQTT、AMQP、HTTP，设备到云的通信。
- **规则引擎**：路由消息到不同服务（Lambda、Kinesis、SQS）。
- **边缘计算**：AWS Greengrass、Azure IoT Edge，在设备本地运行逻辑。
- **安全**：设备证书 (X.509)、TLS、设备身份管理。

## 5. IoT 协议
| 协议 | 特点 | 适合 |
|---|---|---|
| **MQTT** | 轻量、发布-订阅、低带宽 | 传感器数据上报 |
| **HTTP/REST** | 通用、易于调试 | 配置、管理 |
| **CoAP** | 超轻量、UDP | 超低功耗设备 |
| **AMQP** | 可靠、消息队列 | 企业集成 |
| **LwM2M** | 设备管理标准 | 设备预配/更新 |

## 6. IoT 安全最佳实践
- **设备身份**：X.509 证书或 TPM 芯片。
- **传输加密**：TLS 1.2+。
- **最小权限**：每设备仅访问必要主题。
- **OTA 更新**：签名验证、灰度发布、回滚。
- **网络隔离**：VPC、PrivateLink、边缘防火墙。
- **监控**：设备上线/离线告警、异常行为检测。

## 7. IoT 应用场景
- **工业 IoT**：工厂设备监控、预测性维护。
- **智慧城市**：交通、环境、能源管理。
- **智能家居**：照明、安防、温控。
- **医疗 IoT**：远程监护、设备追踪。
- **农业 IoT**：土壤监测、灌溉控制。
- **汽车 IoT**：车联网、OTA 更新。

## 8. 学习资源
- Medium：AWS IoT Core vs Azure IoT Hub vs Google Cloud IoT (2026)
- Digilogic Infocom：AWS vs Azure vs GCP IoT Platforms 2026
- Zealous System：AWS IoT vs Azure IoT vs Google Cloud IoT
- MDPI：A Comprehensive Evaluation of IoT Cloud Platforms
- tutorials.dodatech.com：IoT Cloud Platforms (AWS IoT, Azure IoT, GCP IoT)
- uabit.com：IoT Cloud Platforms Overview
- Seta International：AWS IoT vs Azure vs Google Cloud Platform Comparison
- codazz.com：IoT App Development Guide 2026
- AWS IoT 文档：https://docs.aws.amazon.com/iot/
- Azure IoT 文档：https://learn.microsoft.com/azure/iot/
- Google Cloud IoT 替代方案：第三方 (Particle、ThingsBoard)
- MQTT 协议：https://mqtt.org/
- CoAP 协议：RFC 7252
