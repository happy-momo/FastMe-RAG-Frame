# FastMe RAG 动画资产 / Animation Assets

本目录包含 README 顶部流水线动画的完整源码与再生成工具链。
This directory contains the source and regeneration toolchain for the README hero animation.

## 文件说明 / Files

| 文件 | 说明 |
|------|------|
| `index.html` | three.js 实时动画页面（8 秒确定性无缝循环，含中英双语标注） |
| `vendor/three.module.min.js` | three.js r160 本地化依赖（离线可用，无 CDN） |
| `capture.py` | Playwright 逐帧捕获 → GIF/PNG 合成脚本 |
| `../pipeline.gif` | README 嵌入的动画 GIF（880×440, 100 帧, ~3.4MB） |
| `../pipeline-poster.png` | 高分辨率海报帧（1280×640） |
| `../social-preview.png` | GitHub 社交预览图（1280×640，需在仓库 Settings 手动上传） |

## 本地预览 / Local Preview

```bash
python -m http.server 8931
# 打开 http://localhost:8931/docs/assets/animation/
```

支持 `?t=5.2` 查询参数定格到任意时刻（0–8 秒）。
Supports `?t=5.2` to freeze at any moment (0–8s).

## 重新生成 GIF / Regenerate the GIF

```bash
pip install playwright pillow
python -m playwright install chromium
python -m http.server 8931            # 保持运行 / keep running
python docs/assets/animation/capture.py --width 880 --fps 12.5
```

动画完全确定性（种子随机 + `window.__seek(t)`），任何机器上生成的帧序列一致。
The animation is fully deterministic (seeded RNG + `window.__seek(t)`); frame sequences are reproducible on any machine.

## 动画时间轴 / Timeline

| 时间 | 事件 |
|------|------|
| 0.0–8.0s | 四色文档流 → 拆解器 → chunk 流入向量点阵（常驻） |
| 1.0–3.0s | 元数据标签环绕拆解器（device_id / fault_code / line_id / work_order_id） |
| 3.2–4.5s | 用户问题光点进入，场景路由环高亮 fault_diagnosis |
| 4.7–6.2s | 5 个命中向量点亮，金色弧线光束汇入 LLM 核心 |
| 6.2–7.8s | 溯源答案卡浮现后淡出（无缝衔接下一循环） |

## GitHub Pages 部署 / Pages Deployment

仓库 Settings → Pages → Source 选择 `frame-0.2` 分支 + `/docs` 目录，
动画即可通过 `https://happy-momo.github.io/FastMe-RAG-Frame/assets/animation/` 访问
（README 中的动画链接指向该地址）。