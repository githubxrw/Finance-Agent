# 🏦 PP-RAG Finance Agent: 企业级隐私安全检索增强架构

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangGraph](https://img.shields.io/badge/Agent-LangGraph-orange)
![Milvus](https://img.shields.io/badge/VectorDB-Milvus-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![Architecture](https://img.shields.io/badge/Architecture-Enterprise_Ready-brightgreen)

## 📖 项目背景 (Business Context)

在大模型落地金融、医疗等强监管行业的过程中，**数据隐私泄露**与**内部越权访问**是不可触碰的红线；同时，传统 RAG 架构在多轮对话中常因“指代不清”导致严重的幻觉和上下文污染。

本项目探索并落地了一种**隐私安全检索增强架构 (Privacy-Preserving RAG, PP-RAG)**。系统不仅通过前置脱敏与底层 Milvus 物理隔离筑牢安全底座，更进一步引入了 **对话状态追踪 (DST)** 机制，彻底摒弃了低效的“历史记录拼接”方案，实现了零幻觉、低成本的企业级金融风控 Agent。

## ✨ 核心架构亮点 (Key Features)

* **🧠 实体状态追踪与问题重写 (DST & Query Rewriting)**
  * **痛点突破**：弃用传统的“滑动窗口记忆”，避免了长上下文带来的 Token 浪费与注意力分散。
  * **技术实现**：基于 LangGraph 的 `MemorySaver` 检查点机制，跨会话追踪核心业务实体（如 `current_client`）。通过前置的重写节点（Rewrite Node）进行**指代消解**，将带有代词的追问（如“他这笔钱转给谁了？”）自动重写为无代词的完美独立查询（如“王建国这笔钱转给谁了？”），实现 100% 精准向量检索。

* **🛡️ PII 实体前置脱敏 (Sanitize Before API)**
  * 在请求进入大模型或向量库前，通过正则规则网络自动将银行卡号、身份证号、高净值客户姓名替换为掩码（如 `[ID_REDACTED]`），从源头斩断泄露风险。

* **🔐 数据库级 RBAC 隔离 (Secure Retrieval)**
  * 弃用脆弱的 Prompt 权限约束，深度结合 **Milvus** 向量数据库的元数据过滤（Metadata Filtering）特性。强制在底层执行 `dept == {Current_User_Dept}` 过滤，使越权数据对大模型“物理隐身”。

* **🔭 企业级可观测性与安全控制台 (Observability & IAM Audit)**
  * 封装了标准的 `logging` 滚动日志追踪系统，精准捕获 Traceback 异常栈。前端提供“合规审计视图”，支持 IAM 身份动态切换，直观呈现底层状态机的重写与拦截过程。

## 📂 工程目录结构 (Architecture)

采用高内聚、低耦合的标准后端解耦架构设计：

```text
PP-RAG-Finance-Agent/
├── app.py                  # 🖥️ Streamlit 交互前端 (安全审计与 IAM 控制台)
├── agent/                  # 🧠 LangGraph 核心状态机编排
│   ├── graph.py            # 图纸组装与 MemorySaver 持久化注入
│   ├── state.py            # DST 对话状态本数据结构
│   └── nodes.py            # 脱敏、重写、隔离检索与生成节点
├── rag/                    # 📚 Milvus 向量交互与权限过滤服务
├── model/                  # ⚙️ 双模 LLM 与 Embedding 初始化工厂
├── utils/                  # 🛠️ PII 脱敏清洗与标准滚动日志工具
├── config/                 # 📝 YAML 全局静态配置
├── scripts/                # 🚀 自动化海量测试语料生成与 ETL 入库脚本
├── logs/                   # 🗂️ 运行时标准心跳日志 (自动生成)
└── data/                   # 📁 本地海量语料挂载目录
```

## 🚀 快速启动 (Quick Start)

### 1. 环境准备
确保已安装 Python 3.10+，并安装依赖包：
```bash
pip install langchain-openai langchain-huggingface langgraph pymilvus streamlit pyyaml python-dotenv
```

### 2. 配置环境变量
在项目根目录创建 `.env` 文件，并填入你的大模型 API 密钥：
```env
OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"
```
*(注意：如使用本地私有化模型如 Ollama，请在 `config/settings.yml` 中修改 LLM mode)*

### 3. 数据生成与 ETL 入库
本项目自带造数引擎，可一键生成 1000+ 条带有部门权限标签与 PII 的风控研报，并完成向量化入库：
```bash
# 生成模拟隐私业务数据 (finance_corpus.json)
python scripts/generate_mock_data.py

# 执行向量化并进行 RBAC 权限打标入库
python scripts/ingest_data.py
```

### 4. 启动审计中台界面
```bash
streamlit run app.py
```
启动后，可在浏览器侧边栏自由切换“模拟操作员 IAM 身份”，发起多轮包含代词的复杂追问，亲测 Agent 的 DST 意图重写与底层权限网闸效果。
```
***