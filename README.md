# TRIZa 讲义仓

本仓是**白名单仓**：默认忽略一切，只跟踪两类内容。

## 发布什么、不发布什么

| 类别 | 是否入库 | 路径 |
| --- | --- | --- |
| 最终演播版课件 | ✅ | `playablePPT/*.pptx` |
| 可复用的技能与插件骨架 | ✅ | `skills/`、`plugins/` |
| 课件源码、生成脚本 | ❌ | 留在本地工作盘 |
| 讲稿、导演指令、课程设计 | ❌ | 留在本地工作盘 |
| 录音、音频、训练包、PDF 文献 | ❌ | 留在本地工作盘 |

**为什么这样切。** 技能与插件是**给用户用的方法**，可以公开；讲稿与课程设计是**课程内容本身**，
以及作者的讲课风格，不对外发布。演播版是对外交付物，单独放行。

判断标准：这份东西是"教别人怎么做课"，还是"这门课具体怎么讲"？前者入库，后者不入库。

## 目录

| 路径 | 内容 |
| --- | --- |
| `playablePPT/*.pptx` | 最终演播版课件 |
| `skills/lecture-film-review/` | 七段结构审课清单（方法论，无课程实例） |
| `skills/pptx-shape-diagrams/` | 原生形状画图 + 配音同步动画 |
| `plugins/triza-lecture/` | 讲义生产线骨架：设计→讲稿→排版→配音→合成 |
| `.gitignore` | 白名单规则 |
| `LICENSE` | MIT |

## 怎么加一份演播版

```powershell
# 1. 自己把最终演播版拖进 playablePPT/
git add playablePPT/xxx_演播版.pptx
git commit -m "feat: 新增第 N 次课演播版"
git push
```

## 版本与安装

**0.3.1** 改进了面向初学者的讲法。碰到听众说“每个字都认识，连起来没听懂”，从他第一次跟丢的地方往前查。新版给出如何补一步推理、怎样把术语讲成能想象的动作，以及怎样用第一次看投影的反馈改稿。见 [讲稿润色](skills/lecture-humanizer/SKILL.md) 和 [听众理解](skills/lecture-understanding/SKILL.md)。

**0.3.0** 提供七项技能。以 `lecture-understanding` 开始，在动笔前为传输、语义、效果分别设目标，将目标落实在图示、讲稿与独立迁移题，并在修订时复测。0.2.4 的审课、讲稿同步、演播和视频技能继续可用。

领取 ZIP 后，在目标课程项目的会话中按 [五种宿主的安装与试用](INSTALL.md) 操作。项目级安装支持 Windows CMD、PowerShell 和 POSIX shell；教学目标与讲稿设计可直接读取 Markdown 使用。

## 一个提醒

`skills/lecture-film-review` 的结构取自夏晋宇《好课像大片：一门课，一个亿》的公开章目
（电子工业出版社，2024，ISBN 9787121478130）。**本仓没有该书正文**，
技能文件里的文献对照是独立整理的，不是该书的引用。引用前请自行核对。

## 许可

MIT，见 `LICENSE`。技能与插件骨架同样 MIT；`playablePPT/` 下的课件内容版权归作者。

### 配音工具

安装技能不需要 Python。使用 Python 命令时准备 Python 3.9+、python-pptx、lxml 和 Pillow。演播先用 apply_polyphone.py 区分台词和演出指令，再将台词交给可用的语音引擎。插件不自带声音模型。

### 成片离线识音

使用包含 sherpa-onnx、numpy 和 FFmpeg（或 imageio-ffmpeg）的 Python，运行 `plugins/triza-lecture/review_audio.py`。传入成片路径、`--start` 和 `--duration` 可获得片段的中文转写、估计词时与低能量间隔。用 `--model-dir` 指向本机的 SenseVoice 模型目录。安装包只分发工具和技能，具体模型、来源和检查方法见 `skills/lecture-notes-directives/SKILL.md`。
