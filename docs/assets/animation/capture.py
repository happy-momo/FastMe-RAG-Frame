"""
逐帧捕获 three.js 动画 → 合成 README 用 GIF + 海报 PNG
Frame-by-frame capture of the three.js animation → GIF + poster for README.

用法 / Usage（先启动本地静态服务 / start a static server first）:
    python -m http.server 8931
    python docs/assets/animation/capture.py [--fps 12.5] [--width 880]
依赖 / Requires: pip install playwright pillow && python -m playwright install chromium
确定性动画（window.__seek）保证帧序列可复现，GIF 首尾无缝循环。
"""

import argparse
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = Path(__file__).parent.parent.parent.parent
OUT_DIR = ROOT / "docs" / "assets"
URL = "http://localhost:8931/docs/assets/animation/index.html"
LOOP = 8.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float, default=12.5)
    ap.add_argument("--width", type=int, default=880)
    ap.add_argument("--poster-t", type=float, default=5.2)
    args = ap.parse_args()

    n_frames = int(round(LOOP * args.fps))
    height = args.width // 2
    frames = []

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader"])
        page = browser.new_page(viewport={"width": 1280, "height": 640})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_function("window.__ready === true", timeout=30000)
        if errors:
            print("PAGE ERRORS:", errors)
            sys.exit(1)

        for i in range(n_frames):
            t = i / args.fps
            page.evaluate(f"window.__seek({t})")
            png = page.locator("#app").screenshot()
            img = Image.open(io.BytesIO(png)).convert("RGB")
            img = img.resize((args.width, height), Image.LANCZOS)
            frames.append(img)
            if i % 20 == 0:
                print(f"frame {i}/{n_frames} (t={t:.2f}s)")

        # 海报帧（全分辨率）/ poster frame at full resolution
        page.evaluate(f"window.__seek({args.poster_t})")
        poster_png = page.locator("#app").screenshot()
        poster = Image.open(io.BytesIO(poster_png)).convert("RGB")
        browser.close()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    poster_path = OUT_DIR / "pipeline-poster.png"
    poster.save(poster_path, optimize=True)
    print(f"poster: {poster_path} ({poster_path.stat().st_size / 1024:.0f} KB)")

    # 全局自适应调色板 + 无抖动（星空/渐变抖动噪点会大幅膨胀 GIF 体积）
    # Global palette + no dithering (starfield dither noise inflates GIF size)
    sample = Image.new("RGB", (args.width, height * 4))
    for j, idx in enumerate([0, n_frames // 3, 2 * n_frames // 3, n_frames - 1]):
        sample.paste(frames[idx], (0, j * height))
    palette_src = sample.quantize(colors=64, method=Image.MEDIANCUT)
    quantized = [f.quantize(palette=palette_src, dither=Image.NONE) for f in frames]

    gif_path = OUT_DIR / "pipeline.gif"
    quantized[0].save(
        gif_path,
        save_all=True,
        append_images=quantized[1:],
        duration=int(1000 / args.fps),
        loop=0,
        optimize=True,
        disposal=1,
    )
    size_mb = gif_path.stat().st_size / 1024 / 1024
    print(f"gif: {gif_path} ({size_mb:.2f} MB, {n_frames} frames @ {args.fps} fps)")
    if size_mb > 9.5:
        print("WARN: GIF 超过 GitHub 渲染友好上限(~10MB)，建议降低 --width 或 --fps")


if __name__ == "__main__":
    main()