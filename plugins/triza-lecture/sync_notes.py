# -*- coding: utf-8 -*-
"""把 notes.md（## PNN 分页）同步回 pptx 的备注页。

讲稿以 notes.md 为源、pptx 为产物。改完 notes.md 后跑一次，把内容搬回 pptx。

用法：
    python sync_notes.py --md 讲稿.md --pptx 课件.pptx
    python sync_notes.py --md 讲稿.md --pptx 课件.pptx --dry-run   # 只检查不写

注意：
    - pptx 若被 PowerPoint 打开，保存会失败，先关掉再跑。
    - 只搬每页内容，不改 pptx 页面形状与 notes.md 原文。
    - 页数不匹配会报在返回 JSON 的 pptx_pages_without_md / md_pages_beyond_pptx 里。
"""
import argparse
import json
import re
import sys


def parse_md(path):
    """按 ## PNN 分页，返回 {页号: 内容}。"""
    text = open(path, encoding='utf-8').read()
    blocks = re.split(r'## P(\d+)', text)
    pages = {}
    for i in range(1, len(blocks) - 1, 2):
        pages[int(blocks[i])] = blocks[i + 1].strip()
    return pages


def main():
    ap = argparse.ArgumentParser(description='同步 notes.md 到 pptx 备注页')
    ap.add_argument('--md', required=True, help='讲稿源（## PNN 分页）')
    ap.add_argument('--pptx', required=True, help='目标课件')
    ap.add_argument('--dry-run', action='store_true', help='只检查不保存')
    args = ap.parse_args()

    from pptx import Presentation

    pages = parse_md(args.md)
    prs = Presentation(args.pptx)
    result = {
        'md_pages': len(pages),
        'pptx_slides': len(prs.slides),
        'written': 0,
        'pptx_pages_without_md': [],
        'md_pages_beyond_pptx': [],
        'dry_run': args.dry_run,
    }

    for idx, slide in enumerate(prs.slides, 1):
        if idx in pages:
            if not args.dry_run:
                slide.notes_slide.notes_text_frame.text = pages[idx]
            result['written'] += 1
        else:
            result['pptx_pages_without_md'].append(idx)

    for idx in pages:
        if idx > len(prs.slides):
            result['md_pages_beyond_pptx'].append(idx)

    if not args.dry_run and result['written'] > 0:
        prs.save(args.pptx)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
