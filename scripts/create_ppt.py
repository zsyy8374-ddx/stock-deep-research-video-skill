#!/usr/bin/env python3
"""
📌 个股深度研究视频 — PPT生成模板
每次使用：改 STOCK_NAME, STOCK_CODE 和内容数组
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

# ── 配色 ──
BG_DARK    = RGBColor(0x0A,0x25,0x40)
BG_MID     = RGBColor(0xF5,0xF7,0xFA)
WHITE      = RGBColor(0xFF,0xFF,0xFF)
TEXT_DARK  = RGBColor(0x0A,0x25,0x40)
TEXT_BODY  = RGBColor(0x42,0x54,0x66)
LIGHT_GRAY = RGBColor(0x88,0x98,0xAA)
BLUE       = RGBColor(0x1D,0x4E,0xD8)
GREEN      = RGBColor(0x0E,0x9F,0x6E)
ORANGE     = RGBColor(0xD9,0x77,0x06)
RED        = RGBColor(0xDC,0x26,0x26)
GOLD       = RGBColor(0xE8,0xC5,0x4A)

# ── 字号（全部≥15）──
SZ_MIN  = 15; SZ_BODY = 16; SZ_H3 = 18; SZ_H2 = 26
SZ_H1   = 34; SZ_COV = 64; SZ_NUM = 40; SZ_TAG = 15

# ═══════ 每次改这里 ═══════
STOCK_NAME = "股票名"
STOCK_CODE = "000000"
STOCK_TAG1 = "核心标签1"
STOCK_TAG2 = "核心标签2"
STOCK_TAG3 = "核心标签3"
STOCK_DESC = "一句话描述"
OUTPUT     = f"/tmp/个股深度研究_{STOCK_NAME}_{STOCK_CODE}_20260724.pptx"
# ═══════════════════════════

# ── 辅助函数 ──
def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color
def rect(slide, l, t, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()
def rnd(slide, l, t, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()
def tb(slide, l, t, w, h, txt, sz=SZ_BODY, clr=TEXT_DARK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = txt
    p.font.size = Pt(sz); p.font.color.rgb = clr; p.font.bold = bold
    p.font.name = 'Microsoft YaHei'; p.alignment = align
def lines(slide, l, t, w, h, items, sz=SZ_BODY, clr=TEXT_BODY):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    cmap = {'GREEN':GREEN,'RED':RED,'BLUE':BLUE,'ORANGE':ORANGE,'GRAY':LIGHT_GRAY,'WHITE':WHITE}
    for idx, line in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(4)
        matched = False
        for cn, cr in cmap.items():
            if str(line).endswith(f'|{cn}'):
                p.text = str(line).replace(f'|{cn}','')
                p.font.size = Pt(sz); p.font.color.rgb = cr; p.font.name = 'Microsoft YaHei'
                matched = True; break
        if not matched:
            p.text = line; p.font.size = Pt(sz); p.font.color.rgb = clr; p.font.name = 'Microsoft YaHei'
def tag(slide, x, y, txt, bg_clr=BLUE, fg=WHITE):
    w = max(len(txt)*0.13 + 0.35, 1.2)
    rnd(slide, x, y, w, 0.33, bg_clr)
    tb(slide, x+0.05, y+0.02, w-0.1, 0.28, txt, SZ_TAG, fg, False, PP_ALIGN.CENTER)

# ════════════════════════════
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ═══ 1. 封面 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, BG_DARK)
rect(s, 0,0,13.333,0.06, BLUE)
tb(s, 1.0,0.4,6,0.5, '🛰️  Dengxian AI Research', SZ_BODY, LIGHT_GRAY)
tb(s, 1.0,2.0,10,0.5, '个股深度研究 · 25引擎全量扫描', SZ_BODY+1, LIGHT_GRAY)
tb(s, 1.0,2.6,11,1.2, STOCK_NAME, SZ_COV, WHITE, True)
tb(s, 1.0,3.6,11,0.7, f'{STOCK_CODE}.SH', SZ_NUM, RGBColor(0x55,0x66,0x77))
tb(s, 1.0,4.3,11,0.6, STOCK_DESC, SZ_BODY+4, RGBColor(0xBB,0xCC,0xDD))
for i, t in enumerate([STOCK_TAG1, STOCK_TAG2, STOCK_TAG3]):
    x = 1.0 + i*3.5
    rnd(s, x,5.1,3.0,0.38, RGBColor(0x1A,0x3A,0x5A))
    tb(s, x,5.13,3.0,0.3, t, SZ_TAG, RGBColor(0xCC,0xDD,0xEE), False, PP_ALIGN.CENTER)
tb(s, 1.0,6.5,6,0.4, '2026年7月24日', SZ_MIN, LIGHT_GRAY)

# ═══ 2. 公司概况 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '公司概况', SZ_H2, TEXT_DARK, True)
tb(s, 0.8,1.1,12,0.6, '', SZ_BODY, TEXT_BODY)  # 公司简介
rnd(s, 0.8,1.8,5.8,2.8, BG_MID)
tb(s, 1.0,1.9,5.4,0.4, '主营业务', SZ_H3, TEXT_DARK, True)
rnd(s, 7.0,1.8,5.8,2.8, BG_MID)
tb(s, 7.2,1.9,5.4,0.4, '概念板块', SZ_H3, TEXT_DARK, True)

# ═══ 3. 财务分析 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '财务分析', SZ_H2, TEXT_DARK, True)

# ═══ 4. 核心催化剂 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '核心催化剂', SZ_H2, TEXT_DARK, True)

# ═══ 5. 技术面+资金面 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '技术面 · 资金面', SZ_H2, TEXT_DARK, True)

# ═══ 6. 风险提示 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '风险提示', SZ_H2, TEXT_DARK, True)

# ═══ 7. 综合评分+结束 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, 0.8,0.4,1.5,0.04, BLUE)
tb(s, 0.8,0.6,10,0.6, '综合评分', SZ_H2, TEXT_DARK, True)

# ═══ 8. 结束页 ═══
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, BG_DARK)
rect(s, 0,0,13.333,0.06, BLUE)
tb(s, 1.0,2.5,11,1.2, STOCK_NAME, 56, WHITE, True, PP_ALIGN.CENTER)
tb(s, 1.0,3.3,11,0.6, f'{STOCK_CODE}.SH · 深度研究', SZ_BODY+6, RGBColor(0x88,0x99,0xAA), False, PP_ALIGN.CENTER)

prs.save(OUTPUT)
print(f'✅ {OUTPUT}')
print(f'   {os.path.getsize(OUTPUT)/1024:.0f}KB, {len(prs.slides)}页')
