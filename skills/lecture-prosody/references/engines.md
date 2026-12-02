# 语音技能与引擎

| 技能或组件 | 对讲课的用法 |
| --- | --- |
| [OpenAI Speech Generation Skill](https://github.com/openai/skills/blob/main/skills/.curated/speech/SKILL.md) | 短样和彩排，借鉴固定参数与可重跑文件。其默认内置声线可作试读。 |
| [ElevenLabs Text-to-Speech Skill](https://github.com/elevenlabs/skills/blob/main/text-to-speech/SKILL.md) | 借鉴跨段上下文与模型级参数选择。不同模型对速度、风格和 SSML 的支持不同。 |
| [Narrator Skill](https://github.com/openai/plugins/blob/main/plugins/higgsfield/skills/narrator/SKILL.md) | 借鉴固定视频窗的分段、实测、重试与音轨一致性。该技能的用途排除克隆。 |
| [Azure Speech SSML](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice) | 在引擎明确支持时控制停顿与韵律，可作课程对照原型。 |
| [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) / [CosyVoice](https://github.com/FunAudioLLM/CosyVoice) | 本地已有本人权重优先复用。比较新引擎时先做同稿、同音量短样，分别记录音色相似与讲课自然度。 |

第三方示例只做技术参考。选用外部声线或服务时按项目授权核对模型、发音词典和录音能否出本机。

