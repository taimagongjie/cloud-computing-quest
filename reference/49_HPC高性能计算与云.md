# HPC 高性能计算与云（2026，ELI5）

## 1. 什么是 HPC
**ELI5**：像超级计算机集群。把成千上万台电脑连起来，并行计算，解决单台电脑算不过来的问题（天气预报、分子模拟、AI 训练）。

## 2. HPC 云平台 (2026)
| 平台 | 厂商 | 特点 |
|---|---|---|
| **AWS ParallelCluster** | AWS | SLURM/PBS 集群管理，EC2 高性能实例 |
| **Azure HPC** | Azure | CycleCloud、Batch、ND/NC 系列 GPU |
| **GCP HPC** | GCP | Batch、Slurm、C2/C3 实例、TPU |
| **Oracle OCI HPC** | Oracle | 裸金属、RDMA、高性价比 |
| **AceCloud** | 第三方 | HPC 云平台聚合 |

## 3. HPC vs 云通用计算
| 维度 | 通用云计算 | HPC |
|---|---|---|
| 工作负载 | Web/数据库/API | 模拟/训练/渲染/仿真 |
| 并行度 | 水平扩展（多实例） | 并行计算（MPI/OpenMP） |
| 网络 | 标准以太网 | InfiniBand/RDMA/高速互联 |
| 存储 | 对象/块存储 | 并行文件系统 (Lustre/GPFS) |
| 调度 | K8s/ASG | SLURM/PBS/Torque |
| 计费 | 按实例/时间 | 按节点/小时 |

## 4. HPC 云架构
- **计算节点**：高 CPU/GPU/RDMA 实例。
- **调度器**：SLURM/PBS，作业队列管理。
- **并行文件系统**：Lustre、GPFS、BeeGFS，高吞吐共享存储。
- **网络**：InfiniBand、EFA (AWS)、RDMA。
- **容器**：Singularity/Apptainer（HPC 容器，不同于 Docker）。

## 5. 云 HPC 最佳实践
- **Spot/竞价实例**：HPC 任务容错，用 Spot 省钱 70%。
- **自动扩缩**：集群按需扩容/缩容。
- **数据局部性**：计算靠近数据，减少传输。
- **检查点 (Checkpoint)**：长任务定期保存状态，防故障。
- **容器化**：Singularity 容器保证环境一致性。
- **成本优化**：Reserved/Savings Plans + Spot 混合。

## 6. HPC 应用场景
- **AI/ML 训练**：大模型训练（GPU 集群）。
- **科学模拟**：气候、分子动力学、流体力学。
- **金融**：风险计算、期权定价。
- **基因组学**：测序、分析。
- **渲染**：影视特效、游戏资产。
- **工程仿真**：CFD、FEA、CAE。

## 7. HPC 学习路径
1. Linux 基础 + SSH。
2. 并行编程（MPI/OpenMP）。
3. 集群管理（SLURM）。
4. 云 HPC 平台（AWS ParallelCluster/Azure CycleCloud）。
5. 容器化（Singularity）。
6. 性能优化（Profiling、调优）。

## 8. 学习资源
- SC26：Supercomputing Conference 2026 (Chicago)
- Strategic Market Research：Cloud HPC Market Report 2026
- Mordor Intelligence：Cloud HPC Market Size 2026
- acecloud.ai：Best HPC Cloud Platforms 2026
- azuraconsultancy.com：HPC Infrastructure 2026
- The Business Research Company：HPC Market Report 2026
- AWS ParallelCluster 文档
- Azure CycleCloud 文档
- GCP Batch 文档
- Oracle OCI HPC 文档
- Singularity/Apptainer：https://apptainer.org/
- SLURM：https://slurm.schedmd.com/
- OpenMPI：https://www.open-mpi.org/
