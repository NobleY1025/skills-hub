# Skills Hub · Codex 技能库

按用途整理可安装的技能。点击分类查看每个技能的用途、来源、安装方法和示例。

| 分类 | 已收录 | 能完成的工作 |
| --- | ---: | --- |
| [视频生产](skills/video-production/) | 11 | 中文脚本、分镜、实拍剪辑、动效、批量渲染、生成式素材、配音转写与字幕审校 |
| [PPT 制作](skills/ppt/) | 4 | 原生模板套版、图片版演示文稿、截图还原、可编辑 PPTX |
| [模拟类](skills/simulation/) | 1 | 用女娲从公开资料中提炼人物的思考方式，生成可复用的人物视角技能 |

## 从一个任务开始

安装后，可以直接告诉 Codex 想做什么，也可以用 `$技能名` 指定某个环节。

> 用 $gorden-image-ppt-gen 做两页项目进展样稿，采用蓝白汇报风格。第一页展示进度，第二页画流程。先给我看样稿。

> 用 $video-script-zh 写一个 30 秒手冲咖啡教程，给刚买滤杯的人看。保留 5 秒听水声。再用 $video-storyboard 拆成可以用手机拍的竖屏分镜。

> 用 $video-subtitle-qc 检查这份 SRT，列出字幕重叠和来不及读完的位置，先保留原文。

> 用 $huashu-nuwa 做一个费曼视角的技能，重点研究他如何发现自己没弄懂的地方。先给我看资料来源。

## 安装

下载或克隆本仓库，在仓库根目录按分类选择命令。需要 Python 3.10 或更新版本，外部技能还需联网和 Codex 自带的 `skill-installer`。完整安装视频分类另需 Git。

### PPT 制作

```sh
python skills/ppt/install.py
```

加 `--suite-only` 只装图片工作流的三个技能，加 `--native-only` 只装原生模板技能。[使用示例与模板授权范围](skills/ppt/README.md)

### 视频生产

```sh
python skills/video-production/install.py
```

只安装[视频文章提到的六项](skills/video-production/README.md#文章中的六项)时，加 `--article-only`。只装本库三个中文技能时，加 `--local-only` 即可离线安装。配音、转写和渲染的运行条件见[视频生产说明](skills/video-production/README.md)。

### 模拟类

```sh
python skills/simulation/install.py
```

安装[女娲](skills/simulation/README.md)（`$huashu-nuwa`）。上游的人物示例可单独查阅，不会一并安装。

各分类都支持 `--dry-run` 预览安装计划，默认跳过已有同名目录。

## 目录约定

每个分类放在 `skills/<分类>/` 下。库内技能用独立文件夹保存，入口是 `SKILL.md`。外部技能记录上游地址和固定提交版本，安装时从原仓库获取。新增分类时在本页目录补一行，现有分类路径保持不变。
