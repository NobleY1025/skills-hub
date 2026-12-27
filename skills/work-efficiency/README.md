# 工作效率类

[返回技能库](../../README.md) · [安装脚本](install.py) · [外部技能作者、仓库与固定版本](../work-skills.json)

## 从会议到交付

以下示例使用一个虚构的产线改造项目。按手头的资料和需要交付的结果选择技能。

| 中文名与调用名 | 适合解决的问题 | 可以这样说 |
| --- | --- | --- |
| 会议纪要 `$summarize-meeting` | 从会议转写或笔记中提取决定、待办、负责人和期限 | 整理这份启动会转写。把已确认的决定和讨论中的建议分开，没说由谁负责的事项标为待确认。 |
| 项目风险预判 `$pre-mortem` | 假设交付已经失败，倒推原因、预警信号与预防措施 | 假设三个月后新线没能验收，结合这份交付计划找出最可能的原因，哪些问题本周就能排查？ |
| 高级项目管理 `$senior-pm` | 综合进度、依赖、资源和风险，整理项目计划或管理层汇报 | 根据里程碑表和工程师排班，检查两条产线同时调试是否冲突，列出本周要拍板的事项。 |

## 怎样串起来用

先用会议纪要提取双方确认的验收标准。用项目风险预判找出标准模糊、现场条件未就绪等隐患，再把确认过的风险交给高级项目管理，补进进度表和周报。建议新增的缓解措施与会上已有的承诺要分列。

如果讨论的是项目值不值得接，先用[商务决策助手](../business-thinking/business-decision-assistant/SKILL.md)。如果目标是签约前协调客户审批，则用[商务业务类](../business-development/)的成交推进计划。

### 试算一次资源缺口

高级项目管理带有三个分析脚本。请按[输入说明](senior-pm-input.md)使用[虚构装配线项目](project-example.json)，可同时检查项目健康、每周工时缺口与交付风险。上游原始样例缺少部分脚本需要的字段，直接使用可能误报工时需求为零。

## 安装

在仓库根目录运行。第一条预览，第二条安装本类全部三项，第三条演示按名称选装并指定目录。

```sh
python3 skills/work-efficiency/install.py --dry-run
python3 skills/work-efficiency/install.py
python3 skills/work-efficiency/install.py --only summarize-meeting pre-mortem --dest ./demo-skills
```
