# 视频生产

[返回技能库](../../README.md) · [查看安装脚本](install.py)

共 **11 个技能**。只有选题时先写脚本和分镜，录好了口播就从粗剪开始。需要同一版式反复出片时，先做一个 Remotion 模板。

## 文章中的六项

按[赛博阿浩的微信文章](https://mp.weixin.qq.com/s/9JV-sdqVA5t2QeoDBJME4A)排列。点击技能名可以查看选定版本的源码。Remotion 同时属于原有目录，只计一次。

| 文章名称 | Codex 技能 | 适合的任务 | 使用条件 |
| --- | --- | --- | --- |
| HyperFrames | [`hyperframes`](https://github.com/heygen-com/hyperframes/tree/d4248ebb82aca870c6b205ec47e21f371e0969e8/skills/hyperframes) | 把 HTML 动效、图表或标题渲染为视频 | Node.js、HyperFrames CLI、浏览器及 FFmpeg |
| Video Use | [`video-use`](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552) | 对实拍素材分段、粗剪、调音、叠加字幕 | Python 环境和 FFmpeg、FFprobe。使用在线转写时需要 ElevenLabs |
| Remotion | [`remotion-best-practices`](https://github.com/remotion-dev/skills/tree/2d814248b8204fd4ee081ec67a8d334f020a3b88/skills/remotion-best-practices) | 用 React 模板和不同数据批量渲染 | Node.js 和项目依赖 |
| GenMedia | [`muapi-media-generation`](https://github.com/SamurAIGPT/Generative-Media-Skills/tree/66b55e2a27ee554667ec255782922bae72882cc8/core/media) | 生成封面、空镜、音乐和音效 | Bash、Python、curl、jq 和 `MUAPI_KEY` |
| Video Cut | [`yh-chatcut-edit`](https://github.com/yihui-dev/yh-chatcut-skills/tree/8dc9ce611484e93e736594dade4fd5e7b635249f/skills/yh-chatcut-edit) | 剪去中文口播中的重复与卡顿，按语义安排补充画面 | 另需连接 [ChatCut](https://github.com/ChatCut-Inc/agent-plugin) 和可编辑项目 |
| Seedance 2 | [`seedance-video`](https://github.com/tuihou123321/seedance-video-skill/tree/7e8c711b9883d99f9e9d39e72cb4e2b72670c74d) | 从提示词、首尾帧或参考素材生成短片 | Python、火山方舟模型访问权限和 `ARK_API_KEY` |

**选用版本的依据**

- HyperFrames 取主技能。Remotion 的引擎与技能分开维护，安装 [Remotion 官方技能库](https://github.com/remotion-dev/skills)的综合入口。
- GenMedia 的配图展示了多个工作台。根据文末列出的仓库名，选用 [Generative-Media-Skills](https://github.com/SamurAIGPT/Generative-Media-Skills) 中覆盖图片、视频和音频的核心技能。
- Video Cut 采用原文截图上标出的 `yh-chatcut-edit`。它是基于 ChatCut 的口播工作流，安装它不会自动绑定账号。
- 文章没有标明 Seedance-Video-Skill 的仓库作者。本库选用 [tuihou123321 的同名社区版本](https://github.com/tuihou123321/seedance-video-skill)，可通过火山方舟调用 Seedance 2.0。需要逐镜规划时搭配 `video-storyboard`。

## 其他五项

| 制作环节 | 技能与来源 | 交付内容 |
| --- | --- | --- |
| 写稿 | [`video-script-zh`](video-script-zh/SKILL.md) · 本库 | 可朗读的中文稿、预估时长、画面提示和待核信息 |
| 分镜 | [`video-storyboard`](video-storyboard/SKILL.md) · 本库 | 带时间码的分镜、景别、机位、动作衔接和逐镜生成提示词 |
| 录制配音 | [`speech`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/speech) · OpenAI | 从台词生成旁白或批量语音文件 |
| 整理原声 | [`transcribe`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/transcribe) · OpenAI | 音频转文字，可按需要区分说话人 |
| 字幕审校 | [`video-subtitle-qc`](video-subtitle-qc/SKILL.md) · 本库 | 离线筛查 SRT 时间码、重叠、行长与读速，按需另存修订稿 |

## 按需要安装

在仓库根目录运行，需要 Python 3.10 或更新版本。下载外部技能还要联网并安装 Git 和 Codex 的 `skill-installer`。

| 需求 | 命令 |
| --- | --- |
| 预览本次新增项 | `python skills/video-production/install.py --article-only --dry-run` |
| 只装文章中的六项 | `python skills/video-production/install.py --article-only` |
| 离线安装本库的三个中文技能 | `python skills/video-production/install.py --local-only` |
| 安装全部 11 项 | `python skills/video-production/install.py` |

默认写入 `$CODEX_HOME/skills`，未设置时使用 `~/.codex/skills`。同名目录跳过，不覆盖本地改动。可用 `--dest` 指定临时目录进行试装。脚本只安装技能，项目依赖与第三方工具需另行准备。

## 使用前了解

- 按任务选择服务。Video Use 的 Scribe 转写会把音频发往 ElevenLabs，需配置 `ELEVENLABS_API_KEY`。GenMedia 可以上传本地素材，Seedance 会向火山方舟提交提示词与参考素材。第三方服务可能收费，请确认素材和费用后再调用。密钥只保存在本地。
- OpenAI 的 `speech` 和 `transcribe` 需要 Python 的 `openai` 包及 `OPENAI_API_KEY`。本地字幕审校只需要 Python 标准库，支持 UTF-8 编码的 SRT。
- 安装器对固定版本做了兼容处理。HyperFrames 使用 Git 稀疏检出，跳过可选的用量查询提示。Video Use 调整了 Windows 字幕路径和密钥提示。GenMedia 配齐模型索引、修正默认视频模型名称，改从环境变量读取密钥。Remotion 和 GenMedia 的版本号保存在 `metadata.version` 中。

## 可以直接试的任务

> 用 $video-storyboard 把雨天咖啡店的创意拆成三个镜头，总长 15 秒。再用 $seedance-video 生成请求预览，只做 dry-run，不提交任务。

> 用 $video-use 根据我给的字幕和时间点剪出 30 秒预览，保留原文件，素材全程留在本机。再用 $video-subtitle-qc 检查字幕时间轴。

> 用 $remotion-best-practices 将这份周报做成竖屏视频模板，先用第一行数据预览，再检查最长的标题有没有被截断。
