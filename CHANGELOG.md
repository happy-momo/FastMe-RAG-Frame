# 更新日志 / Changelog

本文件记录 FastMe RAG 的所有重要变更。格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。
All notable changes to FastMe RAG are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [SemVer](https://semver.org/).

## [Unreleased]

- Milvus / Qdrant 向量库适配器 / Milvus & Qdrant vector store adapters
- 混合检索（BM25 + 向量）与重排序 / Hybrid retrieval (BM25 + dense) & reranking
- LangChain 2.0 记忆 API 迁移 / LangChain 2.0 memory API migration
- 制造业中文检索评测基准 / Manufacturing Chinese retrieval benchmark

## [0.2.0] - 2026-12-15

### 修复 / Fixed

- **P0** 三个拆解器的中文正则含字面空格，导致无空格中文无法命中：设备型号（manual）、产线/工位/工序/物料（business）、工序/作业步骤分段（sop），共 19 处修复，兼容"带空格/不带空格"两种写法。
  **P0** Literal spaces after CJK keywords in three splitters broke matching on unspaced Chinese text: device model (manual), line/station/process/material (business), process-step segmentation (sop) — 19 patterns fixed, both spaced and unspaced forms supported.
- **P1** `chat_with_memory` 全局锁导致跨会话 LLM 调用串行：改为两级锁（全局短临界区 + 会话级 RLock），4 会话并发吞吐提升约 4 倍，同会话历史顺序不变。
  **P1** Global lock serialized LLM calls across sessions in `chat_with_memory`: replaced with two-level locking (short global critical section + per-session RLock); ~4x throughput for 4 concurrent sessions, per-session history order preserved.
- **P1** 配置校验白名单与向量库工厂支持列表不一致：统一为 `VectorStoreFactory.SUPPORTED_TYPES` 单一事实来源，非法 `vector_store.type` 在配置加载时立即报错（fail-fast）。
  **P1** Config validation whitelist diverged from the vector store factory: unified on `VectorStoreFactory.SUPPORTED_TYPES` as the single source of truth; invalid `vector_store.type` now fails fast at config load.
- **P2** `log_level` 配置不生效：新增 `_apply_log_level()`，同步下调根 handler 级别；非法值仅告警不崩溃。
  **P2** `log_level` config was ignored: added `_apply_log_level()` which also lowers root handler levels; invalid values warn instead of crashing.
- 测试代码缺陷：Windows 下临时文件句柄未关闭即删除（WinError 32）、f-string 误插值 `${VAR}`、重复导入。
  Test-code defects: temp file unlinked before handle closed on Windows (WinError 32), `${VAR}` accidentally interpolated in f-string, duplicate imports.

### 新增 / Added

- three.js 实时渲染的 8 秒无缝循环流水线动画（`docs/assets/animation/`，本地化依赖可离线运行）+ Playwright 逐帧捕获脚本，README 嵌入 GIF。
  An 8-second seamless-loop three.js pipeline animation (`docs/assets/animation/`, vendored deps, offline-ready) + Playwright frame-capture script; GIF embedded in README.
- 回归验证用例：中文无空格抽取、fail-fast 契约、跨会话并发吞吐、同会话历史顺序、log_level 生效。
  Regression tests: unspaced-Chinese extraction, fail-fast contract, cross-session concurrency throughput, per-session history order, effective log_level.
- 社区标准件：issue/PR 模板、CODE_OF_CONDUCT、SECURITY.md、CHANGELOG；PyPI 自动发布与 GitHub Release 工作流。
  Community files: issue/PR templates, CODE_OF_CONDUCT, SECURITY.md, CHANGELOG; automated PyPI publish & GitHub Release workflows.

### 变更 / Changed

- README（中/英）按顶级开源项目标准重写：居中 Hero + 徽章 + 动画、目录、痛点对比、30 秒上手、折叠式进阶用法、路线图、FAQ、Star History。
  README (zh/en) rewritten to top-tier OSS layout: centered hero with badges & animation, TOC, pain-point comparison, 30s quickstart, collapsible advanced usage, roadmap, FAQ, star history.
- 打包元数据完善：keywords / classifiers / project.urls / 作者信息；显式声明 `config/*.yaml` 为 package-data，保证 pip 安装开箱即用。
  Packaging metadata: keywords / classifiers / project.urls / author; `config/*.yaml` explicitly declared as package-data so pip installs work out of the box.

## [0.1.x] - 2026-07 ~ 2026-10

未打 tag 的早期迭代（本节为追述摘要）。
Early iterations shipped without tags (retrospective summary).

### 新增 / Added

- 配置驱动的可插拔架构：工厂 + 注册表 + 适配器；YAML/.env 分层配置与 `${VAR}` 占位符展开。
  Config-driven pluggable architecture: factory + registry + adapter; layered YAML/.env config with `${VAR}` expansion.
- 四种制造业拆解器（log / manual / business / sop）与工业元数据抽取（规则 YAML 热扩展）。
  Four manufacturing splitters (log / manual / business / sop) and industrial metadata extraction (hot-extensible YAML rules).
- Chroma / FAISS 双向量库，统一元数据过滤语义（FAISS 自适应倍增召回 + 后过滤），分数归一化。
  Dual vector stores (Chroma / FAISS) with unified metadata filter semantics (adaptive over-fetch + post-filter on FAISS) and normalized scores.
- 场景路由 + Prompt 模板 + 中英双语；流式输出与多会话记忆。
  Scene routing + prompt templates + zh/en bilingual; streaming output and multi-session memory.
- Pydantic 配置契约校验、`pyproject.toml` 打包与 `__version__`、CI 矩阵（Python 3.10/3.11 离线模式）。
  Pydantic config contract validation, `pyproject.toml` packaging with `__version__`, CI matrix (Python 3.10/3.11, offline mode).
- Chatbot Demo 分支：Vue 3 + FastAPI + Docker Compose 一键部署。
  Chatbot demo branch: Vue 3 + FastAPI + Docker Compose one-command deployment.

### 修复 / Fixed

- score 语义错误、LLM 配置透传缺失、记忆窗口失效、LLM 空回答未处理、FAISS 忽略 ids 参数、delete_collection 异常被吞、记忆访问线程安全（RLock）。
  Score semantics, missing LLM config pass-through, broken memory window, unhandled empty LLM answers, FAISS ignoring ids, swallowed delete_collection errors, thread-safe memory access (RLock).

[Unreleased]: https://github.com/happy-momo/FastMe-RAG-Frame/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/happy-momo/FastMe-RAG-Frame/releases/tag/v0.2.0