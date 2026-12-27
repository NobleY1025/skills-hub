# 个人定制类

[返回技能库](../../README.md) · [分类安装脚本](install.py)

这里收录根据个人工作流程、业务场景或判断标准专门设计的技能。每个技能有独立目录，相关业务分类通过链接引用。

## [商务决策助手](business-decision-assistant/SKILL.md)

用 `$business-decision-assistant`，也可以直接问“这个项目能不能做”。助手会结合客户意愿、验收条件、报价和收付款计划，说明现阶段能承诺什么、哪些条件需要先谈妥。

根据问题，它可以选用[商业思维](../business-thinking/)、[商务业务](../business-development/)、[企业管理](../enterprise-management/)和[工作效率](../work-efficiency/)四类中已安装的专项技能。单独安装助手也可以做项目测算。

## 用一笔模拟订单试试

> 用 $business-decision-assistant 帮我判断这单能不能接。设备原价 80 万，客户要求降价 8%。物料 41 万、安装 12 万、售后 3 万，成本固定，均为不含税口径。签约收 20%，然后采购、安装，验收收 70%，售后支出后再收 10% 尾款。贡献率至少 25%，最多垫资 32 万。验收标准还没定，明天怎么回采购？

按[测算说明](business-decision-assistant/references/project-math.md)复核，原价下贡献率 30%，安装时垫资 37 万元。降价后贡献率降至 23.91%，垫资升至 38.28 万元。即使客户同意把预付款提高到 30%，垫资降到 30.92 万元，贡献率仍然不达标。谈判时要分别解决价格、付款节奏和验收标准。内部测算与对客户的回复应分开。

## 安装

在仓库根目录运行第一条命令预览，第二条命令离线安装本类技能。

```sh
python3 skills/personal-custom/install.py --dry-run
python3 skills/personal-custom/install.py
```

要同时安装商务决策助手和配套的 20 个专项技能，运行 `python3 skills/install_work.py`。已有同名目录会跳过，原有调用名和本机安装位置保持不变。
