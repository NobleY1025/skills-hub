# 个人定制类

[返回技能库](../../README.md) · [分类安装脚本](install.py)

这里收录根据个人工作流程、业务场景或判断标准专门设计的技能。每个技能有独立目录，相关业务分类通过链接引用。

## [商务决策助手](business-decision-assistant/SKILL.md)

用 `$business-decision-assistant`，也可以直接问“这个项目能不能做”。助手会结合客户意愿、验收条件、报价和收付款计划，说明现阶段能承诺什么、哪些条件需要先谈妥。

根据问题，它可以选用[商业思维](../business-thinking/)、[商务业务](../business-development/)、[企业管理](../enterprise-management/)和[工作效率](../work-efficiency/)四类中已安装的专项技能。单独安装助手也可以做项目测算。

### 用一笔模拟订单试试

> 用 $business-decision-assistant 帮我判断这单能不能接。设备原价 80 万，客户要求降价 8%。物料 41 万、安装 12 万、售后 3 万，成本固定，均为不含税口径。签约收 20%，然后采购、安装，验收收 70%，售后支出后再收 10% 尾款。贡献率至少 25%，最多垫资 32 万。验收标准还没定，明天怎么回采购？

按[测算说明](business-decision-assistant/references/project-math.md)复核，原价下贡献率 30%，安装时垫资 37 万元。降价后贡献率降至 23.91%，垫资升至 38.28 万元。即使客户同意把预付款提高到 30%，垫资降到 30.92 万元，贡献率仍然不达标。谈判时要分别解决价格、付款节奏和验收标准。内部测算与对客户的回复应分开。

## [商务项目管理 PPT](business-project-ppt/SKILL.md)

用 `$business-project-ppt` 制作项目周报、阶段评审和商务汇报。结论页突出关键数字，分析页用流程和时间轴讲清依赖，备查页保留进度、风险、责任人与期限。默认使用黑白灰和深红色 `#921F2B`，表格、图表和流程可编辑。未经明确允许，不添加图片。

[版式与制作要求](business-project-ppt/references/layouts.md) · [可复制的提示词](business-project-ppt/references/prompts.md)

> 用 $business-project-ppt 把这份会议记录和上周计划整理成项目汇报。标明哪些任务有延期风险、谁需要在什么时候作决定。待核实的数据保留标记。

## [A 股与基金助手](cn-stock-fund-brief/SKILL.md)

用 `$cn-stock-fund-brief` 核对沪深京 A 股、境内 ETF 和公募基金的行情、公告与净值。它会标明数据时间，区分已确认的事实、可能的原因和仍需验证的条件。支持离线核算交易成本和账户回撤。

> 用 $cn-stock-fund-brief 帮我看一眼这张自选截图。过去三个交易日有哪些重要公告？把已经过期的提醒单独列出，给我一条下次应该核实的条件。

默认查免费公开来源，行情可能延迟。安装不会连接账户、消耗妙想积分、开启提醒或下单。使用妙想需要单独授权，扫码和钥匙串功能依赖 macOS 与 Swift。请勿提交账户资料、持仓截图或密钥。

[信息源和授权说明](cn-stock-fund-brief/references/eastmoney.md) · [交易成本和回撤示例](cn-stock-fund-brief/references/decision.md)

## 安装

在仓库根目录运行第一条命令预览，第二条命令离线安装本类技能。

```sh
python3 skills/personal-custom/install.py --dry-run
python3 skills/personal-custom/install.py
```

只需其中一项时，可按调用名选装。

```sh
python3 skills/personal-custom/install.py --only business-project-ppt
python3 skills/personal-custom/install.py --only business-decision-assistant
python3 skills/personal-custom/install.py --only cn-stock-fund-brief
```

要同时安装这三项和商务与工作四类的 20 个专项技能，运行 `python3 skills/install_work.py`。已有同名目录会跳过，原有调用名和本机安装位置保持不变。
