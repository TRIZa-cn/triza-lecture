# triza-lecture

把一节课从**设计**做到**可播放的演播版**的流水线。

这个目录是插件骨架，目前只放方法与约定，不放具体讲义内容。
讲义源码、讲稿、生成脚本留在作者本地工作盘，不随本仓发布（见 `README.md` 的白名单说明）。

## 它解决什么问题

做一节课会反复踩同样的坑：

1. 讲稿写得挺顺，但**结构缺段**——收场没有可执行动作，学生听完就散了；
2. 图没画，或者画了但对不上讲稿——图上有的词，讲稿里没讲；
3. 录音要一遍遍重来，改一句稿就重录整段；
4. 录完发现动画和旁白对不上——观众不知道该看哪里；
5. 做完没人验收，只有"感觉还不错"。

这条流水线给每个环节一个**可检查的出口**，而不是靠感觉。

从 `lecture-understanding` 开始。先定听众应当做出的判断，再用相关技能落实讲稿、图形和演播时机。

## 五段流水线

| 段 | 输入 | 产出 | 门禁（不过就不许往下走） |
|---|---|---|---|
| 1 设计 | 一个能一句话说清的钉子 | 七段结构表 + 验收标准 | 收场有"绝招"且≠"回去想想"；验收标准可观察 |
| 2 讲稿 | 结构表 | 逐字稿 + 导演指令（分两段） | 每页只讲一个点；术语首次出现有白话 |
| 3 排版 | 讲稿 | `.pptx`（原生形状，非位图） | 字号下限、溢出检查、页脚页码 |
| 4 配音 | 定稿讲稿 | 逐页音频 | 只用允许的声音源；不串页、不丢句 |
| 5 合成 | 音频 + 版式 | 演播版（自动翻页 + 定时动画） | 每页有音频、能自动播、动画与台词对齐 |

设计段与验收标准为什么分开：**七段管"抓不抓得住"，验收管"学没学会"**。
前者来自商业课方法论，后者要用逆向设计补，两者不能互相替代。

## 目录

```
plugins/triza-lecture/
  README.md         本文件
  pipeline.md       每段的验收细节与常见失败
  triza_brand.py    品牌层：页脚来源标识 + 回跳链接 + 分享卡片（PNG/SVG）
  examples/
    build_brand_demo.py   生成三页示例课件与分享卡片（可复现效果）
    verify_branding.py    机器校验：每页一个页脚、链接可点、幂等、卡片尺寸
```

产物在 `out/brand-demo/`：`demo-deck.pptx`、`share-card.png`、`share-card.svg`、
`share-card.json`（含 deck 哈希与 URL），以及 PowerPoint 导出的 `slide-*.png`。

## 品牌层：为什么页脚很重要

讲义会被拷走、投屏、转发。**来源标识只有跟着文件走才算传播**，写在课程介绍页里的不算。
`triza_brand.py` 做两件事，且都遵守"可删、可复核"：

1. **页脚**：`TRIZa · 讲义 · 可复现的讲义产物 → https://triza.cn/app/import#src=lecture&deck=<哈希>&m=deck`。
   8pt、距底 0.34in，不压正文；链接是真实超链接；重复执行按形状名先删后写（幂等）。
2. **分享卡片**：1200×630 PNG + 同源 SVG，带标题、副标题、三个产物标签、URL 与 deck 哈希。
   没有 `qrcode` 库就**不画二维码**，只给文本链接——不造假码是硬约束。

```bash
python plugins/triza-lecture/triza_brand.py stamp out/课件.pptx --origin 讲义
python plugins/triza-lecture/triza_brand.py card --out-dir out/card \
  --title "把功能图讲成一句话" --subtitle "TRIZ 功能分析 60 分钟" --deck-id <id>
python plugins/triza-lecture/examples/verify_branding.py   # 输出 JSON 验收
```

注意：`stamp` 会重写 pptx，脚本要**从干净副本起步**（同 `pptx-shape-diagrams` 的幂等提醒）；
目标文件被 PowerPoint 打开时写不进去，先关文件或写到临时路径。

相关技能在 `skills/`：

- `lecture-film-review` —— 七段结构审查
- `pptx-shape-diagrams` —— 原生形状画图 + 配音同步动画

## 安装与版本

版本见包根目录 VERSION。解压后运行 install.cmd，其他系统运行 sh install.sh。在 Codex 项目根目录调用安装包的 install.cmd --codex，会把技能放入本项目 .agents/skills。
