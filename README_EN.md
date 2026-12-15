<div align="center">

# ⚙️ FastMe RAG

**A lightweight, pluggable RAG framework built for manufacturing**

*面向制造业的轻量化、可插拔检索增强生成框架*

Turn equipment manuals, maintenance logs, shop-floor work orders and process SOPs into a **searchable, traceable, askable** factory knowledge base.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.11-blue.svg)](https://www.python.org/downloads/)
[![CI](https://img.shields.io/github/actions/workflow/status/happy-momo/FastMe-RAG-Frame/ci.yml?branch=frame-0.2)](https://github.com/happy-momo/FastMe-RAG-Frame/actions)
[![Stars](https://img.shields.io/github/stars/happy-momo/FastMe-RAG-Frame?style=social)](https://github.com/happy-momo/FastMe-RAG-Frame/stargazers)
[![LangChain](https://img.shields.io/badge/LangChain-powered-1C3C3C.svg)](https://www.langchain.com/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[中文](README.md) · [Quick Start](docs/QUICKSTART_EN.md) · [Architecture](docs/ARCHITECTURE_EN.md) · [API Reference](docs/API_REFERENCE_EN.md) · [Developer Guide](docs/DEVELOPER_GUIDE_EN.md) · [Live Animation](https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/)

<!-- Rendered live with three.js (docs/assets/animation/), exported frame-by-frame to this GIF; click for the interactive WebGL version -->
[![FastMe RAG pipeline animation: manufacturing documents → smart splitting & metadata extraction → vector store → scene-aware retrieval → grounded LLM answer](docs/assets/pipeline.gif)](https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/)

<sub>▲ 8-second seamless loop · rendered live with three.js · <a href="https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/">click for the interactive 3D version</a></sub>

</div>

---

## 📌 Table of Contents

- [Why FastMe RAG](#-why-fastme-rag)
- [Up and Running in 30 Seconds](#-up-and-running-in-30-seconds)
- [Key Features](#-key-features)
- [How It Works](#-how-it-works)
- [Document Types & Scenes](#-document-types--scenes)
- [Chatbot Demo](#-chatbot-demo-one-command-docker)
- [Advanced Usage](#-advanced-usage)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Project Structure](#-project-structure)
- [Testing & Quality](#-testing--quality)
- [Roadmap](#-roadmap)
- [FAQ](#-faq)
- [Contributing & License](#-contributing)

---

## 🤔 Why FastMe RAG

Generic RAG frameworks treat every document as plain text — but factory documents are not plain text: logs have timestamps, manuals have chapters and device models, work orders have production lines and QC results, SOPs have process-step dependencies. **Split at the wrong boundary and retrieval answers the wrong question.**

FastMe RAG solves three manufacturing-specific problems:

| Pain point | FastMe RAG's answer |
|------------|---------------------|
| 🔪 Generic chunking destroys industrial document structure | **4 manufacturing-aware splitters**: logs by timestamp, manuals by chapter, work orders by order ID, SOPs by process step with previous-step context binding |
| 🎯 Retrieval can't filter by device / line / fault code | **Automatic industrial metadata extraction** (device_id / line_id / fault_code / work_order_id…) + unified filter syntax: native filtering on Chroma, adaptive post-filtering on FAISS |
| 🧩 Swapping vector stores / models requires code changes | **Config-driven pluggable architecture**: switch Chroma ↔ FAISS, any HuggingFace embedding, any OpenAI-compatible LLM via YAML/.env — zero code changes |

Great for: equipment maintenance knowledge bases, fault-diagnosis assistants, process Q&A bots, quality traceability systems — any RAG scenario needing **self-hosted deployment + Chinese industrial corpora**.

---

## ⚡ Up and Running in 30 Seconds

```bash
pip install git+https://github.com/happy-momo/FastMe-RAG-Frame.git
cp .env.example .env   # fill in your LLM endpoint & API key
```

```python
from app_factory import FastMeRAG

rag = FastMeRAG()                                  # reads .env automatically
rag.ingest("equipment_manual.pdf", doc_type="manual")  # one line: split → metadata → embed
result = rag.chat("How to handle spindle overheating alarm?", scene="fault_diagnosis")

print(result["answer"])                            # grounded answer
print(result["sources"][0]["score"])               # source snippets + similarity scores
```

> 💡 Want to see it in action first? Jump to the [Chatbot Demo](#-chatbot-demo-one-command-docker) — a full Q&A service with UI, one Docker command away.

---

## ✨ Key Features

- 🏭 **Manufacturing-aware splitters** — structured splitting for logs / manuals / work orders / SOPs; oversized chunks auto-sub-split with parent linkage
- 🏷️ **Industrial metadata extraction** — YAML-configurable regex rules for device ID, line ID, fault code, work order ID, material ID
- 🎯 **Scene-aware Q&A** — fault diagnosis / manual query / work-order trace / general Q&A, auto-routing to the right knowledge scope & prompt template
- 🔍 **Unified metadata filtering** — `filters={"device_id": "EQ001"}` behaves identically across stores; FAISS uses adaptive multiplied recall + post-filtering
- 🗃️ **Dual vector stores** — Chroma (persistent, native filtering) and FAISS (fast, restart recovery, upsert dedup)
- 💬 **Streaming + multi-session memory** — SSE-friendly streaming; per-session concurrency locks so users never block each other
- 🌐 **Bilingual (zh/en)** — field labels, prompts and source display switch with one call
- ⚙️ **Fully config-driven** — scenes, prompt templates, chunk sizes, extraction rules all in YAML, plus runtime extension APIs
- 🔌 **Pluggable architecture** — factory + registry + adapter patterns; add splitters / vector stores / scenes without touching framework code

---

## 🧭 How It Works

```
              IngestPipeline                                ChatPipeline
   ┌────────────────────────────────────┐      ┌──────────────────────────────────────┐
   │ load → split → enrich metadata → embed │      │ question → route → filter → prompt → LLM │
   └──────────────────┬─────────────────┘      └──────────────────┬───────────────────┘
                      ▼                                           ▼
              ┌───────────────────────┐                  ┌─────────────────────┐
              │  Chroma   /   FAISS   │ ◀──── retrieve ── │ SceneAwareRetriever │
              └───────────────────────┘                  └─────────────────────┘
```

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `FastMeRAG` | [app_factory.py](app_factory.py) | Factory entry: load config, assemble components, bind APIs |
| `IngestPipeline` | [core/ingest_pipeline.py](core/ingest_pipeline.py) | load → split → metadata → embed → persist |
| `ChatPipeline` | [core/chat_pipeline.py](core/chat_pipeline.py) | route → retrieve → prompt → LLM → sources / memory / streaming |
| `SceneAwareRetriever` | [retrievers/scene_aware.py](retrievers/scene_aware.py) | Unifies scene config with vector-store retrieval |
| `IndustrialMetadataExtractor` | [manufacturing/metadata_extractor.py](manufacturing/metadata_extractor.py) | Regex extraction of industrial fields (hot-extensible) |
| `SceneRouter` | [routers/scene_router.py](routers/scene_router.py) | scene → doc_type / filters / prompt template |

Full call chains and design trade-offs: [Architecture Guide](docs/ARCHITECTURE_EN.md).

---

## 📚 Document Types & Scenes

### Document types (`doc_type`)

| Type | Splitter | Strategy | Typical documents |
|------|----------|----------|-------------------|
| `"log"` | `LogSplitter` | Split at line-leading timestamps, 600 chars default | Fault logs, system logs |
| `"manual"` | `ManualSplitter` | Chinese chapter / numeric / "Chapter" boundaries + device-model detection | Operation & repair manuals, spec sheets |
| `"business"` | `BusinessSplitter` | Split by work-order ID + extract line/station/material/QC fields | QC sheets, production records, work orders |
| `"sop"` | `SopSplitter` | Split by process step + BOM/parameters + previous-step summary binding | Work instructions, BOM, process flows |

Supported formats: **PDF / DOCX / TXT / LOG / MD**. All chunk sizes overridable via `chunking.by_type`.

### Built-in scenes (`scene`)

| Scene | Purpose | Retrieval scope |
|-------|---------|-----------------|
| `"fault_diagnosis"` | Fault diagnosis | log |
| `"manual_query"` | Manual lookup | manual |
| `"work_order_trace"` | Work-order tracing | business |
| `"default"` | General Q&A | all |

Scenes live in [config/scenes.yaml](config/scenes.yaml); `doc_type` accepts lists (auto `$in`), and `rag.add_scene()` adds scenes at runtime.

---

## 🚀 Chatbot Demo (One-Command Docker)

The [`chatbot-demo`](https://github.com/happy-momo/FastMe-RAG-Frame/tree/chatbot-demo) branch ships a **ready-to-run RAG chatbot service**: Vue 3 + FastAPI + Docker Compose, zero framework code changes.

<div align="center">
<img width="900" alt="FastMe RAG chatbot demo UI: streaming chat and document upload" src="https://github.com/user-attachments/assets/47d53a28-869e-49fb-a69a-2781b6bd6c9f" />
<img width="900" alt="FastMe RAG chatbot source tracing: answers with source snippets and similarity scores" src="https://github.com/user-attachments/assets/f4c1e929-820f-4148-bae5-8567164e91b2" />
</div>

| Feature | Details |
|---------|---------|
| 💬 Streaming chat | SSE typewriter effect, instant first token |
| 📄 Document upload | Drag & drop PDF/DOCX/TXT/LOG/MD, pick type, ingest |
| 🧵 Multi-session memory | Create / switch / delete sessions via framework `session_id` |
| 🎯 Scene selection | Switch among the four built-in scenes |
| 🔍 Source tracing | Answers with source snippets & similarity scores |

```bash
git checkout chatbot-demo
cp backend/.env.example .env       # configure your LLM endpoint
docker compose up --build          # one command
# Frontend http://localhost:8080 | API docs http://localhost:8000/docs
```

---

## 🛠 Advanced Usage

<details>
<summary><b>📥 Batch ingestion & review preview</b></summary>

```python
# Ingest a whole folder (single-file failures don't abort the batch)
results = rag.batch_ingest(
    folder_path="./logs",
    doc_type="log",
    extra_metadata={"project": "Line A"},   # shared metadata for all files
    file_extensions=[".log"],
)

# Preview chunks without ingesting (human-review flow)
preview = rag.ingest("process_sop.docx", doc_type="sop", require_review=True)
# preview = {"status": "waiting_review", "chunks": [...]}
```
</details>

<details>
<summary><b>🔍 Filtered retrieval & streaming</b></summary>

```python
# Multi-condition AND filtering: only this device's logs
result = rag.chat(
    "Any faults on E001?",
    scene="fault_diagnosis",
    filters={"device_id": "EQ001"},
    top_k=5,
)

# Streaming output (SSE / typewriter effect)
for chunk in rag.chat_stream("How to handle equipment alarms?", scene="fault_diagnosis"):
    print(chunk, end="", flush=True)
```

Chroma uses native `$and` filtering; FAISS uses multiplied recall + application-level post-filtering (starts at 5×, auto-doubles up to 50×). Identical filter semantics across stores; scores normalized to `(0, 1]`.
</details>

<details>
<summary><b>🧵 Multi-session conversation memory</b></summary>

```python
rag.create_memory("user_001", max_turns=10)
result = rag.chat_with_memory("Any faults on E001?", session_id="user_001", scene="fault_diagnosis")
rag.get_memory("user_001")     # inspect history
rag.clear_memory("user_001")   # clear session
```

Serialized within a session to preserve history order; **different sessions run retrieval and LLM calls concurrently**. Empty-answer fallback text is never saved to memory.
</details>

<details>
<summary><b>🧩 Runtime extensions: scenes / extraction rules / custom splitters</b></summary>

```python
# Add a scene at runtime (no code changes / restart)
rag.add_scene(name="custom_scene", doc_type="log",
              prompt_template="fault_diagnosis", top_k=10)

# Add a metadata extraction rule
rag.add_metadata_rule(field="device_model",
                      patterns=[r"Model[：:\s]*([A-Z0-9\-]+)"])

# Switch language
rag.set_language("en")
```

Custom splitters: subclass `BaseSplitter`, implement `split()`, register in `SplitterRegistry`. Full walkthrough in the [Developer Guide](docs/DEVELOPER_GUIDE_EN.md).
</details>

---

## ⚙️ Configuration

Three loading styles, pick one:

```python
rag = FastMeRAG()                                     # .env / environment variables
rag = FastMeRAG.from_config("./config/fastme_chroma.yaml")
rag = FastMeRAG.from_config(cfg_dict, overrides={...})  # dict + partial overrides
```

Core environment variables (full list in [.env.example](.env.example)):

```bash
FASTME_LLM_BASE_URL=http://localhost:8000/v1   # OpenAI-compatible endpoint
FASTME_LLM_API_KEY=your-api-key
FASTME_LLM_MODEL=qwen-plus
FASTME_EMBEDDING_MODEL=BAAI/bge-m3             # HF model name or local path
FASTME_VECTOR_STORE_TYPE=chroma                # chroma | faiss
```

**Configuration priority (highest to lowest)**:

- `FastMeRAG()` (no config passed): explicit env vars (`FASTME_*` and legacy aliases) > config file pointed to by `FASTME_CONFIG` > code defaults
- `FastMeRAG(config)` / `from_config(config, overrides)`: overrides > explicitly passed config > code defaults (no env-var overlay; `${VAR}` placeholders inside YAML are still expanded)

All configs pass Pydantic contract validation — **invalid configs fail fast at load time**, never at runtime.

---

## 🚢 Deployment

**Option 1: embed as a Python library (recommended)** — instantiate `FastMeRAG` inside your FastAPI / Flask / Django service as the RAG engine; see the `RAGManager` wrapper in the [chatbot demo](https://github.com/happy-momo/FastMe-RAG-Frame/tree/chatbot-demo).

**Option 2: one-command Docker Compose** — use the `chatbot-demo` branch (above). Notes:

| Variable | Notes |
|----------|-------|
| `FASTME_LLM_BASE_URL` | Use `host.docker.internal` to reach the host from containers |
| `FASTME_LLM_API_KEY` | Must be non-empty; use `not-needed` for unauthenticated servers |
| `EMBEDDING_MODEL` | `BAAI/bge-m3` (auto-download) or local path `/app/models/bge-m3` |

> ⚠️ After changing the embedding model, run `docker compose down -v` to reset volumes (vector dimensions are incompatible).

---

## 📁 Project Structure

```
FastMe-RAG-Frame/
├── app_factory.py          # FastMeRAG factory entry
├── core/                   # data models + ingest/chat pipelines
├── splitters/              # 4 manufacturing splitters + registry
├── manufacturing/          # industrial metadata extraction
├── vector_stores/          # Chroma / FAISS adapters & retrievers
├── retrievers/             # scene-aware retriever
├── routers/                # scene routing
├── adapters/               # prompt assembly / document loading
├── config/                 # YAML: scenes/prompts/labels/rules
├── docs/                   # bilingual docs + animation assets
├── examples/               # runnable examples
└── tests/                  # unit + integration tests
```

---

## 🧪 Testing & Quality

```bash
pip install -e ".[dev]"
python -m pytest tests/ -v -m "not needs_model"   # offline suite (same as CI)
python -m pytest tests/ -v                        # full suite (local embedding model required)
```

- ✅ CI matrix: Python 3.10 / 3.11, offline mode prevents model-download hangs
- ✅ Coverage: config validation, splitters, scene routing, dual vector stores, filter semantics, memory concurrency, persistence recovery
- ✅ Regression tests for real defects: Chinese regex extraction, cross-session concurrency throughput, fail-fast contracts

---

## 🗺 Roadmap

- [x] Four manufacturing splitters + industrial metadata extraction
- [x] Chroma / FAISS dual backends + unified filter semantics
- [x] Scene routing + zh/en bilingual + streaming + multi-session memory
- [x] Docker chatbot demo template
- [ ] Milvus / Qdrant adapters (config contract already reserved)
- [ ] Hybrid retrieval (BM25 + vectors) and reranking
- [ ] LangChain 2.0 memory API migration
- [ ] Retrieval-quality benchmark on Chinese manufacturing corpora

Grab a roadmap item — see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## ❓ FAQ

<details>
<summary><b>Does it work without a GPU?</b></summary>

Yes. Embeddings run on CPU by default (`device: cpu`), FAISS uses faiss-cpu. bge-m3 on CPU ingests dozens of chunks per second; retrieval is millisecond-level. Set `device: cuda` to accelerate when a GPU is available.
</details>

<details>
<summary><b>Which LLMs are supported?</b></summary>

Any OpenAI-compatible endpoint: Qwen, DeepSeek, GPT, or local models via Ollama / vLLM / LM Studio. Just set `FASTME_LLM_BASE_URL` + `FASTME_LLM_MODEL`.
</details>

<details>
<summary><b>Chroma or FAISS?</b></summary>

Chroma: native metadata filtering, automatic persistence — best when filtering is frequent. FAISS: faster retrieval, memory-friendly, application-level post-filtering; explicit persistence (handled by the framework). Identical APIs — switch with one config line.
</details>

<details>
<summary><b>Is my data safe? Are documents uploaded anywhere?</b></summary>

The framework runs fully locally: parsing, splitting, embedding and storage all stay on your machine/server. Only the Q&A prompt (question + retrieved snippets) is sent to your configured LLM endpoint — use a local LLM for a fully offline pipeline.
</details>

---

## 🤝 Contributing

Issues and PRs are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Developer Guide](docs/DEVELOPER_GUIDE_EN.md) first.

If FastMe RAG helps your project, **please give it a ⭐ Star** — it's the biggest motivation for more manufacturing developers to discover it.

[![Star History Chart](https://api.star-history.com/svg?repos=happy-momo/FastMe-RAG-Frame&type=Date)](https://star-history.com/#happy-momo/FastMe-RAG-Frame&Date)

## 📄 License

[MIT](LICENSE) © gail peng

---

<div align="center">

**Made with care for the Manufacturing Industry**

<sub>Keywords: RAG framework · retrieval-augmented generation · manufacturing knowledge base · industrial document Q&A · LangChain · Chroma · FAISS · fault diagnosis · SOP · self-hosted LLM</sub>

</div>