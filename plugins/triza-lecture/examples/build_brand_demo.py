"""生成一份带 TRIZa 页脚的示例讲义，并出分享卡片。

产物在 triza-lecture/out/brand-demo/：
  demo-deck.pptx   三页示例课件（每页底部有 TRIZa 来源标识 + 回跳链接）
  share-card.png   1200×630 分享卡片
  share-card.svg   同源矢量版（文本可检索）

这不是讲义内容本身，只是品牌层的可运行示例：把 triza_brand.stamp_deck() 套在
真实课件上即可，形状与动画都不受影响。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN))

import triza_brand as brand  # noqa: E402

OUT = PLUGIN.parents[1] / "out" / "brand-demo"
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x6B, 0x72, 0x80)
ACCENT = RGBColor(0x25, 0x63, 0xEB)
PAPER = RGBColor(0xF8, 0xFA, 0xFC)


def _font(run, size, color, bold=False):
    font = run.font
    font.size = Pt(size)
    font.bold = bold
    font.color.rgb = color
    font.name = "微软雅黑"
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", "微软雅黑")


def _text(slide, x, y, w, h, text, size, color, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    _font(run, size, color, bold)
    return box


def _node(slide, x, y, w, h, label):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    shape.line.color.rgb = INK
    shape.line.width = Pt(1.25)
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = label
    _font(run, 18, INK, True)
    return shape


def _arrow(slide, x1, y1, x2, y2):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                      Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = ACCENT
    conn.line.width = Pt(2)
    ln = conn.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return conn


def build_deck(path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 第 1 页：标题
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PAPER
    bg.line.fill.background()
    _text(s1, 0.9, 2.05, 10, 0.4, "TRIZa 讲义示例 · 01", 16, ACCENT, True)
    _text(s1, 0.9, 2.55, 11.5, 1.6, "把功能图讲成一句话", 46, INK, True)
    _text(s1, 0.9, 4.15, 10.5, 1.1,
          "A 对 Z 做了 什么，才让 B 变了——一条线只讲一个动词。",
          20, MUTED)
    rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(5.55),
                               Inches(1.6), Pt(4))
    rule.fill.solid()
    rule.fill.fore_color.rgb = ACCENT
    rule.line.fill.background()

    # 第 2 页：A-Z-B 功能链
    s2 = prs.slides.add_slide(blank)
    _text(s2, 0.9, 0.75, 11.5, 0.6, "一条功能句 = 一个组件 + 一个动词 + 一个组件",
          28, INK, True)
    _node(s2, 1.1, 2.9, 2.9, 1.2, "A · 讲稿")
    _node(s2, 5.2, 2.9, 2.9, 1.2, "Z · 功能句")
    _node(s2, 9.3, 2.9, 2.9, 1.2, "B · 图上的线")
    _arrow(s2, 4.05, 3.5, 5.15, 3.5)
    _arrow(s2, 8.15, 3.5, 9.25, 3.5)
    _text(s2, 0.9, 4.85, 11.5, 0.8,
          "讲稿里没讲成功能句的组件，图上就不画线；宁可留白，也不要让观众开始找“这是什么”。",
          16, MUTED)

    # 第 3 页：验收
    s3 = prs.slides.add_slide(blank)
    _text(s3, 0.9, 0.75, 11.5, 0.6, "验收：今晚就能做的一个动作", 28, INK, True)
    items = [
        ("01", "给自己系统画出三组件以上的功能图"),
        ("02", "圈出至少一处“图上没有的线”"),
        ("03", "用一句话说出那条线缺了哪个动词"),
    ]
    y = 2.1
    for num, text in items:
        _text(s3, 0.9, y, 0.9, 0.5, num, 22, ACCENT, True)
        _text(s3, 1.75, y - 0.02, 10.5, 0.6, text, 20, INK)
        y += 1.05

    prs.save(str(path))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    deck = OUT / "demo-deck.pptx"
    build_deck(deck)
    deck_id = brand.deck_id_of(deck)
    stamp = brand.stamp_deck(deck, origin="讲义示例")
    card = brand.share_card(
        "把功能图讲成一句话",
        "TRIZ 功能分析 60 分钟：从 A→Z→B 到可复核的 PPTX 与 spec.json",
        deck_id,
        OUT,
        extra="示例课件 · 3 页 · 页脚即来源标识",
    )
    print(json.dumps({"stamp": stamp, "card": card, "out_dir": str(OUT)},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
