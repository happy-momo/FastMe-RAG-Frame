# 安全政策 / Security Policy

[中文](#中文) | [English](#english)

## 中文

### 支持版本

| 版本 | 安全修复 |
| --- | --- |
| 0.2.x | ✅ |
| < 0.2 | ❌ |

### 报告漏洞

**请勿在公开 issue 中披露安全漏洞。**

请通过以下任一私密渠道报告：

1. GitHub [私密漏洞报告](https://github.com/happy-momo/FastMe-RAG-Frame/security/advisories/new)（推荐）
2. 邮件：**962992787@qq.com**（标题注明 `[SECURITY]`）

请尽量提供：受影响版本、复现步骤 / PoC、影响评估。我们会在 **7 天内**确认收到，并在修复发布后公开致谢（除非你要求匿名）。

### 数据流与隐私边界（部署者必读）

FastMe RAG 的文档解析、拆解、向量化与存储**全部在本地执行**，框架本身不上传任何文档。
唯一的出站数据是问答时发送到你配置的 LLM 端点的 Prompt（问题 + 检索片段 + 会话历史）：

- 使用云端 LLM（通义 / OpenAI 等）时，检索片段会离开你的环境——涉密文档请评估合规性；
- 使用本地 LLM（Ollama / vLLM / LM Studio）可实现**全链路离线**；
- API Key 仅从 `.env` / 环境变量读取，请勿将 `.env` 提交到版本库（`.gitignore` 已默认排除）。

## English

### Supported Versions

| Version | Security fixes |
| --- | --- |
| 0.2.x | ✅ |
| < 0.2 | ❌ |

### Reporting a Vulnerability

**Please do NOT disclose security vulnerabilities in public issues.**

Report privately via either channel:

1. GitHub [private vulnerability reporting](https://github.com/happy-momo/FastMe-RAG-Frame/security/advisories/new) (preferred)
2. Email: **962992787@qq.com** (subject prefixed `[SECURITY]`)

Please include affected version, reproduction steps / PoC, and impact assessment. We will acknowledge within **7 days** and credit you after the fix ships (unless you prefer anonymity).

### Data Flow & Privacy Boundary (read before deploying)

Document parsing, splitting, embedding and storage all run **locally**; the framework itself never uploads documents.
The only outbound data is the prompt sent to your configured LLM endpoint (question + retrieved chunks + session history):

- With cloud LLMs, retrieved chunks leave your environment — assess compliance for confidential documents;
- With local LLMs (Ollama / vLLM / LM Studio) the whole pipeline stays **fully offline**;
- API keys are read from `.env` / environment variables only — never commit `.env` (excluded by default).