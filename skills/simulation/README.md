# 模拟类

[返回技能库](../../README.md) · [安装脚本](install.py)

## 女娲 · `$huashu-nuwa`

女娲从著作、访谈和决策记录中提炼一个人解决问题的方法，生成可重复使用的人物视角技能。模拟结果是基于资料的推断，引用本人原话时应核对出处。

| 作者 | 上游仓库 | 固定版本 | 许可 |
| --- | --- | --- | --- |
| 花叔 | [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | [v2.0.3 · c012a1a](https://github.com/alchaincyf/nuwa-skill/tree/c012a1adc62fe545d1d78119e75df0a96c12dd84) | [MIT](https://github.com/alchaincyf/nuwa-skill/blob/c012a1adc62fe545d1d78119e75df0a96c12dd84/LICENSE) |

## 安装

在仓库根目录运行以下命令，需要联网和 Codex 自带的 `skill-installer`。如果系统使用 `python3`，将命令中的 `python` 换成 `python3`。

```sh
python skills/simulation/install.py --dry-run
python skills/simulation/install.py
```

第一条命令只预览。第二条将女娲安装到 `$CODEX_HOME/skills/huashu-nuwa`，默认是 `~/.codex/skills/huashu-nuwa`。已有同名目录会跳过。可用 `--dest <目录>` 指定其他安装位置。

安装内容包括 `SKILL.md`、参考手册、辅助脚本和许可证。[上游示例](https://github.com/alchaincyf/nuwa-skill/tree/c012a1adc62fe545d1d78119e75df0a96c12dd84/examples)可单独查阅。只有从 YouTube 下载字幕时才需要 Bash 和 `yt-dlp`，本地 SRT 或 VTT 字幕可直接用配套 Python 脚本处理。

## 使用示例

**已选好人物**

> 用 $huashu-nuwa 做一个费曼视角的技能。重点研究他怎么判断自己是否真正理解了一个概念。用快速档，先列出一手资料和具体案例，把原话和推断分开。

**只有问题，还没选人物**

> 用 $huashu-nuwa 帮我选两位思维顾问。我经常同时开好几个项目，最后都做不完。请说明两人会怎么取舍，等我选定后再生成技能。
