<div align="center">

# ⚙️ FastMe RAG

**面向制造业的轻量化、可插拔 RAG 框架**

*A lightweight, pluggable Retrieval-Augmented Generation framework built for manufacturing*

让设备手册、运维日志、车间工单、工艺 SOP 变成**可检索、可溯源、可问答**的工厂知识库。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.11-blue.svg)](https://www.python.org/downloads/)
[![CI](https://img.shields.io/github/actions/workflow/status/happy-momo/FastMe-RAG-Frame/ci.yml?branch=frame-0.2)](https://github.com/happy-momo/FastMe-RAG-Frame/actions)
[![Stars](https://img.shields.io/github/stars/happy-momo/FastMe-RAG-Frame?style=social)](https://github.com/happy-momo/FastMe-RAG-Frame/stargazers)
[![LangChain](https://img.shields.io/badge/LangChain-powered-1C3C3C.svg)](https://www.langchain.com/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README_EN.md) · [快速开始](docs/QUICKSTART_CN.md) · [架构设计](docs/ARCHITECTURE_CN.md) · [API 参考](docs/API_REFERENCE_CN.md) · [开发者指南](docs/DEVELOPER_GUIDE_CN.md) · [在线动画](https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/)

<!-- 动画由 three.js 实时渲染（docs/assets/animation/），逐帧导出为本 GIF；点击可打开可交互 WebGL 版本 -->
[![FastMe RAG 流水线动画：制造业文档 → 智能拆解与元数据抽取 → 向量知识库 → 场景路由检索 → LLM 溯源回答](docs/assets/pipeline.gif)](https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/)

<sub>▲ 8 秒无缝循环 · three.js 实时渲染 · <a href="https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/">点击查看可交互 3D 版本</a></sub>

</div>

---

## 📌 目录

- [为什么选择 FastMe RAG](#-为什么选择-fastme-rag)
- [30 秒上手](#-30-秒上手)
- [核心特性](#-核心特性)
- [工作原理](#-工作原理)
- [支持的文档类型与场景](#-支持的文档类型与场景)
- [Chatbot 演示](#-chatbot-演示docker-一键启动)
- [进阶用法](#-进阶用法)
- [配置说明](#-配置说明)
- [部署](#-部署)
- [项目结构](#-项目结构)
- [测试与质量](#-测试与质量)
- [路线图](#-路线图)
- [常见问题](#-常见问题)
- [贡献与许可](#-贡献)

---

## 🤔 为什么选择 FastMe RAG

通用 RAG 框架把一切文档当作"纯文本"切块——但工厂文档不是纯文本：日志有时间戳、手册有章节与设备型号、工单有产线与质检结果、SOP 有工序依赖。**切错了块，检索就答非所问。**

FastMe RAG 专为制造业解决三件事：

| 痛点 | FastMe RAG 的答案 |
|------|-------------------|
| 🔪 通用切块破坏工业文档结构 | **4 种制造业专属拆解器**：按时间戳分条日志、按章节拆手册、按工单号分块、按工序拆 SOP 并绑定上下工序上下文 |
| 🎯 检索无法按设备/产线/故障码过滤 | **工业元数据自动抽取**（device_id / line_id / fault_code / work_order_id…）+ 统一过滤语法，Chroma 原生过滤、FAISS 自适应后过滤 |
| 🧩 换向量库/模型要改代码 | **配置驱动的可插拔架构**：YAML/.env 切换 Chroma ↔ FAISS、任意 HuggingFace Embedding、任意 OpenAI 兼容 LLM，零代码改动 |

适合：设备运维知识库、故障诊断助手、工艺问答机器人、质量追溯系统，或任何需要**私有化部署 + 中文工业语料**的 RAG 场景。

---

## ⚡ 30 秒上手

```bash
pip install git+https://github.com/happy-momo/FastMe-RAG-Frame.git
cp .env.example .env   # 填入 LLM 端点与 API Key
```

```python
from app_factory import FastMeRAG

rag = FastMeRAG()                                  # 自动读取 .env
rag.ingest("设备手册.pdf", doc_type="manual")       # 一行入库：拆解→元数据→向量化
result = rag.chat("主轴过热报警怎么处理？", scene="fault_diagnosis")

print(result["answer"])                            # 有据回答
print(result["sources"][0]["score"])               # 溯源片段 + 相似度分数
```

> 💡 想先看效果？直接跳到 [Chatbot 演示](#-chatbot-演示docker-一键启动)，Docker 一键启动带 UI 的完整问答服务。

---

## ✨ 核心特性

- 🏭 **制造业专属拆解器** — 日志 / 手册 / 工单 / SOP 四种结构化拆解，超大块自动二次切分并保留父子关联
- 🏷️ **工业元数据抽取** — 正则规则 YAML 可配置，自动提取设备 ID、产线号、故障码、工单号、物料号
- 🎯 **场景化问答** — 故障诊断 / 手册查询 / 工单追溯 / 通用问答，自动路由知识库与 Prompt 模板
- 🔍 **统一元数据过滤** — `filters={"device_id": "EQ001"}` 跨向量库一致；FAISS 通过自适应倍增召回实现同等过滤
- 🗃️ **双向量库** — Chroma（持久化、原生过滤）与 FAISS（高速、重启恢复、upsert 去重）
- 💬 **流式输出 + 多会话记忆** — SSE 友好的流式问答；会话级并发锁，多用户互不阻塞
- 🌐 **中英双语** — 字段标签、Prompt、溯源展示一键切换 `zh` / `en`
- ⚙️ **全配置驱动** — 场景、Prompt 模板、拆解尺寸、元数据规则全部 YAML 化，运行时动态扩展 API
- 🔌 **可插拔架构** — 工厂 + 注册表 + 适配器模式，新增 Splitter / 向量库 / 场景不改框架源码

---

## 🧭 工作原理

```
              入库流水线 IngestPipeline                    问答流水线 ChatPipeline
   ┌────────────────────────────────────┐      ┌──────────────────────────────────────┐
   │ 文档加载 → 场景拆解 → 元数据富化 → 向量化 │      │ 问题 → 场景路由 → 过滤检索 → Prompt → LLM │
   └──────────────────┬─────────────────┘      └──────────────────┬───────────────────┘
                      ▼                                           ▼
              ┌───────────────────────┐                  ┌─────────────────┐
              │  Chroma   /   FAISS   │ ◀───── 检索 ───── │ SceneAwareRetriever │
              └───────────────────────┘                  └─────────────────┘
```

| 组件 | 位置 | 职责 |
|------|------|------|
| `FastMeRAG` | [app_factory.py](app_factory.py) | 工厂入口：加载配置、组装全部组件、绑定业务 API |
| `IngestPipeline` | [core/ingest_pipeline.py](core/ingest_pipeline.py) | 加载 → 拆解 → 元数据 → 向量化 → 持久化 |
| `ChatPipeline` | [core/chat_pipeline.py](core/chat_pipeline.py) | 场景路由 → 检索 → Prompt → LLM → 溯源 / 记忆 / 流式 |
| `SceneAwareRetriever` | [retrievers/scene_aware.py](retrievers/scene_aware.py) | 场景配置与向量库检索的统一封装 |
| `IndustrialMetadataExtractor` | [manufacturing/metadata_extractor.py](manufacturing/metadata_extractor.py) | 工业字段正则抽取（规则热扩展） |
| `SceneRouter` | [routers/scene_router.py](routers/scene_router.py) | 场景 → doc_type / 过滤条件 / Prompt 模板 |

完整调用链与设计权衡见 [架构设计文档](docs/ARCHITECTURE_CN.md)。

---

## 📚 支持的文档类型与场景

### 文档类型（`doc_type`）

| 文档类型 | 拆解器 | 拆解策略 | 适用文档 |
|----------|--------|----------|----------|
| `"log"` | `LogSplitter` | 行首时间戳分条，默认 600 字/块 | 设备故障日志、系统运行日志 |
| `"manual"` | `ManualSplitter` | 中文章节/数字编号/Chapter 边界 + 设备型号识别 | 操作手册、维修手册、规格书 |
| `"business"` | `BusinessSplitter` | 工单号分块 + 产线/工位/物料/质检字段抽取 | 质检单、生产记录、工单 |
| `"sop"` | `SopSplitter` | 工序分块 + BOM/工艺参数 + 上工序摘要绑定 | 作业指导书、BOM、工艺流程 |

支持格式：**PDF / DOCX / TXT / LOG / MD**。所有尺寸均可在 `chunking.by_type` 中覆盖。

### 预置场景（`scene`）

| 场景 | 说明 | 检索范围 |
|------|------|----------|
| `"fault_diagnosis"` | 故障诊断 | log |
| `"manual_query"` | 手册查询 | manual |
| `"work_order_trace"` | 工单追溯 | business |
| `"default"` | 通用问答 | 全部 |

场景在 [config/scenes.yaml](config/scenes.yaml) 中定义；`doc_type` 支持列表（自动转 `$in`），也可用 `rag.add_scene()` 运行时动态添加。

---

## 🚀 Chatbot 演示（Docker 一键启动）

[`chatbot-demo`](https://github.com/happy-momo/FastMe-RAG-Frame/tree/chatbot-demo) 分支提供**开箱即用的 RAG Chatbot 服务**：Vue 3 + FastAPI + Docker Compose，零改动框架源码。

<div align="center">
<img width="900" alt="FastMe RAG Chatbot 演示界面：流式对话与文档上传" src="https://github.com/user-attachments/assets/47d53a28-869e-49fb-a69a-2781b6bd6c9f" />
<img width="900" alt="FastMe RAG Chatbot 溯源展示：回答附来源片段与相似度分数" src="https://github.com/user-attachments/assets/f4c1e929-820f-4148-bae5-8567164e91b2" />
</div>

| 功能 | 说明 |
|------|------|
| 💬 流式对话 | SSE 打字机效果，首字即出 |
| 📄 文档上传 | 拖拽上传 PDF/DOCX/TXT/LOG/MD，选择类型入库 |
| 🧵 多会话记忆 | 新建 / 切换 / 删除会话，基于框架 `session_id` |
| 🎯 场景选择 | 四大预置场景一键切换 |
| 🔍 溯源展示 | 回答附来源片段与相似度分数 |

```bash
git checkout chatbot-demo
cp backend/.env.example .env       # 配置你的 LLM 端点
docker compose up --build          # 一键启动
# 前端 http://localhost:8080 | API 文档 http://localhost:8000/docs
```

---

## 🛠 进阶用法

<details>
<summary><b>📥 批量入库与入库预览</b></summary>

```python
# 批量入库一个文件夹（单文件失败不中断）
results = rag.batch_ingest(
    folder_path="./logs",
    doc_type="log",
    extra_metadata={"project": "生产线A"},   # 所有文件共享元数据
    file_extensions=[".log"],
)

# 只预览切片、不实际入库（人工审核流）
preview = rag.ingest("工艺SOP.docx", doc_type="sop", require_review=True)
# preview = {"status": "waiting_review", "chunks": [...]}
```
</details>

<details>
<summary><b>🔍 过滤检索与流式输出</b></summary>

```python
# 多条件 AND 过滤：只检索指定设备的日志
result = rag.chat(
    "E001 有什么故障？",
    scene="fault_diagnosis",
    filters={"device_id": "EQ001"},
    top_k=5,
)

# 流式输出（SSE / 打字机效果）
for chunk in rag.chat_stream("设备报警怎么处理？", scene="fault_diagnosis"):
    print(chunk, end="", flush=True)
```

Chroma 使用原生 `$and` 过滤；FAISS 采用「倍增召回 + 应用层后过滤」（初始 5×，不足自动翻倍至 50×），两库过滤语义一致，分数统一归一化到 `(0, 1]`。
</details>

<details>
<summary><b>🧵 多会话对话记忆</b></summary>

```python
rag.create_memory("user_001", max_turns=10)
result = rag.chat_with_memory("E001 有什么故障？", session_id="user_001", scene="fault_diagnosis")
rag.get_memory("user_001")     # 查看历史
rag.clear_memory("user_001")   # 清除会话
```

同一会话内串行保证历史顺序；**不同会话并发执行检索与 LLM 调用**，多用户互不阻塞。空回答兜底文本不入记忆，避免污染多轮上下文。
</details>

<details>
<summary><b>🧩 运行时扩展：新场景 / 新抽取规则 / 自定义 Splitter</b></summary>

```python
# 动态添加场景（无需改代码/重启）
rag.add_scene(name="custom_scene", doc_type="log",
              prompt_template="fault_diagnosis", top_k=10)

# 动态添加元数据抽取规则
rag.add_metadata_rule(field="device_model",
                      patterns=[r"型号[：:\s]*([A-Z0-9\-]+)"])

# 多语言切换
rag.set_language("en")
```

自定义拆解器：继承 `BaseSplitter` 实现 `split()`，注册到 `SplitterRegistry` 即可。完整步骤见 [开发者指南](docs/DEVELOPER_GUIDE_CN.md)。
</details>

---

## ⚙️ 配置说明

三种加载方式，任选其一：

```python
rag = FastMeRAG()                                     # .env / 环境变量
rag = FastMeRAG.from_config("./config/fastme_chroma.yaml")
rag = FastMeRAG.from_config(cfg_dict, overrides={...})  # 字典 + 局部覆盖
```

核心环境变量（完整列表见 [.env.example](.env.example)）：

```bash
FASTME_LLM_BASE_URL=http://localhost:8000/v1   # OpenAI 兼容端点
FASTME_LLM_API_KEY=your-api-key
FASTME_LLM_MODEL=qwen-plus
FASTME_EMBEDDING_MODEL=BAAI/bge-m3             # HF 模型名或本地路径
FASTME_VECTOR_STORE_TYPE=chroma                # chroma | faiss
```

**配置优先级（从高到低）**：

- `FastMeRAG()`（不传 config）：显式环境变量（`FASTME_*` 及兼容别名）> `FASTME_CONFIG` 指向的配置文件 > 代码默认值
- `FastMeRAG(config)` / `from_config(config, overrides)`：overrides > 显式传入的配置 > 代码默认值（不叠加环境变量覆盖层；YAML 内 `${VAR}` 占位符仍会展开）

所有配置经 Pydantic 契约校验，**非法配置在加载时立即报错**（fail-fast），不会带病运行。

---

## 🚢 部署

**方式一：作为 Python 库集成（推荐）** — 在 FastAPI / Flask / Django 服务中直接实例化 `FastMeRAG` 作为 RAG 引擎，参见 [Chatbot 演示](https://github.com/happy-momo/FastMe-RAG-Frame/tree/chatbot-demo) 的 `RAGManager` 封装。

**方式二：Docker Compose 一键部署** — 使用 `chatbot-demo` 分支（见上文）。注意：

| 配置项 | 说明 |
|--------|------|
| `FASTME_LLM_BASE_URL` | 容器内访问宿主机用 `host.docker.internal` |
| `FASTME_LLM_API_KEY` | 必须非空；无鉴权服务填 `not-needed` |
| `EMBEDDING_MODEL` | `BAAI/bge-m3`（自动下载）或本地路径 `/app/models/bge-m3` |

> ⚠️ 更换 Embedding 模型后需 `docker compose down -v` 清空数据卷再重建（向量维度不兼容）。

---

## 📁 项目结构

```
FastMe-RAG-Frame/
├── app_factory.py          # FastMeRAG 工厂入口
├── core/                   # 数据模型 + 入库/对话流水线
├── splitters/              # 4 种制造业拆解器 + 注册表
├── manufacturing/          # 工业元数据抽取
├── vector_stores/          # Chroma / FAISS 适配器与检索器
├── retrievers/             # 场景感知检索器
├── routers/                # 场景路由
├── adapters/               # Prompt 组装 / 文档加载
├── config/                 # YAML：场景/Prompt/字段标签/抽取规则
├── docs/                   # 中英双语文档 + 动画资产
├── examples/               # 可运行示例（quickstart / 流式 / 场景）
└── tests/                  # 单元 + 集成测试
```

---

## 🧪 测试与质量

```bash
pip install -e ".[dev]"
python -m pytest tests/ -v -m "not needs_model"   # 离线测试（CI 同款）
python -m pytest tests/ -v                        # 全量（需本地 Embedding 模型）
```

- ✅ CI 矩阵：Python 3.10 / 3.11，离线模式防模型下载挂起
- ✅ 覆盖：配置校验、拆解器、场景路由、双向量库、检索过滤、记忆并发、持久化恢复
- ✅ 真实缺陷回归：中文正则抽取、跨会话并发吞吐、fail-fast 契约均有专项验证用例

---

## 🗺 路线图

- [x] 制造业四拆解器 + 工业元数据抽取
- [x] Chroma / FAISS 双后端 + 统一过滤语义
- [x] 场景路由 + 中英双语 + 流式 + 多会话记忆
- [x] Docker Chatbot 演示模板
- [ ] Milvus / Qdrant 适配器（配置契约已预留）
- [ ] 混合检索（BM25 + 向量）与重排序（Reranker）
- [ ] LangChain 2.0 记忆 API 迁移
- [ ] 检索质量评测基准（制造业中文语料）

欢迎认领路线图条目，见 [贡献指南](CONTRIBUTING.md)。

---

## ❓ 常见问题

<details>
<summary><b>没有 GPU 能用吗？</b></summary>

能。默认 Embedding 跑在 CPU（`device: cpu`），FAISS 使用 faiss-cpu。bge-m3 在 CPU 上入库速度约为每秒数十个切片，问答检索毫秒级。有 GPU 时配置 `device: cuda` 即可加速。
</details>

<details>
<summary><b>支持哪些 LLM？</b></summary>

任何 OpenAI 兼容端点：通义千问、DeepSeek、GPT、Ollama / vLLM / LM Studio 本地模型等，配置 `FASTME_LLM_BASE_URL` + `FASTME_LLM_MODEL` 即可。
</details>

<details>
<summary><b>Chroma 和 FAISS 怎么选？</b></summary>

Chroma：原生元数据过滤、自动持久化，适合过滤频繁的场景。FAISS：检索更快、内存友好，过滤走应用层后过滤；需显式持久化（框架已自动处理）。两者 API 完全一致，改一行配置即可切换。
</details>

<details>
<summary><b>数据安全吗？会上传文档吗？</b></summary>

框架本身完全本地运行：文档解析、拆解、向量化、存储都在你的机器/服务器上。只有问答时的 Prompt（问题 + 检索片段）会发送到你配置的 LLM 端点——用本地 LLM 即可实现全链路离线。
</details>

---

## 🤝 贡献

欢迎 Issue 与 PR！请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [开发者指南](docs/DEVELOPER_GUIDE_CN.md)。

如果 FastMe RAG 对你的项目有帮助，**请点一个 ⭐ Star**——这是它被更多制造业开发者看到的最大动力。

[![Star History Chart](https://api.star-history.com/svg?repos=happy-momo/FastMe-RAG-Frame&type=Date)](https://star-history.com/#happy-momo/FastMe-RAG-Frame&Date)

## 📄 许可证

[MIT](LICENSE) © gail peng

---

<div align="center">

**为制造业而造 · Made with care for the Manufacturing Industry**

<sub>关键词：RAG framework · 检索增强生成 · 制造业知识库 · manufacturing RAG · LangChain · Chroma · FAISS · 工业文档问答 · fault diagnosis · SOP · 私有化部署</sub>

</div>