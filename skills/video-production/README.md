# 视频生产

[返回技能库](../../README.md) · [查看安装脚本](install.py)

从已有的材料开始。只有选题时先写脚本，已有录音时可直接转写，已经剪完时可单独检查字幕。

| 制作环节 | 技能与来源 | 交付内容 |
| --- | --- | --- |
| 写稿 | [`video-script-zh`](video-script-zh/SKILL.md) · 本库 | 可朗读的中文稿、预估时长、画面提示和待核信息 |
| 分镜 | [`video-storyboard`](video-storyboard/SKILL.md) · 本库 | 带时间码的分镜、景别、机位、动作衔接和逐镜生成提示词 |
| 录制配音 | [`speech`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/speech) · OpenAI | 从台词生成旁白或批量语音文件 |
| 整理原声 | [`transcribe`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/transcribe) · OpenAI | 音频转文字，可按需要区分说话人 |
| 视频制作 | [`remotion-best-practices`](https://github.com/remotion-dev/skills/tree/2d814248b8204fd4ee081ec67a8d334f020a3b88/skills/remotion-best-practices) · Remotion | 用 React 组织时间线、实现动效和字幕、渲染成片 |
| 字幕审校 | [`video-subtitle-qc`](video-subtitle-qc/SKILL.md) · 本库 | 离线筛查 SRT 时间码、重叠、行长与读速，按需另存修订稿 |

## 按需要安装

在仓库根目录，用 Python 3.10 或更新版本选择下列一种方式。Windows 上也可以用 `py` 代替 `python`。

| 需求 | 命令 |
| --- | --- |
| 只查看计划 | `python skills/video-production/install.py --dry-run` |
| 离线安装三个中文技能 | `python skills/video-production/install.py --local-only` |
| 安装本分类全部六个技能 | `python skills/video-production/install.py` |

默认写入 `$CODEX_HOME/skills`，未设置时使用 `~/.codex/skills`。已有同名目录会跳过。如果外部下载中断，恢复网络后可再次运行。想单独装某个库内技能，可以把对应目录链接发给 Codex，例如请它从 [video-storyboard](https://github.com/NobleY1025/skills-hub/tree/main/skills/video-production/video-storyboard) 安装分镜技能。

## 使用前了解

- 脚本和分镜可直接用文字材料工作。字幕检查脚本只依赖 Python 标准库，读取 UTF-8 编码的 SRT，检查过程不修改原件。
- `speech` 和 `transcribe` 的实际服务调用需要 Python 的 `openai` 包和本地环境变量 `OPENAI_API_KEY`，会向 OpenAI 提交相应文本或音频，可能产生费用。密钥请留在本机。安装过程不会调用这些服务。
- Remotion 渲染需要 Node.js 和项目依赖，具体版本跟随视频项目。技能本身提供制作流程和参考资料。安装器保留上游 4.0.551 的版本信息，将其放入 `metadata.version` 以兼容 Codex 校验器。

## 试一段 15 秒的片头

> 用 $video-storyboard 设计一个 15 秒的竖屏开场，镜头从咖啡豆切到水流，再落到桌面上的成品。用 $remotion-best-practices 给每段加一句不超过 8 个字的标题。没有实拍素材的镜头先用标注时长的占位画面，导出预览前核对片长。
