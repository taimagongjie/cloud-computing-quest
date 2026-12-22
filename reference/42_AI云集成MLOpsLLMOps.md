# AI 云集成：MLOps 与 LLMOps（2026，ELI5）

## 1. 什么是 MLOps
**ELI5**：把机器学习模型从"实验室"搬到"工厂"。MLOps = ML + DevOps，让模型训练、部署、监控、更新自动化，像软件工程一样管理 AI。

## 2. ML 生命周期
1. **数据收集与准备**：数据清洗、特征工程。
2. **模型训练**：选择算法、训练、评估。
3. **模型注册**：版本管理、元数据。
4. **模型部署**：端点、批处理、边缘。
5. **监控**：性能漂移、数据漂移、延迟。
6. **更新**：重新训练、A/B 测试、回滚。

## 3. 云 ML 平台对比 (2026)
| 平台 | 厂商 | 特点 | 适合 |
|---|---|---|---|
| **SageMaker** | AWS | 全托管、AutoML、Feature Store、MLOps 工具链 | AWS 生态企业 |
| **Vertex AI** | GCP | TPU/GPU、Gemini 集成、AutoML、Feature Store | GCP 生态、TPU 训练 |
| **Azure ML** | Azure | Azure OpenAI 集成、AutoML、MLOps、企业合规 | Azure/企业生态 |
| **Bedrock** | AWS | 托管基础模型 (Claude/Llama/Titan)，API 调用 | GenAI 应用 |
| **Vertex AI Studio** | GCP | Gemini API、模型 Garden | GenAI 应用 |
| **Azure OpenAI** | Azure | OpenAI 模型托管、企业级安全 | GenAI 应用 |

## 4. MLOps 核心组件
- **Feature Store**：特征存储与复用（SageMaker Feature Store、Vertex AI Feature Store）。
- **Model Registry**：模型版本管理。
- **Pipelines**：训练/评估/部署自动化（Kubeflow、SageMaker Pipelines、Vertex Pipelines）。
- **Model Serving**：实时推理端点、批处理推理。
- **Monitoring**：数据漂移、模型性能、延迟、成本。
- **Governance**：模型审计、合规、偏见检测。

## 5. LLMOps（大语言模型运维）
**ELI5**：MLOps 的 AI 版本，但 LLM 更贵、更不可控，需要额外关注 Token 成本、幻觉、延迟、提示词管理。

### 5.1 LLMOps 核心挑战
- **成本**：Token 计费，长上下文昂贵。
- **延迟**：推理延迟高（秒级）。
- **幻觉**：模型生成虚假信息。
- **安全**：Prompt 注入、数据泄露。
- **版本**：模型版本升级导致行为变化。

### 5.2 LLMOps 最佳实践
- **Prompt 管理**：版本化提示词、A/B 测试。
- **RAG（检索增强生成）**：外部知识库减少幻觉。
- **缓存**：语义缓存减少重复调用。
- **模型路由**：按任务复杂度选择模型（小模型处理简单任务）。
- **Guardrails**：输出过滤、PII 检测、毒性过滤。
- **可观测性**：Token 消耗、延迟、成本、用户反馈。
- **评估**：自动化评估（LLM-as-Judge、基准测试）。

## 6. 云 AI 服务对比 (2026)
| 维度 | AWS | Azure | GCP |
|---|---|---|---|
| 基础模型 | Bedrock (Claude/Llama/Titan) | Azure OpenAI (GPT-4/GPT-4o) | Vertex AI (Gemini) |
| ML 平台 | SageMaker | Azure ML | Vertex AI |
| 训练加速 | Trainium/Inferentia | ND-series GPU | TPU v5p |
| MLOps | SageMaker Pipelines | Azure ML Pipelines | Vertex Pipelines (Kubeflow) |
| Feature Store | SageMaker Feature Store | Azure ML Feature Store | Vertex AI Feature Store |
| GPU/TPU | p5/p4d 实例 | NC/ND 系列 | TPU/GPU |

## 7. MLOps 学习路径
1. Python + ML 基础（scikit-learn、PyTorch/TensorFlow）。
2. 云 ML 平台基础（SageMaker/Vertex AI/Azure ML）。
3. 数据工程（ETL、Feature Store）。
4. CI/CD for ML（模型训练/部署自动化）。
5. 监控与漂移检测。
6. GenAI/LLMOps（RAG、Prompt Engineering、Guardrails）。

## 8. 学习资源
- AWS SageMaker 文档：https://docs.aws.amazon.com/sagemaker/
- Google Vertex AI 文档：https://cloud.google.com/vertex-ai/docs
- Azure ML 文档：https://learn.microsoft.com/azure/machine-learning/
- riddam.github.io：MLOps & AI Production Operations 2026 Guide
- hyscaler.com：MLOps in 2026 Guide
- Machine Learning Mastery：LLMOps Roadmap 2026
- innovativeais.com：MLOps Best Practices 2026
- nicheelab.com：Vertex AI vs SageMaker vs Azure ML 2026
- agilesoftlabs.com：GCP vs AWS for ML Workloads 2026
- katalysttech.com：MLOps on AWS vs Azure vs GCP
- AWS Bedrock 文档
- Google Gemini API 文档
- Azure OpenAI 文档
