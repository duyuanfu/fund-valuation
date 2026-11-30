#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速渲染 8 个分镜的第 0 帧与第 50% 动态帧，用于检查排版与无空隙布局
"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# 导入 build_promo_video 的核心配置
import build_promo_video as bp

OUTPUT_DIR = bp.SCRIPT_DIR / "temp" / "layout_inspect"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

card_box = [45, 25, bp.WIDTH - 45, 935]

for sc in bp.SCENES:
    sid = sc["id"]
    for phase_name, f_idx in [("start", 0), ("mid", 60)]:
        img = Image.new("RGB", (bp.WIDTH, bp.HEIGHT), (248, 250, 252))
        draw = ImageDraw.Draw(img)

        bp.draw_gradient_background(draw, f_idx)
        bp.draw_main_window(draw, card_box, sc["tag"])
        bp.render_scene_content(draw, sc, card_box, f_idx, 120)
        bp.draw_floating_subtitle_bar(draw, sc["subtitle_text"])

        out_path = OUTPUT_DIR / f"scene_{sid}_{phase_name}.png"
        img.save(out_path)
        print(f"Rendered: {out_path.name}")

print("All sample frames rendered successfully!")
