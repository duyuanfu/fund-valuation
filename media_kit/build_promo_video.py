#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基金实时估值系统 - B站爆款宣传视频流水线 (高节奏快切 + 满幅合理排版版)
解决:
1. 界面停留不拖沓: 单场景 3.8~4.4 秒高密度节奏，场景内每 2 秒动态焦点跃迁，告别枯燥停留
2. 页面布局深度优化: 彻底填补 210px 底部空白，卡片全幅延展至 y=905，视觉呼吸感与专业度拉满
3. 8大核心功能全景: AI识图截图建仓、持仓透视与黄金消费下行预警、14:30微信与21:30邮件离线双推、日内分时、双核穿透
"""

import os
import sys
import math
import struct
import wave
import asyncio
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# 目录配置
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR
TEMP_DIR = OUTPUT_DIR / "temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

FINAL_VIDEO_PATH = OUTPUT_DIR / "fund_valuation_promo.mp4"
PROMO_KIT_PATH = OUTPUT_DIR / "BILIBILI_PROMO_KIT.md"

# 基础规格
WIDTH, HEIGHT = 1920, 1080
FPS = 30
SAMPLE_RATE = 44100

# 字体配置 (Windows 微软雅黑)
FONT_PATHS = [
    Path(r"C:\Windows\Fonts\msyhbd.ttc"),
    Path(r"C:\Windows\Fonts\msyh.ttc"),
    Path(r"C:\Windows\Fonts\simhei.ttf"),
]

def get_font(size: int, bold: bool = True):
    for fp in FONT_PATHS:
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size)
            except Exception:
                pass
    return ImageFont.load_default()

FONT_HERO = get_font(52, bold=True)
FONT_TITLE = get_font(38, bold=True)
FONT_SUBTITLE = get_font(20, bold=False)
FONT_CARD_TITLE = get_font(24, bold=True)
FONT_BIG_NUM = get_font(34, bold=True)
FONT_MEDIUM_NUM = get_font(22, bold=True)
FONT_BODY = get_font(18, bold=False)
FONT_BODY_BOLD = get_font(18, bold=True)
FONT_CAPTION = get_font(14, bold=False)
FONT_SUBTITLE_BAR = get_font(24, bold=True)

# 矢量图形辅助函数
def draw_vector_alert_badge(draw: ImageDraw.ImageDraw, x: int, y: int, radius: int = 11, bg_color=(239, 68, 68)):
    draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=bg_color)
    draw.line([(x, y - radius + 5), (x, y + 1)], fill=(255, 255, 255), width=3)
    draw.ellipse([x - 2, y + radius - 6, x + 2, y + radius - 2], fill=(255, 255, 255))

def draw_vector_check_badge(draw: ImageDraw.ImageDraw, x: int, y: int, radius: int = 10, bg_color=(16, 185, 129)):
    draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=bg_color)
    draw.line([(x - 4, y), (x - 1, y + 4)], fill=(255, 255, 255), width=2)
    draw.line([(x - 1, y + 4), (x + 5, y - 4)], fill=(255, 255, 255), width=2)

def draw_vector_cross_badge(draw: ImageDraw.ImageDraw, x: int, y: int, radius: int = 10, bg_color=(239, 68, 68)):
    draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=bg_color)
    draw.line([(x - 4, y - 4), (x + 4, y + 4)], fill=(255, 255, 255), width=2)
    draw.line([(x + 4, y - 4), (x - 4, y + 4)], fill=(255, 255, 255), width=2)

# 8 大场景精炼脚本 (语速加快，单场景 3.8 ~ 4.4 秒，极具吸引力)
SCENES = [
    {
        "id": 1,
        "tag": "痛点暴击 · 告别盲盒",
        "title": "官方估值全面下架，下午2点半还在盲猜？",
        "subtitle": "大盘剧烈波动 · 盘中两眼一抹黑 · 晚上8点被迫开盲盒！",
        "tts_text": "官方估值下线后，每天下午两点半大盘乱跳，手里基金赚亏全靠盲猜？",
        "subtitle_text": "官方估值下线后，每天下午两点半大盘乱跳，收益全靠盲猜？",
    },
    {
        "id": 2,
        "tag": "自选大盘 · 秒级分时脉冲",
        "title": "直通公开撮合行情 · 独家日内分时脉冲曲线",
        "subtitle": "代码批量导入 · 拖拽吸附排序 · 240点动态分时走势图秒级更新",
        "tts_text": "自选大盘直通交易所行情，代码批量秒录，独家绘制日内240点分时脉冲！",
        "subtitle_text": "自选大盘直通交易所行情，批量秒录，独家绘制日内240点分时脉冲！",
    },
    {
        "id": 3,
        "tag": "硬核双核 · 极速穿透",
        "title": "股票前十大重仓穿透 + 纯债利率久期模型",
        "subtitle": "股票逐只权重加权穿透 · 纯债跟踪十年期国债收益率，拒绝估值失真！",
        "tts_text": "股票逐只穿透前十大重仓，纯债接入十年期国债久期模型，拒绝失真！",
        "subtitle_text": "股票逐只穿透前十大重仓，纯债接入十年国债久期模型，拒绝失真！",
    },
    {
        "id": 4,
        "tag": "AI 识图 · 一秒建仓",
        "title": "AI 视觉大模型识图 · 截图一键自动导入持仓",
        "subtitle": "支持支付宝/天天基金持仓截图智能解析 · 告别繁琐录入，一键导入金额份额",
        "tts_text": "持仓基金太多懒得输？截图一键上传，内置AI大模型一秒识别自动建仓！",
        "subtitle_text": "持仓太多懒得输？截图一键上传，内置AI视觉大模型一秒识别自动建仓！",
    },
    {
        "id": 5,
        "tag": "持仓透视 · 智能体检预警",
        "title": "持仓多维深度透视 · 智能健康诊断与风险预警",
        "subtitle": "穿透全组合股债配置 · 重仓板块连续下行及时预警，AI动态再平衡",
        "tts_text": "组合全景透视股债配置，重仓板块连续下跌触发防范预警，智能体检防踩坑！",
        "subtitle_text": "组合全景透视股债配置，重仓板块连跌触发防范预警，智能体检防踩坑！",
    },
    {
        "id": 6,
        "tag": "收益立现 · 秒算到手",
        "title": "对标支付宝4大指标 · 实时推算今天实收到手",
        "subtitle": "持有金额与收益4向智能联动，盘中实时推算今天实收盈亏，全透明！",
        "tts_text": "对标支付宝4大指标智能联动，盘中实时推算今天实收盈亏，全透明！",
        "subtitle_text": "对标支付宝4大指标智能联动，盘中实时推算今天实收盈亏，全透明！",
    },
    {
        "id": 7,
        "tag": "离线提醒 · 邮件微信双推",
        "title": "14:30 尾盘决策 + 21:30 收益日报 · 邮件微信直达",
        "subtitle": "盘中调仓黄金窗口预估 + 盘后官方净值确认收益 · 微信Server酱与富文本邮件准时送达",
        "tts_text": "不用时刻盯盘！下午两点半尾盘决策，晚上九点半日报，微信邮件准时直达！",
        "subtitle_text": "不用时刻盯盘！下午两点半尾盘决策，晚上九点半日报，微信邮件准时直达！",
    },
    {
        "id": 8,
        "tag": "全网开源 · 诚意分享",
        "title": "手机电脑双端自适应 · 代码全量免费开源",
        "subtitle": "在线秒开 https://fund.trythis.pw/ · GitHub开源分享，求一键三连支持！",
        "tts_text": "手机电脑全端自适应，体验地址见置顶评论，代码全开源，求一键三连支持！",
        "subtitle_text": "手机电脑全端自适应，体验地址见置顶评论，代码全开源，求一键三连支持！",
    },
]

# -------------------------------------------------------------
# 1. 语音合成 (活力男声，rate=+28%，快节奏不拖泥带水)
# -------------------------------------------------------------
async def generate_speech_file(text: str, output_file: Path, max_retries: int = 3):
    import edge_tts
    for attempt in range(max_retries):
        try:
            comm = edge_tts.Communicate(text, "zh-CN-YunxiNeural", rate="+28%")
            await comm.save(str(output_file))
            if output_file.exists() and output_file.stat().st_size > 1000:
                return
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            await asyncio.sleep(1)

def get_audio_duration(file_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path)
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(result.stdout.strip())

# -------------------------------------------------------------
# 2. 原生合成 120 BPM 动感舒适科技 Lo-Fi 背景音乐
# -------------------------------------------------------------
def generate_lofi_bgm(output_file: Path, total_duration: float):
    bpm = 120.0
    beat_sec = 60.0 / bpm
    total_samples = int(total_duration * SAMPLE_RATE)

    chords = [
        [349.23, 440.00, 523.25, 659.25], # Fmaj7
        [392.00, 493.88, 587.33, 698.46], # G7
        [329.63, 392.00, 493.88, 587.33], # Em7
        [220.00, 261.63, 329.63, 392.00], # Am7
    ]
    bass_notes = [174.61, 196.00, 164.81, 110.00]

    with wave.open(str(output_file), "w") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)

        chunk_size = 4096
        samples_written = 0

        while samples_written < total_samples:
            current_chunk = min(chunk_size, total_samples - samples_written)
            raw_bytes = bytearray()

            for i in range(current_chunk):
                t = (samples_written + i) / SAMPLE_RATE
                bar_idx = int(t / (beat_sec * 4))
                chord = chords[bar_idx % len(chords)]
                bass_freq = bass_notes[bar_idx % len(bass_notes)]

                pad_val = 0.0
                for f in chord:
                    pad_val += math.sin(2.0 * math.pi * f * t) * 0.045
                    pad_val += math.sin(2.0 * math.pi * f * 2.0 * t) * 0.015

                beat_in_bar = (t % (beat_sec * 4)) / beat_sec
                bass_env = math.exp(-6.0 * (beat_in_bar % 1.0))
                bass_val = math.sin(2.0 * math.pi * bass_freq * t) * 0.12 * bass_env

                kick_env = math.exp(-18.0 * (beat_in_bar % 2.0))
                kick_val = math.sin(2.0 * math.pi * 55.0 * t) * 0.17 * kick_env

                snare_beat = (beat_in_bar - 1.0) % 2.0
                snare_val = 0.0
                if snare_beat < 0.3:
                    noise = (math.sin(t * 12345.67) % 1.0 - 0.5) * 2.0
                    snare_val = noise * 0.075 * math.exp(-15.0 * snare_beat)

                sample_f = pad_val + bass_val + kick_val + snare_val
                sample_f = max(-1.0, min(1.0, sample_f))
                sample_i = int(sample_f * 32767 * 0.65)
                raw_bytes.extend(struct.pack("<hh", sample_i, sample_i))

            wav.writeframes(raw_bytes)
            samples_written += current_chunk

# -------------------------------------------------------------
# 3. 画面全局风格与 macOS 视窗渲染
# -------------------------------------------------------------
def draw_gradient_background(draw: ImageDraw.ImageDraw, frame_idx: int):
    top_color = (248, 250, 252)
    bot_color = (226, 232, 240)
    for y in range(0, HEIGHT, 8):
        alpha = y / HEIGHT
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * alpha)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * alpha)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * alpha)
        draw.rectangle([0, y, WIDTH, min(HEIGHT, y + 8)], fill=(r, g, b))

def draw_main_window(draw: ImageDraw.ImageDraw, card_box: list, tag_text: str):
    shadow_box = [card_box[0] - 6, card_box[1] - 4, card_box[2] + 6, card_box[3] + 8]
    draw.rounded_rectangle(shadow_box, radius=20, fill=(210, 218, 230))
    draw.rounded_rectangle(card_box, radius=18, fill=(255, 255, 255), outline=(203, 213, 225), width=1)

    top_bar = [card_box[0], card_box[1], card_box[2], card_box[1] + 56]
    draw.rounded_rectangle(top_bar, radius=18, fill=(248, 250, 252))
    draw.rectangle([card_box[0], card_box[1] + 30, card_box[2], card_box[1] + 56], fill=(248, 250, 252))

    btn_x = card_box[0] + 28
    btn_y = card_box[1] + 28
    draw.ellipse([btn_x, btn_y - 6, btn_x + 12, btn_y + 6], fill=(239, 68, 68))
    draw.ellipse([btn_x + 22, btn_y - 6, btn_x + 34, btn_y + 6], fill=(245, 158, 11))
    draw.ellipse([btn_x + 44, btn_y - 6, btn_x + 56, btn_y + 6], fill=(34, 197, 94))

    logo_cx = card_box[0] + 120
    draw.text((logo_cx, btn_y - 10), "基金实时估值系统 · 盘中毫秒级行情穿透神器", fill=(15, 23, 42), font=FONT_CAPTION)

    tag_w = 350
    tag_box = [card_box[2] - 28 - tag_w, card_box[1] + 12, card_box[2] - 28, card_box[1] + 44]
    draw.rounded_rectangle(tag_box, radius=16, fill=(239, 246, 255), outline=(191, 219, 254), width=1)
    draw.ellipse([tag_box[0] + 16, tag_box[1] + 12, tag_box[0] + 24, tag_box[1] + 20], fill=(22, 163, 74))
    draw.text((tag_box[0] + 34, tag_box[1] + 7), tag_text, fill=(30, 64, 175), font=FONT_CAPTION)

    draw.line([(card_box[0], card_box[1] + 56), (card_box[2], card_box[1] + 56)], fill=(241, 245, 249), width=1)

def draw_floating_subtitle_bar(draw: ImageDraw.ImageDraw, text: str):
    sub_w = 1620
    sub_h = 68
    sub_x = (WIDTH - sub_w) // 2
    sub_y = 970
    draw.rounded_rectangle([sub_x, sub_y, sub_x + sub_w, sub_y + sub_h], radius=34, fill=(255, 255, 255, 245), outline=(203, 213, 225), width=2)
    bbox = draw.textbbox((0, 0), text, font=FONT_SUBTITLE_BAR)
    tw = bbox[2] - bbox[0]
    draw.text((sub_x + (sub_w - tw) // 2, sub_y + 19), text, fill=(15, 23, 42), font=FONT_SUBTITLE_BAR)

# -------------------------------------------------------------
# 4. 全场景布局与微动态焦点跃迁渲染 (满幅至 y=905)
# -------------------------------------------------------------
def render_scene_content(draw: ImageDraw.ImageDraw, scene: dict, card_box: list, frame_idx: int, scene_frame_count: int):
    sid = scene["id"]
    cx1, cy1, cx2, cy2 = card_box
    content_y = cy1 + 70
    body_bottom = 905 # 彻底消除底部 210px 空白，满幅延展

    # 顶栏大标题区
    draw.text((cx1 + 40, content_y), scene["title"], fill=(15, 23, 42), font=FONT_TITLE)
    draw.text((cx1 + 42, content_y + 50), scene["subtitle"], fill=(100, 116, 139), font=FONT_SUBTITLE)
    draw.line([(cx1 + 40, content_y + 84), (cx2 - 40, content_y + 84)], fill=(241, 245, 249), width=2)
    
    body_y = content_y + 98
    progress = frame_idx / max(1, scene_frame_count)
    phase2 = progress >= 0.45 # 场景内两段式动态焦点跃迁（每2秒换焦点）

    if sid == 1:
        # 分镜1: 真实网页自选基金列表滑动演示 + 痛点对比
        web_w = 1040
        web_box = [cx1 + 40, body_y, cx1 + 40 + web_w, body_bottom]
        draw.rounded_rectangle(web_box, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)

        fund_pool = [
            ("易方达消费行业股票", "110022", "主动股票", "2.5500", "+2.85%", "2.4793", True),
            ("华夏国证半导体芯片ETF", "159995", "场内ETF", "1.1280", "+1.65%", "1.1097", True),
            ("招商中证白酒指数分级", "161725", "指数型", "0.8920", "+2.12%", "0.8735", True),
            ("富国产业债债券A", "100058", "债券-纯债", "1.2385", "-0.08%", "1.2395", False),
            ("中欧医疗健康混合A", "003095", "混合型", "1.6850", "+1.45%", "1.6609", True),
            ("易方达蓝筹精选混合", "005827", "混合型", "1.8920", "+1.25%", "1.8686", True),
            ("广发纳斯达克100ETF", "270042", "QDII指数", "4.5620", "+0.92%", "4.5204", True),
            ("富国天惠成长混合A", "161005", "主动股票", "2.7150", "+1.80%", "2.6670", True),
            ("博时信用债纯债A", "050027", "债券-长债", "1.4120", "+0.05%", "1.4113", True),
        ]

        scroll_y = 0 if progress < 0.15 else int(((1 - math.cos(((progress - 0.15) / 0.85) * math.pi)) / 2.0) * 200)

        list_top = web_box[1] + 72
        list_bottom = web_box[3] - 12
        card_h = 68
        card_gap = 9

        for idx, (fname, fcode, ftype, estnav, estpct, prevnav, isup) in enumerate(fund_pool):
            iy = list_top + idx * (card_h + card_gap) - scroll_y
            if iy + card_h < list_top or iy > list_bottom:
                continue

            ibox = [web_box[0] + 16, iy, web_box[2] - 16, iy + card_h]
            draw.rounded_rectangle(ibox, radius=10, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
            
            hx, hy = ibox[0] + 14, iy + 24
            for dx in (0, 5):
                for dy in (0, 6, 12):
                    draw.ellipse([hx + dx, hy + dy, hx + dx + 2, hy + dy + 2], fill=(148, 163, 184))

            draw.text((ibox[0] + 36, iy + 13), fname, fill=(15, 23, 42), font=FONT_BODY)
            draw.text((ibox[0] + 36, iy + 38), f"{fcode} · 昨净 {prevnav}", fill=(100, 116, 139), font=FONT_CAPTION)

            tag_color = (224, 231, 255) if "指数" in ftype or "ETF" in ftype else (254, 226, 226) if "主动" in ftype else (220, 252, 231)
            text_color = (67, 56, 202) if "指数" in ftype or "ETF" in ftype else (185, 28, 28) if "主动" in ftype else (21, 128, 61)
            tbox = [ibox[0] + 410, iy + 17, ibox[0] + 530, iy + 47]
            draw.rounded_rectangle(tbox, radius=6, fill=tag_color)
            draw.text((tbox[0] + 12, tbox[1] + 6), ftype, fill=text_color, font=FONT_CAPTION)

            draw.text((ibox[2] - 270, iy + 17), estnav, fill=(220, 38, 38) if isup else (22, 163, 74), font=FONT_MEDIUM_NUM)

            bbox = [ibox[2] - 130, iy + 15, ibox[2] - 16, iy + 49]
            draw.rounded_rectangle(bbox, radius=6, fill=(254, 242, 242) if isup else (240, 253, 244), outline=(254, 202, 202) if isup else (187, 247, 208), width=1)
            draw.text((bbox[0] + 18, bbox[1] + 7), estpct, fill=(220, 38, 38) if isup else (22, 163, 74), font=FONT_BODY)

        # 固定遮罩与工具条
        draw.rounded_rectangle([web_box[0] + 2, web_box[1] + 2, web_box[2] - 2, web_box[1] + 68], radius=14, fill=(248, 250, 252))
        wbar_box = [web_box[0] + 16, web_box[1] + 10, web_box[2] - 16, web_box[1] + 60]
        draw.rounded_rectangle(wbar_box, radius=10, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.text((wbar_box[0] + 20, wbar_box[1] + 14), "自选估值列表 (32 只基金实时追踪 · 秒级推算)", fill=(15, 23, 42), font=FONT_BODY)
        
        draw.rounded_rectangle([wbar_box[2] - 220, wbar_box[1] + 6, wbar_box[2] - 110, wbar_box[3] - 6], radius=8, fill=(37, 99, 235))
        draw.text((wbar_box[2] - 204, wbar_box[1] + 11), "+ 批量导入", fill=(255, 255, 255), font=FONT_CAPTION)
        draw.rounded_rectangle([wbar_box[2] - 95, wbar_box[1] + 6, wbar_box[2] - 15, wbar_box[3] - 6], radius=8, fill=(241, 245, 249))
        draw.text((wbar_box[2] - 80, wbar_box[1] + 11), "拖拽排序", fill=(71, 85, 105), font=FONT_CAPTION)

        # 右侧对比卡片 (高度拉伸至 905，均分空间)
        rx1 = cx1 + 40 + web_w + 24
        rx2 = cx2 - 40
        rcard_h = (body_bottom - body_y - 20) // 2

        rcard1 = [rx1, body_y, rx2, body_y + rcard_h]
        draw.rounded_rectangle(rcard1, radius=16, fill=(254, 242, 242), outline=(254, 202, 202), width=1)
        draw_vector_alert_badge(draw, rcard1[0] + 36, rcard1[1] + 34, radius=12)
        draw.text((rcard1[0] + 58, rcard1[1] + 20), "传统理财 App 痛点盲盒", fill=(220, 38, 38), font=FONT_CARD_TITLE)
        
        p1_bullets = [
            "盘中估值全面下架，日内收益两眼一抹黑",
            "晚上8点才出净值，被迫开盲盒被动挨打",
            "纯债白天恒定为零，无法应对债市震荡",
            "多只基金手动苦算，两点半前无法快速决策",
        ]
        for pidx, ptext in enumerate(p1_bullets):
            py = rcard1[1] + 74 + pidx * 58
            draw_vector_cross_badge(draw, rcard1[0] + 36, py + 12, radius=8)
            draw.text((rcard1[0] + 54, py), ptext, fill=(100, 116, 139), font=FONT_BODY)

        rcard2 = [rx1, body_y + rcard_h + 20, rx2, body_bottom]
        bg_col = (239, 246, 255) if phase2 else (240, 249, 255)
        border_col = (37, 99, 235) if phase2 else (186, 230, 253)
        draw.rounded_rectangle(rcard2, radius=16, fill=bg_col, outline=border_col, width=2 if phase2 else 1)
        draw_vector_check_badge(draw, rcard2[0] + 36, rcard2[1] + 34, radius=12)
        draw.text((rcard2[0] + 58, rcard2[1] + 20), "自研实时穿透神器破局" + ("  ⚡ 现已上线" if phase2 else ""), fill=(3, 105, 161), font=FONT_CARD_TITLE)

        p2_bullets = [
            "直连交易所秒级高频穿透，全天算清实收",
            "独家绘制日内分时折线，捕捉关键买卖点",
            "AI 视觉截图一秒建仓，持仓透视体检诊断",
            "14:30 尾盘决策 + 21:30 日报，微信邮件直达",
        ]
        for pidx, ptext in enumerate(p2_bullets):
            py = rcard2[1] + 74 + pidx * 58
            draw_vector_check_badge(draw, rcard2[0] + 36, py + 12, radius=8)
            draw.text((rcard2[0] + 54, py), ptext, fill=(15, 23, 42), font=FONT_BODY_BOLD if phase2 else FONT_BODY)

    elif sid == 2:
        # 分镜2: 自选大盘库 (高度拉满，7只大卡片 + 底部高价值提示)
        tb = [cx1 + 40, body_y, cx2 - 40, body_y + 56]
        draw.rounded_rectangle(tb, radius=12, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((tb[0] + 24, tb[1] + 16), "自选基金监控大盘 (当前实时追踪 32 只标的 · 交易所行情直连)", fill=(15, 23, 42), font=FONT_BODY)
        
        draw.rounded_rectangle([tb[2] - 340, tb[1] + 8, tb[2] - 210, tb[3] - 8], radius=8, fill=(37, 99, 235))
        draw.text((tb[2] - 324, tb[1] + 14), "+ 批量导入", fill=(255, 255, 255), font=FONT_CAPTION)
        draw.rounded_rectangle([tb[2] - 190, tb[1] + 8, tb[2] - 90, tb[3] - 8], radius=8, fill=(255, 255, 255), outline=(203, 213, 225))
        draw.text((tb[2] - 175, tb[1] + 14), "拖拽排序", fill=(71, 85, 105), font=FONT_CAPTION)
        draw.rounded_rectangle([tb[2] - 70, tb[1] + 8, tb[2] - 15, tb[3] - 8], radius=8, fill=(255, 255, 255), outline=(203, 213, 225))
        draw.text((tb[2] - 56, tb[1] + 14), "刷新", fill=(71, 85, 105), font=FONT_CAPTION)

        items = [
            ("易方达消费行业股票", "110022", "主动股票", "2.5500", "+2.85%", "2.4793", True),
            ("华夏国证半导体芯片ETF", "159995", "场内ETF", "1.1280", "+1.65%", "1.1097", True),
            ("招商中证白酒指数分级", "161725", "指数型", "0.8920", "+2.12%", "0.8735", True),
            ("富国产业债债券A", "100058", "债券-纯债", "1.2385", "-0.08%", "1.2395", False),
            ("易方达蓝筹精选混合", "005827", "混合型", "1.8920", "+1.25%", "1.8686", True),
            ("广发纳斯达克100ETF联接", "270042", "QDII指数", "4.5620", "+0.92%", "4.5204", True),
            ("中欧医疗健康混合A", "003095", "混合型", "1.6850", "+1.45%", "1.6609", True),
        ]
        row_h = 74
        for idx, (fname, fcode, ftype, estnav, estpct, prevnav, isup) in enumerate(items):
            iy = body_y + 70 + idx * (row_h + 8)
            ibox = [cx1 + 40, iy, cx2 - 40, iy + row_h]
            # 第2阶段高亮第一行脉冲
            is_highlight = (idx == 0 and phase2)
            bg = (255, 250, 250) if is_highlight else (255, 255, 255)
            border = (239, 68, 68) if is_highlight else (226, 232, 240)
            draw.rounded_rectangle(ibox, radius=10, fill=bg, outline=border, width=2 if is_highlight else 1)
            
            hx, hy = ibox[0] + 16, iy + 26
            for dx in (0, 6):
                for dy in (0, 7, 14):
                    draw.ellipse([hx + dx, hy + dy, hx + dx + 3, hy + dy + 3], fill=(148, 163, 184))
            
            draw.text((ibox[0] + 48, iy + 14), fname, fill=(15, 23, 42), font=FONT_BODY_BOLD)
            draw.text((ibox[0] + 48, iy + 42), f"{fcode} · 昨收净值 {prevnav} · 实时推算", fill=(100, 116, 139), font=FONT_CAPTION)
            
            tag_color = (224, 231, 255) if "指数" in ftype or "场内" in ftype else (254, 226, 226) if "主动" in ftype else (220, 252, 231)
            text_color = (67, 56, 202) if "指数" in ftype or "场内" in ftype else (185, 28, 28) if "主动" in ftype else (21, 128, 61)
            tbox = [ibox[0] + 450, iy + 20, ibox[0] + 550, iy + 52]
            draw.rounded_rectangle(tbox, radius=6, fill=tag_color)
            draw.text((tbox[0] + 14, tbox[1] + 6), ftype, fill=text_color, font=FONT_CAPTION)

            if is_highlight:
                pbox = [ibox[0] + 570, iy + 20, ibox[0] + 710, iy + 52]
                draw.rounded_rectangle(pbox, radius=6, fill=(254, 242, 242))
                draw.text((pbox[0] + 10, pbox[1] + 6), "⚡ 毫秒分时脉冲", fill=(220, 38, 38), font=FONT_CAPTION)

            draw.text((ibox[2] - 320, iy + 20), estnav, fill=(220, 38, 38) if isup else (22, 163, 74), font=FONT_MEDIUM_NUM)
            
            bbox = [ibox[2] - 150, iy + 16, ibox[2] - 20, iy + 56]
            draw.rounded_rectangle(bbox, radius=8, fill=(254, 242, 242) if isup else (240, 253, 244), outline=(254, 202, 202) if isup else (187, 247, 208), width=1)
            draw.text((bbox[0] + 22, bbox[1] + 9), estpct, fill=(220, 38, 38) if isup else (22, 163, 74), font=FONT_BODY_BOLD)

        tip_box = [cx1 + 40, body_bottom - 60, cx2 - 40, body_bottom]
        draw.rounded_rectangle(tip_box, radius=12, fill=(240, 249, 255), outline=(186, 230, 253), width=1)
        draw_vector_check_badge(draw, tip_box[0] + 28, tip_box[1] + 30, radius=10)
        draw.text((tip_box[0] + 50, tip_box[1] + 18), "支持逗号与分号批量极速导入，单轴吸附拖拽排序，全市场基金日内秒级刷新！", fill=(3, 105, 161), font=FONT_BODY)

    elif sid == 3:
        # 分镜3: 独家日内分时走势图 (脉冲心电图折线 + 满幅 709px)
        info_w = 480
        ibox = [cx1 + 40, body_y, cx1 + 40 + info_w, body_bottom]
        draw.rounded_rectangle(ibox, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((ibox[0] + 24, ibox[1] + 24), "易方达消费行业股票 (110022)", fill=(15, 23, 42), font=FONT_CARD_TITLE)
        draw.text((ibox[0] + 24, ibox[1] + 66), "盘中实时估算净值 (14:30 连续竞价)", fill=(100, 116, 139), font=FONT_CAPTION)
        draw.text((ibox[0] + 24, ibox[1] + 96), "2.5500", fill=(220, 38, 38), font=FONT_HERO)
        
        draw.rounded_rectangle([ibox[0] + 24, ibox[1] + 172, ibox[0] + 160, ibox[1] + 218], radius=8, fill=(254, 242, 242), outline=(254, 202, 202), width=1)
        draw.text((ibox[0] + 40, ibox[1] + 180), "+2.85%", fill=(220, 38, 38), font=FONT_CARD_TITLE)

        metrics = [
            ("昨日收盘净值", "2.4793 (基准锚点 0.00%)"),
            ("日内波动振幅", "3.12% (脉冲活跃拉升)"),
            ("重仓股票穿透", "前十大重仓逐只加权 62.4%"),
            ("纯债跟踪模型", "十年期国债利率与久期模型"),
            ("数据更新频率", "交易所直连 1秒级动态重算"),
        ]
        for midx, (mk, mv) in enumerate(metrics):
            my = ibox[1] + 250 + midx * 52
            draw.text((ibox[0] + 24, my), f"{mk}:", fill=(100, 116, 139), font=FONT_BODY)
            draw.text((ibox[0] + 150, my), mv, fill=(15, 23, 42), font=FONT_BODY_BOLD)

        draw_vector_check_badge(draw, ibox[0] + 36, ibox[3] - 40, radius=10)
        draw.text((ibox[0] + 54, ibox[3] - 50), "双核引擎: 股债精准穿透，告别恒定为零！", fill=(37, 99, 235), font=FONT_BODY_BOLD)

        # 右侧分时图 (高度拉满至 905)
        chart_box = [cx1 + 40 + info_w + 24, body_y, cx2 - 40, body_bottom]
        draw.rounded_rectangle(chart_box, radius=16, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.text((chart_box[0] + 28, chart_box[1] + 24), "日内实时估值走势图 (240分钟全天心电图脉冲 · 均线对比)", fill=(15, 23, 42), font=FONT_CARD_TITLE)

        gx1, gy1, gx2, gy2 = chart_box[0] + 60, chart_box[1] + 90, chart_box[2] - 40, chart_box[3] - 80
        draw.rectangle([gx1, gy1, gx2, gy2], outline=(241, 245, 249), width=1)
        for y_line in range(gy1, gy2, 80):
            draw.line([(gx1, y_line), (gx2, y_line)], fill=(241, 245, 249), width=1)
        mid_y = gy1 + (gy2 - gy1) // 2
        draw.line([(gx1, mid_y), (gx2, mid_y)], fill=(203, 213, 225), width=1)
        draw.text((gx1 + 10, mid_y - 22), "昨日收盘基准线 (2.4793 / 0.00%)", fill=(148, 163, 184), font=FONT_CAPTION)

        curve_pts = []
        n_pts = 85
        # 随时间动态延伸的分时线
        visible_pts = int(n_pts * min(1.0, 0.4 + progress * 0.6))
        for pidx in range(visible_pts):
            px = gx1 + (gx2 - gx1) * pidx / (n_pts - 1)
            phase = frame_idx * 0.14
            trend = math.sin(pidx * 0.16 + phase) * 25 + (pidx / n_pts) * 140
            py = mid_y - trend + 20
            curve_pts.append((px, py))

        if len(curve_pts) > 1:
            poly_pts = [(gx1, gy2)] + curve_pts + [(curve_pts[-1][0], gy2)]
            draw.polygon(poly_pts, fill=(254, 242, 242, 130))
            for lidx in range(len(curve_pts) - 1):
                draw.line([curve_pts[lidx], curve_pts[lidx + 1]], fill=(220, 38, 38), width=3)

            last_pt = curve_pts[-1]
            draw.ellipse([last_pt[0] - 8, last_pt[1] - 8, last_pt[0] + 8, last_pt[1] + 8], fill=(220, 38, 38))
            draw.ellipse([last_pt[0] - 14, last_pt[1] - 14, last_pt[0] + 14, last_pt[1] + 14], outline=(220, 38, 38, 120), width=2)
            
            tbox = [last_pt[0] - 190, last_pt[1] - 54, last_pt[0] - 12, last_pt[1] - 10]
            draw.rounded_rectangle(tbox, radius=6, fill=(15, 23, 42))
            draw.text((tbox[0] + 14, tbox[1] + 8), "实时估值: 2.5500 (+2.85%)", fill=(255, 255, 255), font=FONT_CAPTION)

        times = ["09:30 (开盘)", "10:30", "11:30 / 13:00 (午盘)", "14:00", "15:00 (收盘)"]
        for tidx, tm in enumerate(times):
            tx_label = gx1 + (gx2 - gx1) * tidx / (len(times) - 1) - 25
            draw.text((tx_label, gy2 + 16), tm, fill=(100, 116, 139), font=FONT_CAPTION)

    elif sid == 4:
        # 分镜4: AI 视觉大模型识图 · 截图一键建仓 (高度拉满至 905)
        left_w = 780
        l_box = [cx1 + 40, body_y, cx1 + 40 + left_w, body_bottom]
        draw.rounded_rectangle(l_box, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((l_box[0] + 28, l_box[1] + 24), "上传持仓截图 · AI 多模态大模型解析", fill=(15, 23, 42), font=FONT_CARD_TITLE)
        draw.text((l_box[0] + 28, l_box[1] + 66), "支持支付宝/天天基金/招行/同花顺等任意 APP 持仓截图：", fill=(100, 116, 139), font=FONT_BODY)

        # 截图卡片模拟 (高度延展)
        s_shot = [l_box[0] + 28, l_box[1] + 105, l_box[2] - 28, l_box[1] + 550]
        draw.rounded_rectangle(s_shot, radius=14, fill=(255, 255, 255), outline=(191, 219, 254), width=2)
        draw.rounded_rectangle([s_shot[0] + 16, s_shot[1] + 16, s_shot[2] - 16, s_shot[1] + 60], radius=8, fill=(239, 246, 255))
        draw.text((s_shot[0] + 28, s_shot[1] + 26), "📸 支付宝基金持仓截图_20261128.png", fill=(30, 64, 175), font=FONT_BODY_BOLD)

        scan_items = [
            ("易方达消费行业股票 (110022)", "持有金额 20,000.00元", "持仓份额 8,064.51"),
            ("招商中证白酒指数分级 (161725)", "持有金额 15,000.00元", "持仓份额 16,816.14"),
            ("华夏国证半导体芯片 (159995)", "持有金额 15,000.00元", "持仓份额 13,297.87"),
            ("富国天惠成长混合A (161005)", "持有金额 10,000.00元", "持仓份额 3,683.24"),
        ]
        for sidx, (sname, samt, sshares) in enumerate(scan_items):
            sy = s_shot[1] + 80 + sidx * 84
            draw.rounded_rectangle([s_shot[0] + 16, sy, s_shot[2] - 16, sy + 72], radius=8, fill=(248, 250, 252))
            draw_vector_check_badge(draw, s_shot[0] + 36, sy + 36, radius=9)
            draw.text((s_shot[0] + 56, sy + 14), sname, fill=(15, 23, 42), font=FONT_BODY_BOLD)
            draw.text((s_shot[0] + 56, sy + 42), f"{samt}   |   {sshares}", fill=(22, 163, 74), font=FONT_CAPTION)
            tag_box = [s_shot[2] - 140, sy + 20, s_shot[2] - 28, sy + 52]
            draw.rounded_rectangle(tag_box, radius=6, fill=(220, 252, 231))
            draw.text((tag_box[0] + 14, tag_box[1] + 7), "AI识别成功", fill=(21, 128, 61), font=FONT_CAPTION)

        # 扫描动画线
        if not phase2:
            scan_y = int(s_shot[1] + 80 + (progress / 0.45) * 350)
            draw.line([(s_shot[0] + 16, scan_y), (s_shot[2] - 16, scan_y)], fill=(37, 99, 235), width=3)

        draw_vector_check_badge(draw, l_box[0] + 38, l_box[3] - 40, radius=10)
        draw.text((l_box[0] + 56, l_box[3] - 50), "智能解析准确率 > 99.5%，一秒完成建仓，告别手动苦算！", fill=(37, 99, 235), font=FONT_BODY_BOLD)

        # 右侧流程卡片
        r_box = [cx1 + 40 + left_w + 24, body_y, cx2 - 40, body_bottom]
        draw.rounded_rectangle(r_box, radius=16, fill=(240, 249, 255), outline=(186, 230, 253), width=1)
        draw.text((r_box[0] + 28, r_box[1] + 24), "为什么需要 AI 视觉识图功能？", fill=(3, 105, 161), font=FONT_CARD_TITLE)

        adv_cards = [
            ("⚡ 传统录入太痛苦", "过去需要手动输入代码、查净值、算份额，多只基金录半小时！"),
            ("🤖 大模型端到端识别", "直连多模态视觉大模型，自动提取基金名称、代码、持有金额与份额"),
            ("🔗 双向联动自动推算", "自动同步官方历史净值与持仓成本，直接解锁盘中日内收益秒算"),
            ("🔒 隐私安全无担忧", "图片识别完成即在本地内存释放，支持私有化部署保护财务隐私"),
        ]
        card_step_h = (body_bottom - r_box[1] - 120) // 4
        for aidx, (atitle, adesc) in enumerate(adv_cards):
            ay = r_box[1] + 80 + aidx * card_step_h
            abox = [r_box[0] + 24, ay, r_box[2] - 24, ay + card_step_h - 16]
            draw.rounded_rectangle(abox, radius=12, fill=(255, 255, 255), outline=(186, 230, 253), width=1)
            draw.text((abox[0] + 24, ay + 16), atitle, fill=(3, 105, 161), font=FONT_BODY_BOLD)
            draw.text((abox[0] + 24, ay + 52), adesc, fill=(71, 85, 105), font=FONT_BODY)

    elif sid == 5:
        # 分镜5: 组合透视与智能健康诊断 (满幅 709px，突出红色下行预警)
        col_w = (cx2 - cx1 - 104) // 2
        l_box = [cx1 + 40, body_y, cx1 + 40 + col_w, body_bottom]
        draw.rounded_rectangle(l_box, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((l_box[0] + 28, l_box[1] + 24), "持仓全景透视 (大类资产穿透配置)", fill=(15, 23, 42), font=FONT_CARD_TITLE)
        draw.text((l_box[0] + 28, l_box[1] + 66), "底层穿透股票、债券、现金全市场真实资产分布：", fill=(100, 116, 139), font=FONT_BODY)

        allocs = [
            ("股票类资产 (权益仓位)", "82.50%", (220, 38, 38), 540),
            ("债券类资产 (固收底仓)", "12.00%", (37, 99, 235), 90),
            ("货币与现金 (流动缓冲)", "5.50%", (22, 163, 74), 45),
        ]
        for aidx, (aname, apct, acol, aw) in enumerate(allocs):
            ay = l_box[1] + 120 + aidx * 105
            draw.text((l_box[0] + 28, ay), aname, fill=(15, 23, 42), font=FONT_BODY_BOLD)
            draw.text((l_box[2] - 130, ay), apct, fill=acol, font=FONT_CARD_TITLE)
            draw.rounded_rectangle([l_box[0] + 28, ay + 42, l_box[2] - 28, ay + 60], radius=9, fill=(226, 232, 240))
            draw.rounded_rectangle([l_box[0] + 28, ay + 42, l_box[0] + 28 + aw, ay + 60], radius=9, fill=acol)

        sectors = [
            ("消费/白酒板块", "38.5%"),
            ("半导体/芯片", "24.2%"),
            ("黄金/贵金属", "19.8%"),
            ("新能源汽车", "17.5%"),
        ]
        sec_y = l_box[1] + 460
        draw.text((l_box[0] + 28, sec_y), "重仓行业暴露分布:", fill=(15, 23, 42), font=FONT_BODY_BOLD)
        for sidx, (sname, spct) in enumerate(sectors):
            sx = l_box[0] + 28 + sidx * 195
            sbox = [sx, sec_y + 36, sx + 180, sec_y + 90]
            draw.rounded_rectangle(sbox, radius=8, fill=(255, 255, 255), outline=(226, 232, 240))
            draw.text((sx + 14, sec_y + 44), sname, fill=(100, 116, 139), font=FONT_CAPTION)
            draw.text((sx + 14, sec_y + 64), spct, fill=(15, 23, 42), font=FONT_BODY_BOLD)

        draw_vector_check_badge(draw, l_box[0] + 38, l_box[3] - 40, radius=10)
        draw.text((l_box[0] + 56, l_box[3] - 50), "穿透前十大重仓股集中度: 58.2%，持仓结构透明清晰！", fill=(37, 99, 235), font=FONT_BODY_BOLD)

        # 右侧：智能健康诊断与下行风险预警 (满幅 709px，预警卡片与AI建议均分)
        r_box = [cx1 + 40 + col_w + 24, body_y, cx2 - 40, body_bottom]
        draw.rounded_rectangle(r_box, radius=16, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.text((r_box[0] + 28, r_box[1] + 24), "智能健康体检得分: 86 分 (良好)", fill=(15, 23, 42), font=FONT_CARD_TITLE)
        draw.text((r_box[0] + 28, r_box[1] + 66), "AI 基于多维组合因子智能诊断与风险下行检测：", fill=(100, 116, 139), font=FONT_BODY)

        # 重点预警卡片 (随阶段脉冲)
        warn_h = 280
        warn_box = [r_box[0] + 24, r_box[1] + 110, r_box[2] - 24, r_box[1] + 110 + warn_h]
        warn_border = (239, 68, 68) if phase2 else (254, 202, 202)
        draw.rounded_rectangle(warn_box, radius=14, fill=(254, 242, 242), outline=warn_border, width=2)
        draw_vector_alert_badge(draw, warn_box[0] + 36, warn_box[1] + 38, radius=14)
        draw.text((warn_box[0] + 60, warn_box[1] + 24), "重点风险提示 · 重仓板块连续下行预警" + ("  ⚠️ 触发提醒" if phase2 else ""), fill=(220, 38, 38), font=FONT_CARD_TITLE)
        
        warn_texts = [
            "• 监测到持仓重仓【消费 / 黄金贵金属】板块近期连续下跌，区间回撤达 -4.68%",
            "• 行业重仓集中度偏高 (58.2%)，短期板块弱势趋势明确，已触发防范预警",
            "• 智能建议暂停非理性补仓，等待趋势企稳与资金回流信号，规避深度套牢！",
        ]
        for widx, wtext in enumerate(warn_texts):
            wy = warn_box[1] + 85 + widx * 60
            draw.text((warn_box[0] + 36, wy), wtext, fill=(15, 23, 42) if widx < 2 else (220, 38, 38), font=FONT_BODY_BOLD if widx == 2 else FONT_BODY)

        sug_box = [r_box[0] + 24, warn_box[3] + 20, r_box[2] - 24, r_box[3] - 24]
        draw.rounded_rectangle(sug_box, radius=14, fill=(240, 249, 255), outline=(186, 230, 253), width=1)
        draw_vector_check_badge(draw, sug_box[0] + 36, sug_box[1] + 38, radius=14)
        draw.text((sug_box[0] + 60, sug_box[1] + 24), "AI 优化建议 · 动态再平衡", fill=(3, 105, 161), font=FONT_CARD_TITLE)
        
        sug_texts = [
            "• 建议适度止盈/减调高估值板块，提升纯债或防御性资产占比至 25%",
            "• 平滑组合波动，降低最大回撤，助您在震荡行情中从容应对！",
        ]
        for sidx, stext in enumerate(sug_texts):
            sy = sug_box[1] + 85 + sidx * 56
            draw.text((sug_box[0] + 36, sy), stext, fill=(15, 23, 42), font=FONT_BODY)

    elif sid == 6:
        # 分镜6: 对标支付宝4大指标 · 实时推算今日到手收益 (满幅 709px，无 ¥ 符号)
        col_w = (cx2 - cx1 - 104 - 60) // 4
        cards = [
            ("今日收益 (盘中实时算清)", "+386.50元", "日内涨幅: +1.93%", (220, 38, 38), (254, 242, 242)),
            ("持仓总市值 (动态现值)", "68,520.00元", "昨日基准: 68,133.50元", (15, 23, 42), (255, 255, 255)),
            ("累计持仓盈亏", "+4,280.00元", "累计回报率: +6.67%", (220, 38, 38), (255, 255, 255)),
            ("昨日官方收益 (账面到账)", "+120.00元", "基金公司官方净值清算", (15, 23, 42), (255, 255, 255)),
        ]
        top_h = 190
        for idx, (cname, cval, csub, ccol, cbg) in enumerate(cards):
            bx = cx1 + 40 + idx * (col_w + 20)
            bbox = [bx, body_y, bx + col_w, body_y + top_h]
            # 第2阶段第一张卡片高亮脉冲
            is_active = (idx == 0 and phase2)
            border_c = (239, 68, 68) if is_active else (226, 232, 240)
            draw.rounded_rectangle(bbox, radius=14, fill=cbg, outline=border_c, width=2 if is_active else 1)
            draw.text((bx + 24, bbox[1] + 20), cname, fill=(100, 116, 139), font=FONT_CAPTION)
            draw.text((bx + 24, bbox[1] + 62), cval, fill=ccol, font=FONT_BIG_NUM)
            draw.text((bx + 24, bbox[1] + 140), csub, fill=(100, 116, 139), font=FONT_CAPTION)

        abox = [cx1 + 40, body_y + top_h + 20, cx2 - 40, body_bottom]
        draw.rounded_rectangle(abox, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((abox[0] + 28, abox[1] + 24), "录入对标支付宝 4 大核心指标 (双向联动自动推算):", fill=(15, 23, 42), font=FONT_CARD_TITLE)
        
        f_cols = [("持有金额", "20,000.00元"), ("昨日收益", "+50.00元"), ("持有收益", "+1,500.00元"), ("持有收益率", "+8.11%")]
        input_w = (abox[2] - abox[0] - 56 - 60) // 4
        for fidx, (fk, fv) in enumerate(f_cols):
            fx = abox[0] + 28 + fidx * (input_w + 20)
            fbox = [fx, abox[1] + 80, fx + input_w, abox[1] + 210]
            draw.rounded_rectangle(fbox, radius=12, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
            draw.text((fx + 24, fbox[1] + 22), fk, fill=(100, 116, 139), font=FONT_CAPTION)
            draw.text((fx + 24, fbox[1] + 68), fv, fill=(15, 23, 42), font=FONT_BIG_NUM)

        calc_box = [abox[0] + 28, abox[1] + 235, abox[2] - 28, abox[3] - 24]
        draw.rounded_rectangle(calc_box, radius=12, fill=(240, 249, 255), outline=(186, 230, 253), width=1)
        draw_vector_check_badge(draw, calc_box[0] + 36, calc_box[1] + 45, radius=10)
        draw.text((calc_box[0] + 58, calc_box[1] + 20), "只需输入持有金额或收益，自动推导持仓份额；盘中每分钟结合估值引擎推算今日到手实收金额！", fill=(3, 105, 161), font=FONT_BODY_BOLD)
        draw.text((calc_box[0] + 58, calc_box[1] + 60), "支持金额隐藏防窥模式，在工位也能安心看盘，全面保护个人资产隐私！", fill=(100, 116, 139), font=FONT_BODY)

    elif sid == 7:
        # 分镜7: 盘中与盘后双时段 · 邮件与微信推送 (满幅 709px)
        half_w = (cx2 - cx1 - 104) // 2
        # 左侧：微信推送 (Server酱)
        wx_box = [cx1 + 40, body_y, cx1 + 40 + half_w, body_bottom]
        draw.rounded_rectangle(wx_box, radius=16, fill=(240, 253, 244), outline=(187, 247, 208), width=1)
        draw.text((wx_box[0] + 28, wx_box[1] + 24), "微信推送 (Server酱 · 公众号直接推送)", fill=(21, 128, 61), font=FONT_CARD_TITLE)
        draw.text((wx_box[0] + 28, wx_box[1] + 66), "无需常驻网页，交易日 14:30 尾盘黄金窗口微信秒达：", fill=(100, 116, 139), font=FONT_BODY)

        # 微信消息卡片 (高度拉伸)
        msg_card = [wx_box[0] + 24, wx_box[1] + 110, wx_box[2] - 24, wx_box[3] - 70]
        draw.rounded_rectangle(msg_card, radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.text((msg_card[0] + 28, msg_card[1] + 24), "【14:30 盘中估值快报】今日持仓与自选", fill=(15, 23, 42), font=FONT_BODY_BOLD)
        draw.text((msg_card[0] + 28, msg_card[1] + 64), "今日预估收益: +386.50元 (+1.93%)", fill=(220, 38, 38), font=FONT_CARD_TITLE)
        
        wx_items = [
            ("易方达消费行业", "净值 2.5500 (+2.85%)", "+260.00元"),
            ("招商中证白酒", "净值 0.8920 (+2.12%)", "+180.00元"),
            ("华夏半导体芯片", "净值 1.1280 (+1.65%)", "+126.50元"),
            ("富国产业债债券A", "净值 1.2385 (-0.08%)", "-12.00元"),
        ]
        for widx, (wname, wnav, winc) in enumerate(wx_items):
            wy = msg_card[1] + 115 + widx * 56
            draw.text((msg_card[0] + 28, wy), f"• {wname}: {wnav}", fill=(71, 85, 105), font=FONT_BODY)
            draw.text((msg_card[2] - 140, wy), winc, fill=(220, 38, 38) if "+" in winc else (22, 163, 74), font=FONT_BODY_BOLD)

        draw.line([(msg_card[0] + 24, msg_card[3] - 65), (msg_card[2] - 24, msg_card[3] - 65)], fill=(241, 245, 249), width=1)
        draw.text((msg_card[0] + 28, msg_card[3] - 45), "👉 点击前往查看估值详情 ➔ (https://fund.trythis.pw/)", fill=(37, 99, 235), font=FONT_BODY_BOLD)

        draw_vector_check_badge(draw, wx_box[0] + 38, wx_box[3] - 40, radius=10)
        draw.text((wx_box[0] + 56, wx_box[3] - 50), "15:00 申赎截止前30分钟准时送达，调仓止盈心中有数！", fill=(21, 128, 61), font=FONT_BODY_BOLD)

        # 右侧：富文本邮件推送 (高度拉伸)
        mail_box = [cx1 + 40 + half_w + 24, body_y, cx2 - 40, body_bottom]
        draw.rounded_rectangle(mail_box, radius=16, fill=(248, 250, 252), outline=(226, 232, 240), width=1)
        draw.text((mail_box[0] + 28, mail_box[1] + 24), "邮件推送 (21:30 官方净值收益日报)", fill=(30, 64, 175), font=FONT_CARD_TITLE)
        draw.text((mail_box[0] + 28, mail_box[1] + 66), "官方净值清算后，持仓基金今日实际走势明细邮件发送：", fill=(100, 116, 139), font=FONT_BODY)

        mail_card = [mail_box[0] + 24, mail_box[1] + 110, mail_box[2] - 24, mail_box[3] - 70]
        draw.rounded_rectangle(mail_card, radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.rounded_rectangle([mail_card[0] + 16, mail_card[1] + 16, mail_card[2] - 16, mail_card[1] + 74], radius=8, fill=(15, 23, 42))
        draw.text((mail_card[0] + 32, mail_card[1] + 30), "📈 21:30 今日基金实际收益与持仓日报", fill=(255, 255, 255), font=FONT_BODY_BOLD)

        draw.text((mail_card[0] + 28, mail_card[1] + 100), "今日持仓确认收益: +412.30元 (+2.06%)", fill=(220, 38, 38), font=FONT_CARD_TITLE)
        draw.text((mail_card[0] + 28, mail_card[1] + 145), "总资产现值: 68,545.80元 (已更新官方收盘净值)", fill=(100, 116, 139), font=FONT_BODY)
        
        mail_items = [
            ("易方达消费行业股票", "官方净值 2.5512 (+2.90%)", "+265.00元"),
            ("招商中证白酒指数分级", "官方净值 0.8925 (+2.18%)", "+185.00元"),
            ("华夏国证半导体芯片ETF", "官方净值 1.1295 (+1.78%)", "+132.00元"),
        ]
        for midx, (mname, mnav, minc) in enumerate(mail_items):
            my = mail_card[1] + 195 + midx * 56
            draw.text((mail_card[0] + 28, my), f"• {mname}: {mnav}", fill=(71, 85, 105), font=FONT_BODY)
            draw.text((mail_card[2] - 140, my), minc, fill=(220, 38, 38), font=FONT_BODY_BOLD)

        draw_vector_check_badge(draw, mail_box[0] + 38, mail_box[3] - 40, radius=10)
        draw.text((mail_box[0] + 56, mail_box[3] - 50), "支持自定义提醒时段与防窥模式，邮件离线留存，对账一目了然！", fill=(30, 64, 175), font=FONT_BODY_BOLD)

    elif sid == 8:
        # 分镜8: 响应式多端自适应 + 全网免费开源 (满幅 709px)
        draw.text((cx1 + 40, body_y), "全终端深度自适应，手机与电脑始终呈现最高清晰度与触感：", fill=(71, 85, 105), font=FONT_BODY)
        
        # 手机模型 (高度延展至 905)
        phone_box = [cx1 + 40, body_y + 36, cx1 + 540, body_bottom]
        draw.rounded_rectangle(phone_box, radius=24, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        draw.rounded_rectangle([phone_box[0] + 10, phone_box[1] + 14, phone_box[2] - 10, phone_box[3] - 14], radius=18, fill=(248, 250, 252))
        
        # 手机状态栏
        draw.rounded_rectangle([phone_box[0] + 170, phone_box[1] + 20, phone_box[2] - 170, phone_box[1] + 44], radius=12, fill=(15, 23, 42))
        draw.text((phone_box[0] + 28, phone_box[1] + 26), "09:41", fill=(15, 23, 42), font=FONT_CAPTION)
        draw.text((phone_box[0] + 28, phone_box[1] + 62), "自选基金  |  持仓实时估值", fill=(15, 23, 42), font=FONT_BODY_BOLD)
        
        m_funds = [
            ("易方达消费行业", "+260.00元", "+2.85%", "20,000元", True),
            ("华夏半导体芯片", "+126.50元", "+1.65%", "15,000元", True),
            ("招商中证白酒", "+180.00元", "+2.12%", "15,000元", True),
            ("富国产业债A", "-12.00元", "-0.08%", "15,000元", False),
            ("中欧医疗健康", "+145.00元", "+1.45%", "10,000元", True),
        ]
        for midx, (mname, mincome, mpct, mamt, misup) in enumerate(m_funds):
            my = phone_box[1] + 105 + midx * 96
            mbox = [phone_box[0] + 18, my, phone_box[2] - 18, my + 84]
            draw.rounded_rectangle(mbox, radius=12, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
            draw.text((mbox[0] + 16, my + 14), mname, fill=(15, 23, 42), font=FONT_BODY_BOLD)
            draw.text((mbox[0] + 16, my + 48), f"持有 {mamt}", fill=(100, 116, 139), font=FONT_CAPTION)
            draw.text((mbox[2] - 150, my + 14), mincome, fill=(220, 38, 38) if misup else (22, 163, 74), font=FONT_MEDIUM_NUM)
            draw.text((mbox[2] - 120, my + 50), mpct, fill=(220, 38, 38) if misup else (22, 163, 74), font=FONT_CAPTION)

        draw_vector_check_badge(draw, phone_box[0] + 32, phone_box[3] - 34, radius=8)
        draw.text((phone_box[0] + 48, phone_box[3] - 44), "手机端吸顶流 · 触感丝滑不横移", fill=(37, 99, 235), font=FONT_CAPTION)

        # PC 端宽屏专业大盘 (高度拉伸)
        pc_box = [cx1 + 570, body_y + 36, cx2 - 40, body_y + 440]
        draw.rounded_rectangle(pc_box, radius=16, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.rounded_rectangle([pc_box[0], pc_box[1], pc_box[2], pc_box[1] + 52], radius=14, fill=(241, 245, 249))
        draw.text((pc_box[0] + 28, pc_box[1] + 16), "基金名称 / 代码            持有金额        昨日收益      今日收益      最新累计盈亏", fill=(71, 85, 105), font=FONT_BODY_BOLD)
        
        rows = [
            ("易方达消费行业 (110022)", "20,000.00元", "+50.00元", "+260.00元 (+2.85%)", "+1,760.00元"),
            ("华夏半导体芯片 (159995)", "15,000.00元", "-30.00元", "+126.50元 (+1.65%)", "+980.00元"),
            ("招商中证白酒分 (161725)", "15,000.00元", "+40.00元", "+180.00元 (+2.12%)", "+1,420.00元"),
            ("富国产业债债券 (100058)", "15,000.00元", "+10.00元", "-12.00元 (-0.08%)", "+350.00元"),
            ("中欧医疗健康混合 (003095)", "10,000.00元", "+20.00元", "+145.00元 (+1.45%)", "+620.00元"),
        ]
        for ridx, (rname, ramt, ryest, rtoday, rtotal) in enumerate(rows):
            ry = pc_box[1] + 62 + ridx * 68
            draw.text((pc_box[0] + 28, ry + 16), f"{rname}    {ramt}    {ryest}    {rtoday}    {rtotal}", fill=(15, 23, 42), font=FONT_BODY)
            draw.line([(pc_box[0] + 16, ry + 60), (pc_box[2] - 16, ry + 60)], fill=(241, 245, 249), width=1)

        # 终极开源号召横幅 (延展至 905)
        call_box = [cx1 + 570, body_y + 465, cx2 - 40, body_bottom]
        draw.rounded_rectangle(call_box, radius=16, fill=(37, 99, 235), outline=(29, 78, 216), width=1)
        draw.text((call_box[0] + 40, call_box[1] + 34), "在线体验与完整源码：https://fund.trythis.pw/", fill=(255, 255, 255), font=FONT_CARD_TITLE)
        draw.text((call_box[0] + 40, call_box[1] + 82), "GitHub 源码完全免费开源 · 求点赞、投币、收藏一键三连支持！", fill=(219, 234, 254), font=FONT_BODY_BOLD)

# -------------------------------------------------------------
# 5. 视频构建流水线执行
# -------------------------------------------------------------
async def build_pipeline():
    print("=====================================================")
    print("🚀 启动 B站 1080P 高清吸睛视频全自动渲染流水线 (高节奏快切 + 满幅合理排版版)")
    print("=====================================================")

    print("\n[1/5] 正在生成微软超拟真活力男声 (zh-CN-YunxiNeural, rate=+28%)...")
    scene_audios = []
    scene_durations = []
    
    for sc in SCENES:
        sid = sc["id"]
        mp3_path = TEMP_DIR / f"voice_{sid}.mp3"
        await generate_speech_file(sc["tts_text"], mp3_path)
        dur = get_audio_duration(mp3_path)
        dur += 0.2
        sc["duration"] = dur
        sc["frames"] = int(dur * FPS)
        scene_audios.append(mp3_path)
        scene_durations.append(dur)
        print(f"  • 分镜 {sid}: 时长 {dur:.2f} 秒 ({sc['frames']} 帧) -> {sc['title']}")

    total_duration = sum(scene_durations)
    total_frames = sum(sc["frames"] for sc in SCENES)
    print(f"\n📊 视频总时长: {total_duration:.2f} 秒 (共 {total_frames} 帧) - 极佳短视频节奏！")

    print("\n[2/5] 正在合成全局人声音轨并混音背景配乐...")
    concat_list_file = TEMP_DIR / "voice_concat.txt"
    with open(concat_list_file, "w", encoding="utf-8") as f:
        for p in scene_audios:
            f.write(f"file '{p.resolve().as_posix()}'\n")

    raw_voice_wav = TEMP_DIR / "voice_all.wav"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list_file),
        "-c:a", "pcm_s16le", str(raw_voice_wav)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    bgm_wav = TEMP_DIR / "bgm.wav"
    generate_lofi_bgm(bgm_wav, total_duration + 1.0)

    mixed_audio_aac = TEMP_DIR / "audio_final.aac"
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(raw_voice_wav),
        "-i", str(bgm_wav),
        "-filter_complex", "[0:a]volume=1.0[v];[1:a]volume=0.075[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[out]",
        "-map", "[out]",
        "-c:a", "aac", "-b:a", "192k",
        str(mixed_audio_aac)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("✅ 终混音轨已就绪！")

    print("\n[3/5] 正在开启 FFmpeg 1080P libx264 硬件管道...")
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(mixed_audio_aac),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(FINAL_VIDEO_PATH)
    ]

    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("\n[4/5] 正在渲染高级舒服浅色质感帧 (满幅合理排版) 并压制成片...")
    card_box = [45, 25, WIDTH - 45, 935]

    for sc in SCENES:
        sid = sc["id"]
        frames_count = sc["frames"]
        sub_text = sc["subtitle_text"]
        tag_text = sc["tag"]

        for f_in_scene in range(frames_count):
            img = Image.new("RGB", (WIDTH, HEIGHT), (248, 250, 252))
            draw = ImageDraw.Draw(img)

            draw_gradient_background(draw, f_in_scene)
            draw_main_window(draw, card_box, tag_text)
            render_scene_content(draw, sc, card_box, f_in_scene, frames_count)
            draw_floating_subtitle_bar(draw, sub_text)

            pipe.stdin.write(img.tobytes())

    pipe.stdin.close()
    pipe.wait()
    print("✅ 视频渲染压制全量完成！")

    print("\n[5/5] 更新 B站 专属爆款宣发物料指南...")
    generate_promo_kit(total_duration)
    print("✅ 宣发物料已生成！")

def generate_promo_kit(duration: float):
    kit_content = f"""# 基金实时估值系统 · B站专属流量爆款宣发全套物料 (高节奏快切 + 8大核心功能全景版)

> **视频基本信息**：
> - 视频文件：`media_kit/fund_valuation_promo.mp4`
> - 画质规格：1080P 30FPS 超清标准，H.264 + AAC
> - 视频时长：约 {duration:.1f} 秒（快节奏高完播率 35~50s 黄金区间，单场景 4 秒紧凑切换）
> - 视觉主题：高级舒适浅色金融风 (Clean Light Finance)，清爽透气、全幅布局填满、无多余空白断层
> - 核心特色：包含 AI 截图自动建仓、持仓透视与智能风险诊断（重仓黄金/消费连续下行预警）、微信邮件双提醒、日内分时走势图、双核穿透

---

## 一、 推荐爆款标题矩阵（精选 3 组，建议直接复制）

### 方案 A（🔥 强烈推荐 · 痛点直击 + 全功能震撼，点击率 CTR 极高）
**【全网首发】天天基金估值被下线后，我手搓了一个实时估值神器！AI识图建仓+分时走势+持仓智能诊断，源码全开源！**

### 方案 B（⚡ 科技数码 / 独立开发极客风，完播率高）
**下午2点半别再开盲盒了！自研基金盘中秒级估值系统：截图一秒建仓、分时脉冲曲线、微信邮件准时推送到手机！**

### 方案 C（📈 搞钱理财 / 实用干货型）
**基金盘中到底亏了多少钱？手把手教你秒算今日到手收益，持仓透视+连续下行风险预警，附在线体验与源码！**

---

## 二、 视频简介模板（针对 B站 搜索算法 SEO 优化）

```text
天天基金和支付宝盘中估值全面下架后，白天大盘剧烈波动，根本不知道手里基金赚亏几何，只能晚上 8 点等基金公司公布净值开盲盒？

受够了收盘挨打的痛苦，我花了两周自研开发了这套【基金实时估值系统】！
不仅秒级高频穿透，甚至把日内全天 240 点的分时走势图、AI 视觉截图一秒建仓、持仓智能体检诊断都做进去了！

🔥 核心硬核功能全景：
1. 【独家日内分时走势图】：像看股票分时线一样看基金盘中走势，均线对比，捕捉下午跳水与拉升买卖点！
2. 【AI 视觉识图截图建仓】：持仓基金太多懒得录？直接上传支付宝、天天基金持仓截图，大模型一秒识别自动录入！
3. 【组合透视与智能诊断】：底层穿透股债现金配比，重仓行业风格分析，重仓板块连续下行及时预警，防踩坑！
4. 【双核高频穿透引擎】：
   - 股票型/混合型：秒级直连交易所行情，按季报前十大重仓逐只加权穿透；
   - 纯债基金：接入十年期国债活跃收益率 (103.TY00Y) 与组合久期波动模型，彻底告别恒定为零！
5. 【对标支付宝4大指标】：输入持有金额，盘中实时推算今天实收到手赚亏多少钱（如 +386.50元）！
6. 【离线双通道准时推送】：14:30 尾盘调仓提醒 + 21:30 官方净值收益日报，微信 Server酱 与富文本邮件准时直达手机！
7. 【全终端深度自适应】：手机端吸顶卡片流 + 电脑端专业高密度大盘。

📌 在线体验与完整源代码：
体验地址与 GitHub 仓库源码已放在【置顶评论】中，开箱即用，支持一键 Docker 私有化自建！

如果本期视频和工具对你有帮助，请务必【点赞、投币、收藏】一键三连支持一下独立开发者，大家的鼓励就是持续更新最大的动力！感谢大家！
```

---

## 三、 推荐热门标签 (Tags，直接复制填入 B站 标签栏)
`基金` `基金实时估值` `理财` `支付宝基金` `天天基金` `股票` `投资理财` `独立开发` `开源项目` `程序员` `Spring Boot` `React` `AI应用`

---

## 四、 爆款置顶评论模板（高转化率引导）

```text
各位基民与极客小伙伴大家好！感谢大家观看本期视频 🚀

📌 在线体验与开源地址已整理好：
👉 在线体验网址：https://fund.trythis.pw/
👉 GitHub 完整开源项目：https://github.com/duyuanfu/fund-valuation

💡 常见问题与功能答疑：
1. 【如何使用】：支持代码快速添加，也可以用逗号批量导入，更支持上传支付宝持仓截图一秒 AI 识别自动建仓；
2. 【持仓诊断】：提供全组合股债穿透与重仓板块连续下行风险预警，帮助大家及时规避回调踩坑；
3. 【定时提醒】：在设置中绑定邮箱或微信 Server酱，每个交易日 14:30 和 21:30 准时接收盈亏播报；
4. 【如何私有化自建】：项目已提供一键 Docker Compose 部署脚本，单机 800MB 内存即可轻量运行。

大家平时下午看盘最常关注哪只基金？欢迎在评论区留言交流！
觉得项目不错的小伙伴，求大佬们顺手点个【一键三连】支持一下开源作者，非常感谢！❤️
```
"""
    with open(PROMO_KIT_PATH, "w", encoding="utf-8") as f:
        f.write(kit_content)

if __name__ == "__main__":
    asyncio.run(build_pipeline())
