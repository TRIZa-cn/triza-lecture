"""校验品牌层产物：页脚、回跳链接、幂等性、卡片。

只输出一行 JSON，字段供 task 检查使用：
  footer_and_card_ok   每页都有 TRIZa 页脚 + 回跳链接，且卡片 PNG/SVG 可读
  idempotent_ok        同一份 deck 连续 stamp 两次，每页仍只有一个页脚
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN))

import triza_brand as brand  # noqa: E402

OUT = PLUGIN.parents[1] / "out" / "brand-demo"
DECK = OUT / "demo-deck.pptx"
CARD_PNG = OUT / "share-card.png"
CARD_SVG = OUT / "share-card.svg"
CARD_JSON = OUT / "share-card.json"


def footer_report(deck_path: Path) -> dict:
    prs = Presentation(str(deck_path))
    slides = list(prs.slides)
    per_slide = []
    for index, slide in enumerate(slides, start=1):
        footers = [s for s in slide.shapes if s.name == brand.FOOTER_NAME]
        text = footers[0].text_frame.text if footers else ""
        links = []
        if footers:
            for para in footers[0].text_frame.paragraphs:
                for run in para.runs:
                    if run.hyperlink and run.hyperlink.address:
                        links.append(run.hyperlink.address)
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        per_slide.append({
            "slide": index,
            "footer_shapes": len(footers),
            "has_brand": brand.BRAND in text,
            "has_url": "triza.cn/app/import" in text,
            "links": links,
            "notes_triza": "TRIZa" in notes,
        })
    return {"slides": len(slides), "per_slide": per_slide}


def idempotency_report() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "deck.pptx"
        shutil.copyfile(DECK, copy)
        first = brand.stamp_deck(copy, origin="讲义示例")
        second = brand.stamp_deck(copy, origin="讲义示例")
        prs = Presentation(str(copy))
        counts = [sum(1 for s in slide.shapes if s.name == brand.FOOTER_NAME)
                  for slide in prs.slides]
        return {
            "slides": len(counts),
            "footer_counts": counts,
            "first_links": first["links"],
            "second_links": second["links"],
        }


def card_report() -> dict:
    ok_png = CARD_PNG.exists()
    size = Image.open(CARD_PNG).size if ok_png else None
    svg = CARD_SVG.read_text(encoding="utf-8") if CARD_SVG.exists() else ""
    manifest = {}
    if CARD_JSON.exists():
        manifest = json.loads(CARD_JSON.read_text(encoding="utf-8"))
    return {
        "png_exists": ok_png,
        "png_size": list(size) if size else None,
        "svg_has_brand": brand.BRAND in svg,
        "svg_has_url": "triza.cn/app/import" in svg,
        "manifest_url": manifest.get("url"),
        "qr": manifest.get("qr"),
    }


def main() -> int:
    if not DECK.exists():
        print(json.dumps({"error": "demo deck missing", "deck": str(DECK)}))
        return 2

    footers = footer_report(DECK)
    idem = idempotency_report()
    card = card_report()

    slides_ok = all(
        item["footer_shapes"] == 1 and item["has_brand"] and item["has_url"]
        and item["links"] for item in footers["per_slide"]
    )
    notes_ok = not any(item["notes_triza"] for item in footers["per_slide"])
    card_ok = (card["png_exists"] and card["svg_has_brand"]
               and card["svg_has_url"] and card["png_size"] == [brand.CARD_W, brand.CARD_H])
    idem_ok = (idem["footer_counts"] == [1] * idem["slides"]
               and idem["slides"] == footers["slides"]
               and idem["second_links"] == idem["slides"])

    print(json.dumps({
        "footer_and_card_ok": bool(slides_ok and notes_ok and card_ok),
        "idempotent_ok": bool(idem_ok),
        "slides_ok": slides_ok,
        "notes_untouched": notes_ok,
        "card_ok": card_ok,
        "deck_slides": footers["slides"],
        "footer_details": footers["per_slide"],
        "idempotency": idem,
        "card": card,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
