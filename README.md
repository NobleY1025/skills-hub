# Skills Hub · Codex 技能库

本库收录 **8 个分类、39 个技能**。点击分类查看每个技能的用途、来源、安装方法和示例。

| 分类 | 已收录 | 能完成的工作 |
| --- | ---: | --- |
| [个人定制类](skills/personal-custom/) | 3 | 评估商务决策、制作项目汇报 PPT、核查 A 股与基金行情和风险 |
| [视频生产](skills/video-production/) | 11 | 中文脚本、分镜、实拍剪辑、动效、批量渲染、生成式素材、配音转写与字幕审校 |
| [PPT 制作](skills/ppt/) | 4 | 原生模板套版、图片版演示文稿、截图还原、可编辑 PPTX |
| [模拟类](skills/simulation/) | 1 | 用女娲从公开资料中提炼人物的思考方式，生成可复用的人物视角技能 |
| [商业思维类](skills/business-thinking/) | 6 | 商业诊断、决策复盘、对标、模式画布、战略审查与竞争分析 |
| [商务业务类](skills/business-development/) | 7 | 开发客户、识别决策人、准备销售材料、设计合作、审核报价、谈判与推进签约 |
| [企业管理类](skills/enterprise-management/) | 4 | 公司战略、资金规划、运营流程与团队管理 |
| [工作效率类](skills/work-efficiency/) | 3 | 会议纪要、风险预判、项目排期与资源管理 |

## 从一个任务开始

安装后，可以直接告诉 Codex 想做什么，也可以用 `$技能名` 指定某个环节。

> 用 $business-project-ppt 把本周台账和会议纪要做成项目例会 PPT。正文讲进度偏差和需要拍板的事项，附录保留责任人、期限和验收标准。

> 用 $gorden-image-ppt-gen 做两页项目进展样稿，采用蓝白汇报风格。第一页展示进度，第二页画流程。先给我看样稿。

> 用 $video-script-zh 写一个 30 秒手冲咖啡教程，给刚买滤杯的人看。保留 5 秒听水声。再用 $video-storyboard 拆成可以用手机拍的竖屏分镜。

> 用 $video-subtitle-qc 检查这份 SRT，列出字幕重叠和来不及读完的位置，先保留原文。

> 用 $huashu-nuwa 做一个费曼视角的技能，重点研究他如何发现自己没弄懂的地方。先给我看资料来源。

> 用 $business-decision-assistant 看看这个项目能不能做。把报价和付款计划分开算，告诉我哪些条件要先谈妥。内部底价和给客户的回复分开写。

综合问题可从[商务决策助手](skills/personal-custom/business-decision-assistant/SKILL.md)开始。它会按问题选择已安装的专项技能。只想做某个环节时，也可以直接说“整理这份会议纪要”或“帮我准备明天的价格谈判”。

## 安装

下载或克隆本仓库，在仓库根目录按分类选择命令。需要 Python 3.10 或更新版本，外部技能还需联网和 Codex 自带的 `skill-installer`。完整安装视频分类另需 Git。

### 个人定制类

```sh
python3 skills/personal-custom/install.py
```

可离线安装[商务决策助手](skills/personal-custom/business-decision-assistant/SKILL.md)、[商务项目管理 PPT](skills/personal-custom/business-project-ppt/SKILL.md)和 [A 股与基金助手](skills/personal-custom/cn-stock-fund-brief/SKILL.md)。只安装其中一项时，在命令末尾加 `--only` 和调用名，例如 `--only cn-stock-fund-brief` 或 `--only business-project-ppt`。已有同名目录会跳过。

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

### 商务与工作

商务与工作四类共 20 项专项技能。全量安装也包含个人定制类的 3 项技能，合计 23 项。以下命令依次用于预览、全量安装和按名称选装。各分类也可以单独运行自己的 `install.py`。

```sh
python3 skills/install_work.py --dry-run
python3 skills/install_work.py
python3 skills/install_work.py --only business-decision-assistant deal-desk negotiation
```

- 默认装到 `$CODEX_HOME/skills`，未设置时用 `~/.codex/skills`。用 `--dest 目录` 可另选位置。
- [来源与版本清单](skills/work-skills.json)记录每项的路径、原作者、固定提交和校验值。安装器按来源分批获取，核对文件与许可证后在本机生成中文入口。已有中文入口的三项 dbskill 保留原文件，使用范围见[上游条款](https://github.com/dontbesilent2025/dbskill/blob/d102fa09dabe5cb7f547c8bf7918c6d6e727cd12/LICENSE)。
- 其余专项技能保留上游核心方法、英文参考资料及配套脚本，补充中文说明和调用示例。[成交推进计划](skills/business-development/close-plan-codex.md)可直接使用会议记录，无需预先连接 CRM。安装不会改动工作规则，也不会接通外部业务系统。
- 用虚构数据试跑[报价与垫资测算](skills/personal-custom/business-decision-assistant/references/project-math.md)或[项目资源分析](skills/work-efficiency/senior-pm-input.md)。示例数字、行业默认值和审批建议都需要按实际业务核实。

各分类都支持 `--dry-run` 预览安装计划，默认跳过已有同名目录。

## 目录约定

每个分类放在 `skills/<分类>/` 下。库内技能用独立文件夹保存，入口是 `SKILL.md`。外部技能记录上游地址和固定提交版本，安装时从原仓库获取。针对个人工作流程和判断标准专门设计的技能统一放在 [个人定制类](skills/personal-custom/)。其他分类可以链接到它们，每项只计一次。
