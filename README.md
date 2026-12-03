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

0.2.4 增加借自韦弗通信三层的课堂验收。审课时分别检查学员能否找到信息、能否解释关键区别、能否在新案例中独立完成任务。逐页讲稿可直接写入对应的问题、作答停顿和答案揭示。

当前版本见 `VERSION`（`plugin.json` 同步记录）。这不是「方法骨架」，是**可安装的技能插件包**。

三通道一键安装（任选其一，都不需要反复实验）：

```bash
# macOS / Linux / WSL / Git Bash
bash install.sh
# 或指定目标目录
bash install.sh /path/to/agent/skills
```

```bat
REM Windows cmd / 双击运行（不依赖 PowerShell）
install.cmd
REM 或指定目标目录
install.cmd D:\path\to\agent\skills
```

```powershell
# PowerShell（可选）
powershell -ExecutionPolicy Bypass -File install.ps1
```

默认装到 `当前目录/.dsh/skills`，也可用环境变量 `TRIZA_SKILLS_DIR` 指定。
安装后可用五个技能，包括 `lecture-film-review`、`lecture-humanizer`、`lecture-notes-directives`、`pptx-shape-diagrams` 和 `hyperframes`。
`plugins/triza-lecture/` 提供讲稿同步 `sync_notes.py`、配音节奏调整 `pace_narration.py` 和成片离线识音 `review_audio.py` 等脚本。

## 一个提醒

`skills/lecture-film-review` 的结构取自夏晋宇《好课像大片：一门课，一个亿》的公开章目
（电子工业出版社，2024，ISBN 9787121478130）。**本仓没有该书正文**，
技能文件里的文献对照是独立整理的，不是该书的引用。引用前请自行核对。

## 许可

MIT，见 `LICENSE`。技能与插件骨架同样 MIT；`playablePPT/` 下的课件内容版权归作者。

### Codex 项目与配音入口（0.2.2）

在要做课的工作目录运行解压目录中的 `install.cmd --codex`（Linux、macOS 可运行 `sh /路径/install.sh --codex`）。五个技能进入当前项目的 .agents/skills，命令脚本、VERSION 和 plugin.json 进入 .agents/plugins/triza-lecture。默认 .dsh 和显式 skills 路径继续可用。Windows 的 CMD 版只使用系统命令。自动发现取决于宿主的技能目录刷新；当前聊天可直接读取相应的 SKILL.md 并运行安装后的脚本。

安装技能不需要 Python。使用 Python 命令时准备 Python 3.9+、python-pptx、lxml 和 Pillow。演播先用 apply_polyphone.py 区分台词和演出指令，再将台词交给可用的语音引擎。插件不自带声音模型。

### 成片离线识音

使用包含 sherpa-onnx、numpy 和 FFmpeg（或 imageio-ffmpeg）的 Python，运行 `plugins/triza-lecture/review_audio.py`。传入成片路径、`--start` 和 `--duration` 可获得片段的中文转写、估计词时与低能量间隔。用 `--model-dir` 指向本机的 SenseVoice 模型目录。安装包只分发工具和技能，具体模型、来源和检查方法见 `skills/lecture-notes-directives/SKILL.md`。
