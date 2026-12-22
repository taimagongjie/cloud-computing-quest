# WebAssembly 与云（2026，ELI5）

## 1. 什么是 WebAssembly (Wasm)
**ELI5**：一种"通用字节码"。把 C/C++/Rust/Go 等语言编译成 `.wasm` 二进制文件，可以在任何支持 Wasm 的运行时上运行，速度接近原生，比容器更轻量。

## 2. Wasm 云原生优势
- **超轻量**：启动时间微秒级（容器需秒级）。
- **安全沙箱**：默认 deny-by-default，无系统调用。
- **跨平台**：同一二进制跑在任何架构/OS。
- **密度高**：单机运行数千 Wasm 实例。
- **可移植**：浏览器/边缘/云/内核，统一运行时。

## 3. 云原生 Wasm 运行时 (2026)
| 运行时 | 特点 | 适用 |
|---|---|---|
| **Wasmtime** | Bytecode Alliance 参考实现，高性能 | 通用 |
| **WasmEdge** | CNCF 项目，AI/ML 推理、边缘 | 边缘/Serverless |
| **wasmCloud** | CNCF 孵化，云原生 Wasm 平台 | 多云/边缘 |
| **Spin (Fermyon)** | Serverless Wasm 平台 | Serverless |
| **Krustlet** | K8s 上的 Wasm 节点 | K8s 集成 |

## 4. 云原生 Wasm 应用场景
- **边缘函数**：Cloudflare Workers、Fastly Compute@Edge。
- **Serverless**：Fermyon Spin、AWS Lambda (Wasm runtime)。
- **插件系统**：Envoy、Istio、nginx 的 Wasm 插件。
- **AI 推理**：WasmEdge + ONNX/TensorFlow Lite。
- **K8s 工作负载**：Wasm 容器作为轻量替代。

## 5. Wasm vs 容器
| 维度 | 容器 (Docker) | WebAssembly |
|---|---|---|
| 启动时间 | 秒级 | 微秒级 |
| 镜像大小 | MB-GB | KB-MB |
| 安全模型 | Namespace/Cgroups | 沙箱/Deny-by-default |
| 密度 | 数百/节点 | 数千/节点 |
| 生态 | 成熟 (K8s/Docker) | 发展中 |
| 兼容性 | Linux 容器 | 需 Wasm runtime |

## 6. Wasm 云标准
- **WASI (WebAssembly System Interface)**：系统调用标准。
- **Component Model**：组件化、接口类型。
- **OCI 镜像**：Wasm 可打包为 OCI 镜像，推送到容器 Registry。
- **CNCF wasmCloud**：云原生 Wasm 平台。

## 7. 学习资源
- DEV Community：Why WebAssembly Is Reshaping Cloud Computing 2026
- codefinity：WebAssembly Beyond the Browser 2026
- ACM：Wasm Runtimes for Edge Computing: A Survey (2026)
- bordencastle.com：WASM for Edge Computing and Serverless
- arXiv：Serverless Everywhere: Wasm Workflows (2512.04089)
- wasmCloud：https://wasmcloud.com/
- WasmEdge：https://wasmedge.org/
- Spin：https://www.fermyon.com/spin
- CNCF wasmCloud：https://www.cncf.io/projects/wasmcloud/
