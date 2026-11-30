#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于 ui-ux-pro-max 设计系统的【纯正超级大字版 · 产品实景辅助】宣发封面:
1. 16:9 标准宽屏封面 (1920 × 1080) -> media_kit/cover_16_9.png
2. 4:3 移动端/动态信息流推荐封面 (1440 × 1080) -> media_kit/cover_4_3.png

核心设计准则:
- 大字绝对统领全局 (占全屏 75%+ 视觉核心权重):
  - 115pt 纯白痛点题: 天天基金估值全面下线？
  - 148pt 琥珀金核爆主标: 手搓实时估值神器！
  - 64pt 极客天青副标: AI 截图一秒建仓 · 日内分时折线 · 连跌预警
- 产品真实切图作为辅助支撑:
  - 优雅安置于右下/下方区域，作为实盘可信证据，绝不喧宾夺主，与大字相得益彰
- 零 Emoji，严谨遵循 ui-ux-pro-max 调色板与排印层级
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
TEMP_DIR = SCRIPT_DIR / "temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD_PATH = Path(r"C:\Windows\Fonts\msyhbd.ttc")
FONT_REG_PATH = Path(r"C:\Windows\Fonts\msyh.ttc")

def get_font(size: int, bold: bool = True):
    path = FONT_BOLD_PATH if bold else FONT_REG_PATH
    if path.exists():
        try:
            return ImageFont.truetype(str(path), size)
        except Exception:
            pass
    return ImageFont.load_default()

def draw_radial_glow(img: Image.Image, cx: int, cy: int, radius: int, color: tuple):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    for r in range(radius, 0, -14):
        alpha = int(color[3] * (1.0 - (r / radius) ** 1.6))
        ov_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(color[0], color[1], color[2], alpha))
    return Image.alpha_composite(img, overlay)

def draw_text_shadow(draw: ImageDraw.ImageDraw, xy: tuple, text: str, font, fill: tuple, shadow_color=(0, 0, 0, 240), offset=(6, 6), anchor="mt"):
    x, y = xy
    ox, oy = offset
    draw.text((x + ox, y + oy), text, font=font, fill=shadow_color, anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)

def get_product_auxiliary_crop():
    """获取产品真实界面辅助切片"""
    p = TEMP_DIR / "layout_inspect" / "scene_3_mid.png"
    if p.exists():
        im = Image.open(p).convert("RGBA")
        return im.crop((45, 25, 1875, 935))
    return Image.new("RGBA", (1830, 910), (255, 255, 255, 255))

# -------------------------------------------------------------
# 1. 16:9 标准宽屏超级大字封面 (1920 × 1080)
# -------------------------------------------------------------
def generate_cover_16_9(output_path: Path):
    width, height = 1920, 1080
    img = Image.new("RGBA", (width, height), (10, 14, 26, 255))
    draw = ImageDraw.Draw(img)

    # 1. OLED 深空蓝黑底色
    for y in range(0, height, 4):
        p = y / height
        r = int(10 + (16 - 10) * p)
        g = int(14 + (22 - 14) * p)
        b = int(26 + (42 - 26) * p)
        draw.rectangle([0, y, width, min(height, y + 4)], fill=(r, g, b, 255))

    # 2. 顶级聚光灯效 (主标区域聚光 + 右下辅助切图微蓝光)
    img = draw_radial_glow(img, width // 2, 340, 680, (245, 158, 11, 48))
    img = draw_radial_glow(img, 1480, 780, 520, (59, 130, 246, 60))
    draw = ImageDraw.Draw(img)

    cx = width // 2

    # ------------------ 上半部：全屏震撼大字统领 ------------------
    # A. 顶栏小胶囊
    tag_str = "独立自研项目  ·  盘中毫秒级高频穿透  ·  全量开源"
    tag_font = get_font(23, bold=True)
    tb = draw.textbbox((0, 0), tag_str, font=tag_font)
    tw = tb[2] - tb[0]
    tbox = [cx - tw // 2 - 26, 65, cx + tw // 2 + 26, 110]
    draw.rounded_rectangle(tbox, radius=22, fill=(15, 23, 42, 230), outline=(245, 158, 11, 220), width=2)
    draw.ellipse([tbox[0] + 18, tbox[1] + 16, tbox[0] + 28, tbox[1] + 26], fill=(245, 158, 11))
    draw.text((cx + 8, 73), tag_str, fill=(251, 191, 36), font=tag_font, anchor="mt")

    # B. 超级大字 第 1 行 (痛点提问，115pt 极高冲击力纯白)
    f_title1 = get_font(115, bold=True)
    draw_text_shadow(draw, (cx, 140), "天天基金估值全面下线？", f_title1, fill=(248, 250, 252), offset=(6, 6), anchor="mt")

    # C. 超级大字 第 2 行 (破局主标，148pt 琥珀金核爆字重)
    f_title2 = get_font(148, bold=True)
    draw_text_shadow(draw, (cx, 280), "手搓实时估值神器！", f_title2, fill=(253, 224, 71), shadow_color=(180, 83, 9, 255), offset=(9, 9), anchor="mt")

    # D. 超级大字 第 3 行 (核心特性，64pt 极客天青)
    f_title3 = get_font(64, bold=True)
    draw_text_shadow(draw, (cx, 455), "AI 截图一秒建仓  ·  日内分时折线  ·  连跌预警", f_title3, fill=(56, 189, 248), shadow_color=(12, 74, 110, 240), offset=(5, 5), anchor="mt")

    # ------------------ 下半部：左侧特性 + 右侧辅助产品切图 ------------------
    # 左侧：3张核心特性 Bento 卡片
    lx = 90
    bento_w = 880
    bento_y = 565
    bento_items = [
        ("秒级高频穿透", "直连交易所撮合行情，股票十大重仓逐只加权，纯债久期模型", (59, 130, 246)),
        ("截图一键建仓", "内置多模态视觉大模型，自动解析支付宝/天天基金持仓金额与份额", (16, 185, 129)),
        ("连跌风险预警", "组合穿透与健康体检，重仓黄金/消费板块连续下行提前预警防踩坑", (239, 68, 68)),
    ]
    for b_idx, (b_title, b_sub, b_col) in enumerate(bento_items):
        by = bento_y + b_idx * 90
        bbox = [lx, by, lx + bento_w, by + 76]
        draw.rounded_rectangle(bbox, radius=16, fill=(15, 23, 42, 230), outline=(51, 65, 85), width=1)
        draw.rounded_rectangle([bbox[0], bbox[1], bbox[0] + 8, bbox[3]], radius=4, fill=b_col)
        draw.text((bbox[0] + 28, by + 12), b_title, fill=(255, 255, 255), font=get_font(23, bold=True))
        draw.text((bbox[0] + 28, by + 42), b_sub, fill=(148, 163, 184), font=get_font(16, bold=False))

    # 左侧底部行动条
    cta_box = [lx, 850, lx + bento_w, 960]
    draw.rounded_rectangle(cta_box, radius=18, fill=(29, 78, 216), outline=(96, 165, 250), width=2)
    draw.text((cta_box[0] + 32, cta_box[1] + 18), "在线体验网址：https://fund.trythis.pw/    |    GitHub 完整源码开源", fill=(255, 255, 255), font=get_font(25, bold=True))
    draw.text((cta_box[0] + 32, cta_box[1] + 62), "彻底告别下午2点半盲猜开盲盒！求【点赞、投币、收藏】一键三连！❤️", fill=(253, 224, 71), font=get_font(18, bold=True))

    # 右侧：真实产品界面辅助切图卡片 (作为权威佐证)
    aux_x = 1010
    aux_w = width - aux_x - 90
    aux_h = 395
    aux_y = 565

    # 浮空阴影
    for s_i in range(24, 0, -4):
        s_alpha = int(80 * (1.0 - s_i / 24))
        draw.rounded_rectangle([aux_x - s_i, aux_y - s_i + 12, aux_x + aux_w + s_i, aux_y + aux_h + s_i + 14], radius=20, fill=(0, 0, 0, s_alpha))

    # 边框辉光
    draw.rounded_rectangle([aux_x - 2, aux_y - 2, aux_x + aux_w + 2, aux_y + aux_h + 2], radius=18, outline=(56, 189, 248, 180), width=2)

    # 贴入真实产品界面切图
    prod_crop = get_product_auxiliary_crop()
    scaled_aux = prod_crop.resize((aux_w, aux_h), Image.Resampling.LANCZOS)
    mask_aux = Image.new("L", (aux_w, aux_h), 0)
    ImageDraw.Draw(mask_aux).rounded_rectangle([0, 0, aux_w, aux_h], radius=18, fill=255)
    img.paste(scaled_aux, (aux_x, aux_y), mask_aux)

    # 辅助切图顶部挂载轻量说明徽章
    aux_badge = [aux_x + 16, aux_y + 14, aux_x + 240, aux_y + 44]
    draw.rounded_rectangle(aux_badge, radius=15, fill=(15, 23, 42, 235), outline=(34, 197, 94), width=1)
    draw.ellipse([aux_badge[0] + 14, aux_badge[1] + 10, aux_badge[0] + 22, aux_badge[1] + 18], fill=(34, 197, 94))
    draw.text((aux_badge[0] + 32, aux_badge[1] + 6), "真实系统盘中运行大盘", fill=(240, 253, 244), font=get_font(13, bold=True))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), "PNG")
    print(f"✅ 成功生成 16:9 【超级大字统领 + 辅助产品切图】封面: {output_path} ({width}x{height})")

# -------------------------------------------------------------
# 2. 4:3 移动端超级大字封面 (1440 × 1080)
# -------------------------------------------------------------
def generate_cover_4_3(output_path: Path):
    width, height = 1440, 1080
    img = Image.new("RGBA", (width, height), (10, 14, 26, 255))
    draw = ImageDraw.Draw(img)

    for y in range(0, height, 4):
        p = y / height
        r = int(10 + (16 - 10) * p)
        g = int(14 + (22 - 14) * p)
        b = int(26 + (42 - 26) * p)
        draw.rectangle([0, y, width, min(height, y + 4)], fill=(r, g, b, 255))

    img = draw_radial_glow(img, 720, 280, 560, (245, 158, 11, 50))
    img = draw_radial_glow(img, 720, 750, 580, (59, 130, 246, 60))
    draw = ImageDraw.Draw(img)

    cx = width // 2

    # 1. 顶栏小胶囊
    tag_str = "独立自研项目  ·  盘中毫秒级高频穿透  ·  全量开源"
    tag_font = get_font(21, bold=True)
    tb = draw.textbbox((0, 0), tag_str, font=tag_font)
    tw = tb[2] - tb[0]
    tbox = [cx - tw // 2 - 24, 55, cx + tw // 2 + 24, 98]
    draw.rounded_rectangle(tbox, radius=22, fill=(15, 23, 42, 220), outline=(245, 158, 11, 200), width=2)
    draw.ellipse([tbox[0] + 18, tbox[1] + 16, tbox[0] + 28, tbox[1] + 26], fill=(245, 158, 11))
    draw.text((cx + 6, 63), tag_str, fill=(251, 191, 36), font=tag_font, anchor="mt")

    # 2. 标题 Line 1 (100pt 纯白痛点大字)
    f_title1 = get_font(100, bold=True)
    draw_text_shadow(draw, (cx, 125), "天天基金估值全面下线？", f_title1, fill=(248, 250, 252), offset=(5, 5), anchor="mt")

    # 3. 标题 Line 2 (132pt 琥珀金巨标)
    f_title2 = get_font(132, bold=True)
    draw_text_shadow(draw, (cx, 245), "手搓实时估值神器！", f_title2, fill=(253, 224, 71), shadow_color=(180, 83, 9, 250), offset=(8, 8), anchor="mt")

    # 4. 副标 Line 3 (54pt 科技天青)
    f_title3 = get_font(54, bold=True)
    draw_text_shadow(draw, (cx, 400), "AI 截图一秒建仓  ·  日内分时折线  ·  连跌预警", f_title3, fill=(56, 189, 248), shadow_color=(12, 74, 110, 240), offset=(4, 4), anchor="mt")

    # 5. 下半部分：真实产品大盘辅助切图视窗 (辅助证明)
    prod_crop = get_product_auxiliary_crop()
    win_w = 1320
    win_h = 390
    win_x = (width - win_w) // 2
    win_y = 485

    for s_i in range(22, 0, -4):
        s_alpha = int(80 * (1.0 - s_i / 22))
        draw.rounded_rectangle([win_x - s_i, win_y - s_i + 12, win_x + win_w + s_i, win_y + win_h + s_i + 14], radius=22, fill=(0, 0, 0, s_alpha))

    draw.rounded_rectangle([win_x - 2, win_y - 2, win_x + win_w + 2, win_y + win_h + 2], radius=20, outline=(56, 189, 248, 180), width=2)
    
    scaled_prod = prod_crop.resize((win_w, win_h), Image.Resampling.LANCZOS)
    mask_ui = Image.new("L", (win_w, win_h), 0)
    ImageDraw.Draw(mask_ui).rounded_rectangle([0, 0, win_w, win_h], radius=18, fill=255)
    img.paste(scaled_prod, (win_x, win_y), mask_ui)

    # 辅助切图标签
    live_badge = [win_x + 18, win_y + 14, win_x + 230, win_y + 44]
    draw.rounded_rectangle(live_badge, radius=15, fill=(15, 23, 42, 235), outline=(34, 197, 94), width=1)
    draw.ellipse([live_badge[0] + 14, live_badge[1] + 10, live_badge[0] + 22, live_badge[1] + 18], fill=(34, 197, 94))
    draw.text((live_badge[0] + 32, live_badge[1] + 6), "真实系统盘中运行大盘", fill=(240, 253, 244), font=get_font(13, bold=True))

    # 6. 底部行动呼吁条
    cta_box = [win_x, 905, win_x + win_w, 1010]
    draw.rounded_rectangle(cta_box, radius=18, fill=(29, 78, 216), outline=(96, 165, 250), width=2)
    draw.text((cx, cta_box[1] + 18), "在线体验网址：https://fund.trythis.pw/    |    GitHub 完整源码开源", fill=(255, 255, 255), font=get_font(26, bold=True), anchor="mt")
    draw.text((cx, cta_box[1] + 62), "彻底告别下午2点半盲猜开盲盒！觉得好用求【点赞、投币、收藏】一键三连！", fill=(253, 224, 71), font=get_font(19, bold=True), anchor="mt")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), "PNG")
    print(f"✅ 成功生成 4:3 【超级大字统领 + 辅助产品切图】封面: {output_path} ({width}x{height})")

if __name__ == "__main__":
    generate_cover_16_9(SCRIPT_DIR / "cover_16_9.png")
    generate_cover_4_3(SCRIPT_DIR / "cover_4_3.png")
