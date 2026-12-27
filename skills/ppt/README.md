# PPT 制作

[返回技能库](../../README.md) · [安装脚本](install.py) · [微信原文](https://mp.weixin.qq.com/s/YfqdUgpfx4Fi7Nv-LqadYg)

项目例会和商务汇报可用个人定制类的[商务项目管理 PPT](../personal-custom/business-project-ppt/SKILL.md)。该技能采用黑白灰与深红点缀，未经明确允许不添加图片。它由[个人定制类安装脚本](../personal-custom/README.md#安装)单独安装。

[原文链接指向的模板技能](https://github.com/GordenSun/GordenPPTSkill/tree/7d4a61cbd8363b92e4a30784f8ca460a0a2b0a33)与[正文介绍的三个图片工作流技能](https://github.com/GordenSun/GordenSuperPPTSkills/tree/8c05583dab8334182b71738e8dfbbec5c56a1951)由 Gorden Sun 分别维护。两者可以独立使用。

> **模板使用范围**　原生模板包附带的 21 套模板和预览图限个人学习、研究及非商业教学讨论。作者明确禁止未经授权的商业使用，包括营利企业内部汇报。工作场景可使用自己有权使用的模板。详见[模板声明](https://github.com/GordenSun/GordenPPTSkill/blob/7d4a61cbd8363b92e4a30784f8ca460a0a2b0a33/NOTICE.md)。
>
> **图片工作流署名**　[三个图片技能的作者说明](https://github.com/GordenSun/GordenSuperPPTSkills/tree/8c05583dab8334182b71738e8dfbbec5c56a1951#致谢与版权)允许商用，要求注明 GitHub 来源或署名 @Gorden Sun。另请核对输入素材的使用权。

## 选择技能

| 想做什么 | 上游名称 | Codex 调用名 |
| --- | --- | --- |
| 用自己的 PPTX 或内置模板，保留版式修改文字 | [GordenPPTSkill](https://github.com/GordenSun/GordenPPTSkill/tree/7d4a61cbd8363b92e4a30784f8ca460a0a2b0a33) | `$gorden-ppt-skill` |
| 生成整页图片，先确认两三页设计风格 | [GordenImagePPTGen](https://github.com/GordenSun/GordenSuperPPTSkills/tree/8c05583dab8334182b71738e8dfbbec5c56a1951/GordenImagePPTGen) | `$gorden-image-ppt-gen` |
| 将幻灯片截图还原为可编辑文字和可移动图层 | [GordenImage2PPTX](https://github.com/GordenSun/GordenSuperPPTSkills/tree/8c05583dab8334182b71738e8dfbbec5c56a1951/GordenImage2PPTX) | `$gorden-image-to-pptx` |
| 先生成图片版，再合成可编辑版 | [GordenSuperPPTSkill](https://github.com/GordenSun/GordenSuperPPTSkills/tree/8c05583dab8334182b71738e8dfbbec5c56a1951/GordenSuperPPTSkill) | `$gorden-super-ppt-skill` |

图片版每页是一张完整的图。还原后，文字可以在 PowerPoint 里修改，框架和图标通常保留为图片。需要可编辑数据系列的图表时，请明确要求使用原生图表并提供数据。

## 安装

在仓库根目录使用 Python 3.10 或更新版本运行。下载需要网络和 Codex 自带的 `skill-installer`。

| 选择 | 命令 |
| --- | --- |
| 预览安装计划 | `python skills/ppt/install.py --dry-run` |
| 全部四项 | `python skills/ppt/install.py` |
| 只装图片工作流三项 | `python skills/ppt/install.py --suite-only` |
| 只装原生模板技能 | `python skills/ppt/install.py --native-only` |

安装器从作者仓库的固定提交下载，目标目录为 `$CODEX_HOME/skills`，未设置时使用 `~/.codex/skills`。已有同名目录会跳过，可用 `--dest` 指定试装目录。三个图片技能使用小写目录名并同步更新跨目录引用。原生模板技能改为按需更新，避免每次使用时自动覆盖已校验版本。

生成文件需要 `python-pptx>=1.0`、Pillow 和 NumPy。图片工作流还依赖 Codex 的生图和视觉能力，会消耗相应额度。原生模板包中的可选预览脚本另需 LibreOffice 和 Poppler。安装器只安装技能，不写入系统环境变量。

## 可以直接复制的请求

**先试两页风格**

> 用 $gorden-image-ppt-gen，根据我发的材料做两页蓝白汇报样稿。第一页对比三个关键指标，第二页画流程。缺失数字标为待补，不编造。

**还原截图**

> 用 $gorden-image-to-pptx，把我上传的截图还原成 PPTX。标题、正文、数值做成独立文本框，框架按模块拆开，标出无法辨认的数字。

**生成两种版本**

> 用 $gorden-super-ppt-skill，按这份提纲制作图片版和可编辑版。先做一页样张，我确认风格后再扩展到全套。

**使用自有模板**

> 用 $gorden-ppt-skill，套用我提供的 PPTX 模板，将季度总结填入对应页面。保留页眉、字号和配色，检查溢出后另存为新文件。
