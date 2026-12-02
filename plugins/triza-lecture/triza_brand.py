"""TRIZa 品牌层：给讲义课件与分享卡片注入来源标识与可回跳链接。

设计约束（改代码前先读）：
- 只增加**可见**的文本框与超链接：不写 notes、不碰 `<p:timing>` 动画 XML、不动母版。
- **幂等**：先按名字删掉旧形状再写，重复执行不会叠成两层。
- 只占页脚窄带（默认距底 0.34in、高 0.26in），不压正文；用户删掉这个文本框即可去标识。
- **不画假二维码**：没装 qrcode 库就不画，卡片只用文本链接。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

BRAND = "TRIZa"
SITE = "https://triza.cn/app"
IMPORT_PATH = "/import"
FOOTER_NAME = "TRIZa 来源标识"
PAGE_NAME = "TRIZa 页码"
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x8B, 0x98, 0xA9)
ACCENT = RGBColor(0x25, 0x63, 0xEB)

CJK_FONT = "微软雅黑"


def deck_id_of(path: str | os.PathLike) -> str:
    """文件内容哈希，用于把分享卡片与具体课件版本绑起来。"""
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return digest[:12]


def deep_link(deck_id: str, medium: str = "deck") -> str:
    return f"{SITE}{IMPORT_PATH}#src=lecture&deck={deck_id}&m={medium}"


def _set_run_font(run, size: float, color: RGBColor, *, bold: bool = False,
                  name: str = CJK_FONT) -> None:
    font = run.font
    font.size = Pt(size)
    font.bold = bold
    font.color.rgb = color
    font.name = name
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", name)


def _drop_named(slide, names: tuple[str, ...]) -> int:
    dropped = 0
    for shape in list(slide.shapes):
        if shape.name in names:
            shape._element.getparent().remove(shape._element)
            dropped += 1
    return dropped


def stamp_footer(prs, deck_id: str, *, origin: str = "讲义",
                 page_numbers: bool = True, link: bool = True) -> dict:
    """给每页写一行页脚：`TRIZa · 讲义 · https://…/import#…`。

    返回统计，便于验收脚本核对（不是给人看的日志）。
    """
    url = deep_link(deck_id)
    width = prs.slide_width
    height = prs.slide_height
    left = Inches(0.35)
    top = Emu(int(height - Inches(0.34)))
    box_w = Emu(int(width * 0.66))
    box_h = Inches(0.26)

    written = 0
    links = 0
    for index, slide in enumerate(prs.slides, start=1):
        _drop_named(slide, (FOOTER_NAME, PAGE_NAME))

        box = slide.shapes.add_textbox(left, top, box_w, box_h)
        box.name = FOOTER_NAME
        tf = box.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = 0
        tf.margin_top = tf.margin_bottom = 0
        para = tf.paragraphs[0]
        para.alignment = PP_ALIGN.LEFT

        mark = para.add_run()
        mark.text = f"{BRAND} · {origin} · "
        _set_run_font(mark, 8, ACCENT, bold=True)

        sep = para.add_run()
        sep.text = "可复现的讲义产物 → "
        _set_run_font(sep, 8, MUTED)

        tail = para.add_run()
        tail.text = url
        _set_run_font(tail, 8, MUTED)
        if link:
            tail.hyperlink.address = url
            links += 1

        if page_numbers:
            pbox = slide.shapes.add_textbox(
                Emu(int(width - Inches(1.9))), top, Inches(1.55), box_h
            )
            pbox.name = PAGE_NAME
            ptf = pbox.text_frame
            ptf.word_wrap = False
            ptf.margin_left = ptf.margin_right = 0
            ptf.margin_top = ptf.margin_bottom = 0
            pp = ptf.paragraphs[0]
            pp.alignment = PP_ALIGN.RIGHT
            prun = pp.add_run()
            prun.text = f"P{index:02d} / {len(prs.slides._sldIdLst):02d}"
            _set_run_font(prun, 8, MUTED)
        written += 1

    return {"slides": len(prs.slides._sldIdLst), "footer_slides": written,
            "links": links, "url": url, "deck_id": deck_id}


def stamp_deck(src: str | os.PathLike, dst: str | os.PathLike | None = None,
               *, deck_id: str | None = None, origin: str = "讲义") -> dict:
    from pptx import Presentation

    src = Path(src)
    dst = Path(dst) if dst else src
    did = deck_id or deck_id_of(src)
    prs = Presentation(str(src))
    stats = stamp_footer(prs, did, origin=origin)
    out = dst.with_suffix(".tmp" + dst.suffix) if dst.suffix else dst
    prs.save(str(out))
    os.replace(out, dst)
    stats["path"] = str(dst)
    return stats


# ---------------------------------------------------------------- 分享卡片

CARD_W, CARD_H = 1200, 630
CARD_BG = (11, 18, 32)
CARD_BAND = (17, 26, 43)
CARD_FG = (230, 237, 243)
CARD_MUTED = (139, 152, 169)
CARD_ACCENT = (79, 140, 255)


def _font_path(bold: bool) -> str | None:
    candidates = (
        [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"]
        if bold else
        [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"]
    )
    candidates += [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _load_font(size: int, bold: bool = False):
    from PIL import ImageFont

    path = _font_path(bold)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _wrap(draw, text: str, font, max_width: int) -> list[str]:
    lines, current = [], ""
    for char in text:
        trial = current + char
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = char
    if current:
        lines.append(current)
    return lines


def share_card(title: str, subtitle: str, deck_id: str,
               out_dir: str | os.PathLike, *, medium: str = "card",
               extra: str | None = None) -> dict:
    """生成 1200×630 分享卡片：PNG（位图分享）+ SVG（矢量可复核）。"""
    from PIL import Image, ImageDraw

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    url = deep_link(deck_id, medium)
    img = Image.new("RGB", (CARD_W, CARD_H), CARD_BG)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, 8, CARD_H], fill=CARD_ACCENT)
    draw.rectangle([0, CARD_H - 150, CARD_W, CARD_H], fill=CARD_BAND)

    wordmark = _load_font(40, bold=True)
    tagline = _load_font(20)
    title_font = _load_font(58, bold=True)
    sub_font = _load_font(24)
    meta_font = _load_font(19)
    url_font = _load_font(24, bold=True)

    draw.text((64, 52), BRAND, font=wordmark, fill=CARD_FG)
    draw.text((64 + int(draw.textlength(BRAND + "  ", font=wordmark)), 66),
              "TRIZ 方法 · 可复核的讲义产物", font=tagline, fill=CARD_ACCENT)

    y = 176
    for line in _wrap(draw, title, title_font, CARD_W - 128):
        draw.text((64, y), line, font=title_font, fill=CARD_FG)
        y += 74
    y += 10
    for line in _wrap(draw, subtitle, sub_font, CARD_W - 128):
        draw.text((64, y), line, font=sub_font, fill=CARD_MUTED)
        y += 36

    chips = ("原生形状 PPTX", "spec.json 可复算", "页脚可回跳")
    chip_font = _load_font(20, bold=True)
    chip_x = 64
    for label in chips:
        text_w = int(draw.textlength(label, font=chip_font))
        draw.rounded_rectangle([chip_x, 392, chip_x + text_w + 40, 442],
                               radius=10, fill=(20, 30, 48), outline=(40, 54, 78), width=2)
        draw.text((chip_x + 20, 404), label, font=chip_font, fill=CARD_MUTED)
        chip_x += text_w + 40 + 18

    draw.line([(64, CARD_H - 172), (CARD_W - 64, CARD_H - 172)],
              fill=(40, 54, 78), width=2)
    draw.text((64, CARD_H - 138), "打开链接 → 在 TRIZa Desktop 里看完整讲义与动画",
              font=meta_font, fill=CARD_MUTED)
    draw.text((64, CARD_H - 100), url, font=url_font, fill=CARD_ACCENT)
    if extra:
        draw.text((64, CARD_H - 58), extra, font=meta_font, fill=CARD_MUTED)
    draw.text((CARD_W - 300, CARD_H - 58), f"deck {deck_id}", font=meta_font,
              fill=CARD_MUTED)

    png = out_dir / "share-card.png"
    img.save(png, "PNG")

    svg = _card_svg(title, subtitle, url, deck_id, extra)
    svg_path = out_dir / "share-card.svg"
    svg_path.write_text(svg, encoding="utf-8")

    manifest = {
        "brand": BRAND,
        "title": title,
        "subtitle": subtitle,
        "deck_id": deck_id,
        "url": url,
        "medium": medium,
        "png": str(png),
        "svg": str(svg_path),
        "size": [CARD_W, CARD_H],
        "qr": None,
        "qr_note": "未安装 qrcode 库，未生成二维码；卡片只给文本链接，不画假码",
    }
    (out_dir / "share-card.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _card_svg(title: str, subtitle: str, url: str, deck_id: str,
              extra: str | None) -> str:
    """与 PNG 同源的矢量版本；文本可被检索，便于验收脚本核对。"""
    lines_title = [line for line in re.split(r"(?<=。)", title) if line] or [title]
    title_tspans = "".join(
        f'<tspan x="64" dy="{0 if i == 0 else 74}">{_esc(line)}</tspan>'
        for i, line in enumerate(lines_title)
    )
    extra_text = (f'<text x="64" y="572" font-size="19" fill="#8b98a9">'
                  f'{_esc(extra)}</text>' if extra else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="#0b1220"/>
  <rect width="8" height="630" fill="#4f8cff"/>
  <rect y="480" width="1200" height="150" fill="#111a2b"/>
  <text x="64" y="86" font-family="Microsoft YaHei, Segoe UI" font-size="40" font-weight="700" fill="#e6edf3">TRIZa</text>
  <text x="190" y="86" font-family="Microsoft YaHei, Segoe UI" font-size="20" fill="#4f8cff">TRIZ 方法 · 可复核的讲义产物</text>
  <text x="64" y="250" font-family="Microsoft YaHei, Segoe UI" font-size="58" font-weight="700" fill="#e6edf3">{title_tspans}</text>
  <text x="64" y="360" font-family="Microsoft YaHei, Segoe UI" font-size="24" fill="#8b98a9">{_esc(subtitle)}</text>
  <line x1="64" y1="458" x2="1136" y2="458" stroke="#28364e" stroke-width="2"/>
  <rect x="64" y="392" width="188" height="50" rx="10" fill="#141e30" stroke="#28364e" stroke-width="2"/>
  <text x="84" y="424" font-family="Microsoft YaHei, Segoe UI" font-size="20" font-weight="700" fill="#8b98a9">原生形状 PPTX</text>
  <rect x="270" y="392" width="196" height="50" rx="10" fill="#141e30" stroke="#28364e" stroke-width="2"/>
  <text x="290" y="424" font-family="Microsoft YaHei, Segoe UI" font-size="20" font-weight="700" fill="#8b98a9">spec.json 可复算</text>
  <rect x="484" y="392" width="176" height="50" rx="10" fill="#141e30" stroke="#28364e" stroke-width="2"/>
  <text x="504" y="424" font-family="Microsoft YaHei, Segoe UI" font-size="20" font-weight="700" fill="#8b98a9">页脚可回跳</text>
  <text x="64" y="500" font-family="Microsoft YaHei, Segoe UI" font-size="19" fill="#8b98a9">打开链接 → 在 TRIZa Desktop 里看完整讲义与动画</text>
  <text x="64" y="540" font-family="Microsoft YaHei, Segoe UI" font-size="24" font-weight="700" fill="#4f8cff">{_esc(url)}</text>
  {extra_text}
  <text x="900" y="572" font-family="Consolas, monospace" font-size="19" fill="#8b98a9">deck {deck_id}</text>
</svg>
"""


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="TRIZa 讲义品牌层：页脚与分享卡片")
    sub = parser.add_subparsers(dest="cmd", required=True)

    stamp = sub.add_parser("stamp", help="给课件每页写 TRIZa 页脚与回跳链接")
    stamp.add_argument("deck")
    stamp.add_argument("--out", default=None)
    stamp.add_argument("--deck-id", default=None)
    stamp.add_argument("--origin", default="讲义")

    card = sub.add_parser("card", help="生成分享卡片（PNG + SVG）")
    card.add_argument("--out-dir", required=True)
    card.add_argument("--title", required=True)
    card.add_argument("--subtitle", default="")
    card.add_argument("--deck-id", required=True)
    card.add_argument("--extra", default=None)

    args = parser.parse_args(argv)
    if args.cmd == "stamp":
        print(json.dumps(stamp_deck(args.deck, args.out, deck_id=args.deck_id,
                                    origin=args.origin), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(share_card(args.title, args.subtitle, args.deck_id,
                                    args.out_dir, extra=args.extra),
                         ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
