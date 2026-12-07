# 安装与试用 triza-lecture 0.4.0

## 有本地项目的 Agent

把通用 ZIP 解压到技能目录以外。从解压包运行一条命令，并传入 Agent 正在工作的项目路径。下例使用 Codex，把 `--codex` 换成表中的参数即可。

```bat
"C:\下载\triza-lecture\install.cmd" --codex "D:\我的项目"
```

```sh
sh "/path/to/triza-lecture/install.sh" --codex "/path/to/project"
```

Windows 第一条在 CMD 中执行，无需 PowerShell。使用 PowerShell 时在路径前加 `& `，或用原有的 `install.ps1`。macOS、Linux、WSL、Git Bash 可用第二条。

| Agent | 参数 | 项目内技能目录 |
| --- | --- | --- |
| Codex | `--codex` | `.agents/skills` |
| TRIZa | `--triza` 或 `--dsh` | `.dsh/skills` |
| Cursor | `--cursor` | `.cursor/skills` |
| WorkBuddy | `--workbuddy` | `.codebuddy/skills` |
| Antigravity | `--antigravity` | `.agents/skills` |
| 扫描 `.agents/skills` 的其他 Agent | `--agent-skills` | `.agents/skills` |

项目路径省略时取当前目录。扫描别的位置时，可直接传技能目录的绝对路径作为唯一参数。无参数时沿用 `TRIZA_SKILLS_DIR` 或当前目录的 `.dsh/skills`。项目安装包含八项技能和旁边 `plugins/triza-lecture` 下的课程工具。重装会更新发行包内的同名文件，有自定义内容时先保留一份。安装器只写显式项目或技能目录，无需改宿主的 `node_modules`。

装完回到**同一个项目**，让 Agent 使用 `triza-plain-language`，并报告它实际读到的 `SKILL.md` 路径和版本。这个名字不同于旧版的全局 `lecture-humanizer`，可以直接确认调用到了新技能。若会话的技能列表还未刷新，重新打开项目会话，也可在当前会话直接指定安装器打印的入口文件。

## 通过插件界面和平台导入

- **Codex 桌面插件。** 压缩包里的 `codex-marketplace/` 可以作为本地插件来源。CLI 中用 `codex plugin marketplace add "<解压目录>/codex-marketplace"` 添加。重启桌面，进入 Plugins，选择「TRIZa 本地插件」，安装「TRIZa 通俗讲解」。这个入口只包含独立的文稿技能。需要完整课程工具时用上面的项目安装。[OpenAI 本地插件来源](https://developers.openai.com/plugins/build/plugins)
- **WorkBuddy 的本地技能导入。** 选择 `adapters/triza-plain-language-skill.zip` 导入单项技能。需要全部八项时使用项目安装。[WorkBuddy 技能文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
- **豆包开放平台。** 统一插件包入口使用 `adapters/doubao-triza-plain-language.zip`，内含插件清单、图标和自包含的文稿技能。如果平台明确要求 ZIP 根目录为 `SKILL.md` 的单项技能，则用 `adapters/triza-plain-language-skill.zip`。需要开发者账号、相应权限和平台审核，解压通用包本身不会安装进豆包。发行包提供上传产物，账号内的上传和审批由有权限的发布者完成。[豆包插件包结构](https://open.doubao.com/document/plugin-docs-center/getting-started/what-is-plugin) · [豆包技能接入](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide)
- **普通豆包聊天或只能读消息的其他 Agent。** 把 `USE-IN-CHAT.md` 的内容贴进当前聊天，再发原稿。能保存自定义助手指令时也可放进指令栏。使用一份自包含的文字说明，不需要 shell 或文件系统权限。

## 安装后试一句

> 用 triza-plain-language 改给第一次接触项目的同事看：「数据仅覆盖试点的 35 张工单，平均耗时预计下降约 10%。」给我一句能直接用的正文。

核对改稿还写着「试点」「35 张」「预计」「约 10%」。如果写成已经下降，或写成全公司都下降，就是把推测当成了结果。

项目技能目录参考：[Codex](https://developers.openai.com/codex/skills) · [Cursor](https://prod.cursor.com/changelog/2-4) · [WorkBuddy 项目配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [Antigravity](https://antigravity.google/docs/skills/)。
