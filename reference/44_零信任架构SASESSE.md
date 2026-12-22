# 零信任架构：SASE / SSE / ZTNA（2026，ELI5）

## 1. 什么是零信任
**ELI5**：传统安全是"城堡+护城河"——inside 就信任。零信任是"每道门都要验身份证"——无论 inside/outside，每次访问都验证身份、设备、上下文，持续评估。

## 2. NIST 800-207 零信任原则
- **永不信任，始终验证**：每次请求都认证授权。
- **最小权限**：只给必要权限。
- **假设已被攻破**：设计时假设攻击者已在内网。
- **微分段**：网络细粒度隔离。
- **持续监控**：实时评估风险。

## 3. SASE (Secure Access Service Edge)
**ELI5**：把网络和安全合并成一个云服务。用户无论在哪，都能安全、快速地访问应用。

### 3.1 SASE = SD-WAN + SSE
- **SD-WAN**：智能网络，多链路聚合，自动选路。
- **SSE (Security Service Edge)**：云安全服务栈。

### 3.2 SSE 核心组件
- **ZTNA (Zero Trust Network Access)**：基于身份的访问控制，替代 VPN。
- **SWG (Secure Web Gateway)**：Web 流量过滤、防恶意软件。
- **CASB (Cloud Access Security Broker)**：云应用安全、DLP、影子 IT 发现。
- **FWaaS (Firewall as a Service)**：云防火墙。
- **RBI (Remote Browser Isolation)**：浏览器隔离，防恶意代码。

## 4. SASE vs SSE vs ZTNA
| 概念 | 范围 | 核心 |
|---|---|---|
| ZTNA | 最小单位 | 基于身份的访问控制，替代 VPN |
| SSE | 安全层 | ZTNA + SWG + CASB + FWaaS |
| SASE | 完整架构 | SD-WAN + SSE |

## 5. 零信任架构组件
- **身份提供者 (IdP)**：Okta、Azure AD (Entra ID)、Google Workspace。
- **设备信任**：MDM、设备 posture 检查。
- **策略引擎**：OPA、Azure Conditional Access。
- **微分段**：NetworkPolicy、Service Mesh mTLS。
- **持续评估**：UEBA、异常检测。

## 6. 零信任实施步骤
1. **身份**：统一 IdP，MFA，SSO。
2. **设备**：设备注册、posture 检查。
3. **网络**：ZTNA 替代 VPN，微分段。
4. **应用**：应用级访问控制，CASB。
5. **数据**：DLP、加密、分类。
6. **监控**：UEBA、SIEM、持续评估。

## 7. 云厂商零信任方案
- **AWS**：IAM、VPC、Security Groups、Network Firewall、PrivateLink。
- **Azure**：Entra ID、Conditional Access、Azure Firewall、Private Link。
- **GCP**：Identity-Aware Proxy (IAP)、VPC Service Controls、BeyondCorp。
- **第三方**：Zscaler、Cloudflare Access、Palo Alto Prisma Access。

## 8. 学习资源
- NIST SP 800-207：Zero Trust Architecture
- Guptadeepak：Zero Trust Architecture Explained 2026
- Microsoft Learn：Secure networks with SASE, Zero Trust, and AI
- HCLTech：How SASE, SSE and Zero Trust Work Together
- Cybersecurity Insiders：Zero Trust Security Report 2026
- Cisco Press：SSE, SASE, and Zero Trust
- Zscaler：SSE Architecture Explained
- Global Tech Council：Zero Trust Security 2026
- Gray Group Intl：Zero Trust Security Architecture 2026
- oflight.co.jp：Zero Trust Security Implementation Guide 2026
- Decryptiondigest：SASE Architecture 2026
