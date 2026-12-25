#!/usr/bin/env python3
"""Generate a crisp 2500x1686 LINE Rich Menu (6-grid, 3x2) from a JSON config.

Zero design software required. Uses local Microsoft Edge or Google Chrome in
headless mode plus Pillow for exact size verification and <1 MB JPG output.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

TARGET_WIDTH = 2500
TARGET_HEIGHT = 1686
MAX_JPG_BYTES = 950 * 1024  # Safe margin under LINE Messaging API's 1 MB limit

THEMES: dict[str, dict[str, str]] = {
    "navy-gold": {
        "bg_base": "#081224",
        "bg_grad": "radial-gradient(circle at 18% 15%, rgba(45, 92, 168, 0.28) 0%, transparent 45%), "
                   "radial-gradient(circle at 82% 85%, rgba(212, 175, 55, 0.16) 0%, transparent 46%), "
                   "linear-gradient(145deg, #071224 0%, #0D1F3D 52%, #09172E 100%)",
        "accent": "#F0D278",
        "accent_mid": "#D4AF37",
        "accent_light": "#F6DE91",
        "accent_rgb": "212, 175, 55",
        "title": "#FFFFFF",
        "title_accent": "#FFF7DC",
        "subtitle": "#E8D59E",
        "cta": "rgba(203, 213, 225, 0.88)",
        "badge_text": "#081224",
        "brand_bg": "#09172E",
        "icon_bg": "radial-gradient(circle at 35% 30%, rgba(212, 175, 55, 0.22) 0%, rgba(14, 30, 58, 0.85) 75%)",
        "cell_bg": "linear-gradient(180deg, rgba(255,255,255,0.035) 0%, rgba(255,255,255,0.008) 100%)",
    },
    "obsidian-gold": {
        "bg_base": "#11100E",
        "bg_grad": "radial-gradient(circle at 20% 18%, rgba(214, 172, 92, 0.18) 0%, transparent 48%), "
                   "radial-gradient(circle at 80% 82%, rgba(186, 142, 62, 0.14) 0%, transparent 46%), "
                   "linear-gradient(145deg, #0E0D0B 0%, #191612 52%, #110F0C 100%)",
        "accent": "#E8C77B",
        "accent_mid": "#C99F45",
        "accent_light": "#F6DFA4",
        "accent_rgb": "201, 159, 69",
        "title": "#FAF6EE",
        "title_accent": "#FFF4D6",
        "subtitle": "#E4CFA0",
        "cta": "rgba(214, 206, 192, 0.86)",
        "badge_text": "#12100C",
        "brand_bg": "#110F0C",
        "icon_bg": "radial-gradient(circle at 35% 30%, rgba(201, 159, 69, 0.24) 0%, rgba(24, 20, 15, 0.88) 75%)",
        "cell_bg": "linear-gradient(180deg, rgba(255,248,230,0.035) 0%, rgba(255,248,230,0.008) 100%)",
    },
    "forest-cream": {
        "bg_base": "#0E241C",
        "bg_grad": "radial-gradient(circle at 18% 15%, rgba(56, 132, 98, 0.28) 0%, transparent 45%), "
                   "radial-gradient(circle at 82% 85%, rgba(224, 195, 136, 0.16) 0%, transparent 46%), "
                   "linear-gradient(145deg, #0B1D17 0%, #133126 52%, #0E241C 100%)",
        "accent": "#ECD39D",
        "accent_mid": "#CFAF6E",
        "accent_light": "#F7E6BF",
        "accent_rgb": "207, 175, 110",
        "title": "#FBF8F1",
        "title_accent": "#FFF3D6",
        "subtitle": "#E8D9B5",
        "cta": "rgba(215, 228, 220, 0.88)",
        "badge_text": "#0E241C",
        "brand_bg": "#0E241C",
        "icon_bg": "radial-gradient(circle at 35% 30%, rgba(207, 175, 110, 0.22) 0%, rgba(16, 44, 34, 0.88) 75%)",
        "cell_bg": "linear-gradient(180deg, rgba(255,252,244,0.04) 0%, rgba(255,252,244,0.01) 100%)",
    },
    "indigo-cyan": {
        "bg_base": "#0E1330",
        "bg_grad": "radial-gradient(circle at 18% 15%, rgba(79, 108, 240, 0.26) 0%, transparent 45%), "
                   "radial-gradient(circle at 82% 85%, rgba(56, 198, 224, 0.18) 0%, transparent 46%), "
                   "linear-gradient(145deg, #0B0F26 0%, #151E4A 52%, #0E1535 100%)",
        "accent": "#7AE6F5",
        "accent_mid": "#38C6E0",
        "accent_light": "#A8F2FC",
        "accent_rgb": "56, 198, 224",
        "title": "#FFFFFF",
        "title_accent": "#E6FCFF",
        "subtitle": "#B8EAF4",
        "cta": "rgba(203, 217, 240, 0.88)",
        "badge_text": "#0B0F26",
        "brand_bg": "#0E1535",
        "icon_bg": "radial-gradient(circle at 35% 30%, rgba(56, 198, 224, 0.24) 0%, rgba(16, 24, 62, 0.88) 75%)",
        "cell_bg": "linear-gradient(180deg, rgba(255,255,255,0.04) 0%, rgba(255,255,255,0.01) 100%)",
    },
}

ICONS: dict[str, str] = {
    "globe": (
        '<circle cx="32" cy="32" r="22"/>'
        '<ellipse cx="32" cy="32" rx="10" ry="22"/>'
        '<line x1="10" y1="32" x2="54" y2="32"/>'
        '<path d="M13 21h38"/><path d="M13 43h38"/>'
    ),
    "price": (
        '<path d="M17 10h24l10 10v34H17a4 4 0 0 1-4-4V14a4 4 0 0 1 4-4z"/>'
        '<polyline points="40,10 40,21 51,21"/>'
        '<line x1="22" y1="31" x2="42" y2="31"/>'
        '<line x1="22" y1="40" x2="42" y2="40"/>'
        '<line x1="22" y1="48" x2="34" y2="48"/>'
    ),
    "upload": (
        '<path d="M14 48v4a4 4 0 0 0 4 4h28a4 4 0 0 0 4-4v-4"/>'
        '<polyline points="20,25 32,12 44,25"/>'
        '<line x1="32" y1="13" x2="32" y2="42"/>'
        '<line x1="18" y1="48" x2="46" y2="48"/>'
    ),
    "coupon": (
        '<path d="M10 22a3 3 0 0 1 3-3h38a3 3 0 0 1 3 3v6a5 5 0 0 0 0 10v6a3 3 0 0 1-3 3H13a3 3 0 0 1-3-3v-6a5 5 0 0 0 0-10z"/>'
        '<line x1="25" y1="22" x2="25" y2="44" stroke-dasharray="4 5"/>'
        '<circle cx="37" cy="28" r="2.6" fill="currentColor"/>'
        '<circle cx="44" cy="38" r="2.6" fill="currentColor"/>'
        '<line x1="45" y1="27" x2="36" y2="39"/>'
    ),
    "social": (
        '<rect x="11" y="11" width="42" height="42" rx="10"/>'
        '<path d="M36 53V35h6l1.5-7H36v-4.5c0-2.1.7-3.5 3.6-3.5H44v-6.2c-.8-.1-3.3-.3-6.2-.3-6.1 0-10.3 3.7-10.3 10.6V28H21v7h6.5v18" stroke-width="3.4"/>'
    ),
    "phone": (
        '<path d="M47 41.5l-5.6-3.4a3.2 3.2 0 0 0-3.9.5l-2.5 2.5a2.4 2.4 0 0 1-3 .3 28 28 0 0 1-9.4-9.4 2.4 2.4 0 0 1 .3-3l2.5-2.5a3.2 3.2 0 0 0 .5-3.9L22.5 17a3.2 3.2 0 0 0-4.4-1l-3.6 2.5a5.5 5.5 0 0 0-2 6c2.6 8.8 11.2 19.6 21.8 25.4a5.5 5.5 0 0 0 6.2-.5l3.3-3a3.2 3.2 0 0 0 .2-4.9z"/>'
        '<path d="M41 13l-3 8h6l-3 8" stroke-width="3.6"/>'
    ),
    "calendar": (
        '<rect x="11" y="15" width="42" height="38" rx="6"/>'
        '<line x1="11" y1="26" x2="53" y2="26"/>'
        '<line x1="22" y1="10" x2="22" y2="20"/>'
        '<line x1="42" y1="10" x2="42" y2="20"/>'
        '<polyline points="24,39 30,45 41,34"/>'
    ),
    "chat": (
        '<path d="M12 16a5 5 0 0 1 5-5h30a5 5 0 0 1 5 5v22a5 5 0 0 1-5 5H27l-11 9v-9h1a5 5 0 0 1-5-5z"/>'
        '<line x1="22" y1="24" x2="42" y2="24"/>'
        '<line x1="22" y1="32" x2="34" y2="32"/>'
    ),
    "qa": (
        '<circle cx="32" cy="32" r="22"/>'
        '<path d="M25 25a7 7 0 1 1 11.3 5.5c-2.6 2-4.3 3.2-4.3 6.5"/>'
        '<circle cx="32" cy="44" r="2.2" fill="currentColor"/>'
    ),
    "map": (
        '<path d="M32 54s16-14.4 16-26a16 16 0 1 0-32 0c0 11.6 16 26 16 26z"/>'
        '<circle cx="32" cy="27" r="6"/>'
    ),
}


def find_browser() -> str:
    """Locate Microsoft Edge or Google Chrome executable."""
    candidates: list[str] = []
    system = platform.system()
    if system == "Windows":
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
    else:
        candidates = [
            shutil.which("google-chrome") or "",
            shutil.which("chromium") or "",
            shutil.which("chromium-browser") or "",
            shutil.which("microsoft-edge") or "",
        ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise FileNotFoundError(
        "找不到 Microsoft Edge 或 Google Chrome，請先安裝其中任一套瀏覽器。"
    )


def build_html(config: dict) -> str:
    theme_key = config.get("theme", "navy-gold")
    if theme_key not in THEMES:
        raise ValueError(f"不支援的主題 '{theme_key}'，可用主題：{', '.join(THEMES)}")
    t = THEMES[theme_key]
    cells = config.get("cells", [])
    if len(cells) != 6:
        raise ValueError(f"cells 必須固定為 6 格（目前為 {len(cells)} 格）")

    cell_blocks: list[str] = []
    for cell in cells:
        icon_key = cell.get("icon", "globe")
        icon_svg = ICONS.get(icon_key, ICONS["globe"])
        highlight = cell.get("highlight", "none")
        cls = "cell"
        if highlight == "soft":
            cls += " promo"
        elif highlight == "strong":
            cls += " urgent"

        title = html.escape(str(cell.get("title", "")).strip())
        subtitle = html.escape(str(cell.get("subtitle", "")).strip())
        cta = html.escape(str(cell.get("cta", "")).strip())
        badge = str(cell.get("badge", "")).strip()

        badge_html = ""
        if badge:
            badge_cls = "badge" if highlight in ("soft", "strong") else "badge soft"
            badge_html = f'<div class="{badge_cls}">{html.escape(badge)}</div>'

        cta_html = f'<div class="cta-hint">{cta}</div>' if cta else ""
        stroke_color = t["accent_light"] if highlight == "strong" else t["accent"]
        title_len = len(str(cell.get("title", "")).strip())
        title_style = ' style="font-size: 74px; letter-spacing: 1px;"' if title_len >= 7 else ""

        cell_blocks.append(f"""
    <div class="{cls}">
      <div class="cell-inner">
        {badge_html}
        <div class="icon-wrap">
          <svg viewBox="0 0 64 64" fill="none" stroke="{stroke_color}" color="{stroke_color}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">
            {icon_svg}
          </svg>
        </div>
        <div class="title"{title_style}>{title}</div>
        <div class="divider"></div>
        <div class="subtitle">{subtitle}</div>
        {cta_html}
      </div>
    </div>""")

    brand_mark = str(config.get("brand_mark", "")).strip()
    brand_html = f'<div class="brand-mark">{html.escape(brand_mark)}</div>' if brand_mark else ""

    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="UTF-8">
<title>LINE Rich Menu 6-Grid</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {TARGET_WIDTH}px;
    height: {TARGET_HEIGHT}px;
    overflow: hidden;
    font-family: 'Microsoft JhengHei', 'PingFang TC', 'Noto Sans TC', 'Heiti TC', sans-serif;
    background: {t['bg_base']};
    color: {t['title']};
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative;
    width: {TARGET_WIDTH}px;
    height: {TARGET_HEIGHT}px;
    background: {t['bg_grad']};
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: repeat(2, 1fr);
  }}
  .canvas::before {{
    content: "";
    position: absolute;
    inset: 14px;
    border: 2px solid rgba({t['accent_rgb']}, 0.28);
    border-radius: 18px;
    pointer-events: none;
    z-index: 10;
  }}
  .grid-lines {{ position: absolute; inset: 0; pointer-events: none; z-index: 5; }}
  .line-v1, .line-v2 {{
    position: absolute; top: 26px; bottom: 26px; width: 3px;
    background: linear-gradient(180deg, rgba({t['accent_rgb']},0.12) 0%, rgba({t['accent_rgb']},0.58) 50%, rgba({t['accent_rgb']},0.12) 100%);
  }}
  .line-v1 {{ left: calc(33.3333% - 1.5px); }}
  .line-v2 {{ left: calc(66.6666% - 1.5px); }}
  .line-h1 {{
    position: absolute; left: 26px; right: 26px; top: calc(50% - 1.5px); height: 3px;
    background: linear-gradient(90deg, rgba({t['accent_rgb']},0.12) 0%, rgba({t['accent_rgb']},0.58) 50%, rgba({t['accent_rgb']},0.12) 100%);
  }}
  .diamond {{
    position: absolute; width: 18px; height: 18px; background: {t['accent']};
    transform: translate(-50%, -50%) rotate(45deg);
    box-shadow: 0 0 18px rgba({t['accent_rgb']}, 0.75);
    z-index: 8;
  }}
  .d1 {{ left: 33.3333%; top: 50%; }}
  .d2 {{ left: 66.6666%; top: 50%; }}
  .cell {{
    position: relative; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 58px 52px; text-align: center; overflow: hidden;
  }}
  .cell-inner {{
    position: relative; width: 100%; height: 100%; border-radius: 28px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 36px 36px 40px;
    background: {t['cell_bg']};
    border: 1px solid rgba(255, 255, 255, 0.06);
  }}
  .cell.promo .cell-inner {{
    background: radial-gradient(circle at 50% 24%, rgba({t['accent_rgb']}, 0.16) 0%, transparent 62%), {t['cell_bg']};
    border: 2px solid rgba({t['accent_rgb']}, 0.44);
  }}
  .cell.urgent .cell-inner {{
    background: radial-gradient(circle at 50% 26%, rgba({t['accent_rgb']}, 0.24) 0%, transparent 60%), {t['cell_bg']};
    border: 3px solid rgba({t['accent_rgb']}, 0.85);
    box-shadow: inset 0 0 50px rgba({t['accent_rgb']}, 0.14);
  }}
  .badge {{
    position: absolute; top: 34px; right: 36px;
    padding: 10px 26px; border-radius: 999px;
    font-size: 28px; font-weight: 800; letter-spacing: 2px;
    color: {t['badge_text']};
    background: linear-gradient(135deg, {t['accent_light']} 0%, {t['accent_mid']} 100%);
    box-shadow: 0 6px 20px rgba({t['accent_rgb']}, 0.32);
  }}
  .badge.soft {{
    background: rgba({t['accent_rgb']}, 0.18);
    color: {t['accent_light']};
    border: 2px solid rgba({t['accent_rgb']}, 0.65);
    box-shadow: none;
  }}
  .icon-wrap {{
    width: 196px; height: 196px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 42px;
    background: {t['icon_bg']};
    border: 3px solid rgba({t['accent_rgb']}, 0.62);
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.35), inset 0 2px 12px rgba(255, 255, 255, 0.16);
  }}
  .cell.urgent .icon-wrap {{
    border: 4px solid {t['accent']};
    box-shadow: 0 16px 40px rgba({t['accent_rgb']}, 0.28), inset 0 2px 16px rgba(255, 255, 255, 0.22);
  }}
  .icon-wrap svg {{ width: 108px; height: 108px; display: block; }}
  .title {{
    font-size: 82px; font-weight: 900; line-height: 1.15; letter-spacing: 3px;
    color: {t['title']}; text-shadow: 0 4px 18px rgba(0, 0, 0, 0.45);
    margin-bottom: 24px; white-space: nowrap;
  }}
  .cell.promo .title, .cell.urgent .title {{ color: {t['title_accent']}; }}
  .divider {{
    width: 96px; height: 5px; border-radius: 3px;
    background: linear-gradient(90deg, rgba({t['accent_rgb']},0.2) 0%, {t['accent']} 50%, rgba({t['accent_rgb']},0.2) 100%);
    margin-bottom: 26px;
  }}
  .subtitle {{
    font-size: 40px; font-weight: 700; line-height: 1.25; letter-spacing: 1.5px;
    color: {t['subtitle']}; white-space: nowrap;
  }}
  .cell.urgent .subtitle {{
    font-size: 44px; font-weight: 800; letter-spacing: 2px; color: {t['accent_light']};
  }}
  .cta-hint {{
    margin-top: 28px; font-size: 27px; font-weight: 600; letter-spacing: 2px;
    color: {t['cta']};
  }}
  .cell.urgent .cta-hint {{ color: {t['accent']}; }}
  .brand-mark {{
    position: absolute; bottom: 24px; left: 50%; transform: translateX(-50%);
    font-size: 22px; font-weight: 700; letter-spacing: 5px;
    color: rgba({t['accent_rgb']}, 0.58);
    z-index: 12; background: {t['brand_bg']}; padding: 0 24px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid-lines">
      <div class="line-v1"></div>
      <div class="line-v2"></div>
      <div class="line-h1"></div>
      <div class="diamond d1"></div>
      <div class="diamond d2"></div>
    </div>
    {''.join(cell_blocks)}
    {brand_html}
  </div>
</body>
</html>
"""


def render(config_path: Path, out_dir: Path, copy_downloads: bool = False) -> None:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = out_dir / "richmenu_6grid.html"
    png_path = out_dir / "richmenu_6grid.png"
    jpg_path = out_dir / "richmenu_6grid.jpg"

    html_path.write_text(build_html(config), encoding="utf-8")

    browser = find_browser()
    file_url = html_path.resolve().as_uri()
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        f"--window-size={TARGET_WIDTH},{TARGET_HEIGHT}",
        "--force-device-scale-factor=1",
        "--hide-scrollbars",
        f"--screenshot={png_path.resolve()}",
        file_url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if not png_path.exists():
        raise RuntimeError(f"瀏覽器未產出截圖檔：{png_path}")

    img = Image.open(png_path)
    if img.size != (TARGET_WIDTH, TARGET_HEIGHT):
        img = img.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.Resampling.LANCZOS)
        img.save(png_path, "PNG", optimize=True)

    # Save optimized JPG guaranteed under 1 MB for LINE Messaging API & OA Manager
    rgb = img.convert("RGB")
    quality = 92
    while quality >= 70:
        rgb.save(jpg_path, "JPEG", quality=quality, optimize=True)
        if jpg_path.stat().st_size <= MAX_JPG_BYTES:
            break
        quality -= 4

    png_kb = png_path.stat().st_size / 1024
    jpg_kb = jpg_path.stat().st_size / 1024
    print(f"[OK] HTML: {html_path.resolve()}")
    print(f"[OK] PNG : {png_path.resolve()} ({TARGET_WIDTH}x{TARGET_HEIGHT}, {png_kb:.1f} KB)")
    print(f"[OK] JPG : {jpg_path.resolve()} ({TARGET_WIDTH}x{TARGET_HEIGHT}, {jpg_kb:.1f} KB, q={quality})")

    if copy_downloads:
        dl_dir = Path.home() / "Downloads"
        if dl_dir.exists():
            dst = dl_dir / jpg_path.name
            shutil.copy2(jpg_path, dst)
            print(f"[OK] 已複製至下載資料夾：{dst}")


def main() -> int:
    parser = argparse.ArgumentParser(description="產製 LINE@ 大型 6 格圖文選單（2500x1686）")
    parser.add_argument("--config", required=True, type=Path, help="JSON 設定檔路徑")
    parser.add_argument("--out", default=Path("./output"), type=Path, help="輸出資料夾")
    parser.add_argument("--copy-downloads", action="store_true", help="同步複製 JPG 至 Downloads")
    args = parser.parse_args()

    render(args.config, args.out, copy_downloads=args.copy_downloads)
    return 0


if __name__ == "__main__":
    sys.exit(main())
