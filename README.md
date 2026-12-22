# Skills Hub · Codex 技能库

按用途整理可安装的技能。点击分类查看每个技能的用途、来源、安装方法和示例。

| 分类 | 已收录 | 能完成的工作 |
| --- | ---: | --- |
| [视频生产](skills/video-production/) | 11 | 中文脚本、分镜、实拍剪辑、动效、批量渲染、生成式素材、配音转写与字幕审校 |

## 从一个视频任务开始

已安装后，可以直接告诉 Codex 想做什么，也可以用 `$技能名` 指定某个环节。

> 用 $video-script-zh 写一个 30 秒手冲咖啡教程，给刚买滤杯的人看。保留 5 秒听水声。再用 $video-storyboard 拆成可以用手机拍的竖屏分镜。

> 用 $video-subtitle-qc 检查这份 SRT，列出字幕重叠和来不及读完的位置，先保留原文。

## 安装

下载或克隆本仓库，在仓库根目录运行以下命令。需要 Python 3.10 或更新版本，完整安装还需 Git、Codex 自带的 `skill-installer` 和网络连接。

```sh
python skills/video-production/install.py
```

只安装[文章提到的六项](skills/video-production/README.md#文章中的六项)时，加 `--article-only`。只装本库三个中文技能时，加 `--local-only` 即可离线安装。加 `--dry-run` 可以先看计划。安装器跳过已有同名目录，不覆盖本地改动。配音、转写和渲染的运行条件见[视频生产说明](skills/video-production/README.md)。

## 目录约定

每个分类放在 `skills/<分类>/` 下。库内技能用独立文件夹保存，入口是 `SKILL.md`。外部技能记录上游地址和固定提交版本，安装时从原仓库获取。新增分类时在本页目录补一行，现有分类路径保持不变。
