# 把 triza-lecture 装进当前项目

把 ZIP 交给能读本地文件、能运行命令的项目会话，然后贴下面这段话。也可以先自己解压，再把解压路径告诉它。

> 请把附件中的 triza-lecture 装到本次对话正在工作的项目。解压到项目技能目录以外，从解压包调用安装器，按你所在的宿主选下表的参数，并显式传入当前项目的绝对路径。安装后读取该目录旁 plugins/triza-lecture/VERSION 和技能目录下 lecture-understanding/SKILL.md，报出实读版本和入口。随后用“续借申请已收到，能否告诉读者已延期”演示传输、语义、效果三层目标，给一道不泄露答案的迁移题。若这次聊天尚未刷新自动发现，直接按已安装的技能文档完成这次示范。

| 宿主 | 参数 | 当前项目内的技能目录 |
| --- | --- | --- |
| Codex | `--codex` | `.agents/skills` |
| Cursor | `--cursor` | `.cursor/skills` |
| WorkBuddy | `--workbuddy` | `.codebuddy/skills` |
| Antigravity | `--antigravity` | `.agents/skills` |
| TRIZa | `--triza` 或 `--dsh` | `.dsh/skills` |

Windows 示例（CMD 调用，不依赖 PowerShell）：

```bat
"C:\下载\triza-lecture\install.cmd" --cursor "D:\我的课程"
```

macOS、Linux、WSL 或 Git Bash：

```sh
sh "/path/to/triza-lecture/install.sh" --codex "/path/to/course"
```

第二个参数省略时使用执行命令的当前目录。在 PowerShell 中用 `& "C:\下载\triza-lecture\install.cmd" --codex "D:\我的课程"`。已有位置不同的旧宿主仍可用技能目录的绝对路径作唯一参数，例如 `install.cmd "D:\课程\.workbuddy\skills"`。默认无参数沿用 TRIZa 的 `.dsh/skills` 或 `TRIZA_SKILLS_DIR`。升级会更新目标中同名技能的发行文件；本地修改过同名技能时应先保留自己的改动。

### 安装后试用

安装器打印实际技能目录和入口。进入同一个项目，让会话定位七份技能的 `SKILL.md` 以及兄弟目录 `plugins/triza-lecture/plugin.json`，再按目标卡试做一题。技能列表刷新取决于宿主；重新打开同一项目的会话可再次检查自动发现。只能读附件的聊天可以先读 ZIP 内的目标卡，项目持久安装需要有本地文件访问和执行能力的会话。

设计、评审和写 notes 可直接使用 Markdown。将 notes 回写本地 PPTX 需 Python 与 python-pptx。视频渲染、识音和语音合成各有运行环境，随包只提供相关技能与工具，不含模型。包内保留第三方技能的许可证。文件清单及散列见 `SHA256SUMS`。

项目目录参考：[WorkBuddy 项目配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [Antigravity Skills](https://antigravity.google/docs/skills/) · [Cursor Skills](https://cursor.com/docs/skills) · [Codex Skills](https://developers.openai.com/codex/skills)。
