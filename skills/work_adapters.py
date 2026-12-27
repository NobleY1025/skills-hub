"""Apply local Codex adaptations only after checking the pinned upstream files."""
import json
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent

GUIDANCE = {
    "business-model": "先厘清实际使用方、受益方和付款方。画布里的假设单列验证方法。",
    "competitor-analysis": "以客户会实际考虑的选择为范围，注明来源和日期。涉及价格、能力和案例时区分一手证据与估计。",
    "strategy-red-team": "审查商业假设，给出可观察的推翻条件。若问题集中在交付事故，改用项目风险预判。",
    "stakeholder-map": "区分预算权、使用权、验收权和否决权。没有证据的职权或态度标为待验证。",
    "summarize-meeting": "优先遵循用户指定的纪要要求。分开已决定、待确认与建议，未提及的责任人和期限留待确认。",
    "pre-mortem": "以具体失败时间和结果为锚点，区分上线阻断项与可跟踪项。要质疑战略前提时另看战略反方审查。",
    "negotiation": "将内部底线与对外话术分开。每一项让步写清要换回的条件，保留谈不成时的替代方案。",
    "high-output-management": "聚焦具体管理者、团队和授权关系。跨部门流程卡点可结合 COO 运营顾问。",
    "prospecting": "优先利用已授权名录或公开企业资料。没有验证渠道时标为未核实。未经用户授权不上传名单、获取付费数据、触达客户或更改 CRM。",
    "sales-enablement": "区分内部提示与客户版。客户案例、节省金额和承诺须有证据。没有品牌资料也可先产出可审阅文稿。",
    "deal-desk": "按实际折扣政策和成本表核算。设备项目分列贡献、验收回款、质保和垫资，可结合商务决策助手测算。行业模型没有设备制造档，勿套用默认评分或审批人。条款脚本只读结构化字段。审批意见仅供参考。",
    "partnerships-architect": "分清引荐、转售和交付责任。按开票还是回款分成、退货如何冲回、谁承担售后，需写清。默认费率和美元示例仅作演示。",
    "ceo-advisor": "公司层面比较投资、退出和推迟的影响。两个脚本直接运行仅展示样例，实算需核对入参并使用 analyze_strategy 或 analyze_financial_scenarios。",
    "cfo-advisor": "区分现金余额、净消耗与利润。设备业务按实际收付节点测算。三个脚本直接运行仅展示样例，实算先检查 RunwayCalculator、CapTable、analyze_cohort 或 analyze_channel 的入参。",
    "coo-advisor": "按实际工单、工时和交接记录确认瓶颈。脚本使用 --input 传入对应数据，缺省运行仅为演示。",
    "senior-pm": "执行脚本前先读 [联合输入说明](references/senior-pm-input.md)，核实项目名、工时和风险条数。上游样例部分字段不兼容。缺字段产生的默认值不能当作事实。",
}


def quoted(value):
    return json.dumps(value, ensure_ascii=False)


def codex_body(name, body):
    if name == "close-plan":
        steps = body[body.index("## Step 3 -"):body.index("## Step 5 -")].strip()
        template = HERE / "business-development" / "close-plan-codex.md"
        return template.read_text(encoding="utf-8").replace("<!-- UPSTREAM_STEPS -->", steps)

    body = body.replace("$ARGUMENTS", "the subject and materials provided by the user")
    if name == "business-model":
        body = body.replace("Test economic viability (LTV > 3x CAC)",
                            "按实际收入模式检查经济性。设备项目分别看单台贡献和收付款，订阅业务才考虑相应的客户价值和获客成本基准。")
    if name == "competitor-analysis":
        body = re.sub(r"5 (?:primary )?direct competitors", "relevant direct competitors", body)
        body = body.replace("each of the 5 competitors", "each relevant competitor")
    if name == "summarize-meeting":
        body = re.sub(r"(?m)If they mention a meeting that needs context,.*$",
                      "缺少背景时，先查看本次任务提供的资料。不要把内部会议内容发给搜索引擎。", body)
    if name == "partnerships-architect":
        body = body.replace("cd commercial/skills/partnerships-architect && ", "")
    body = re.sub(r"(?m)^7\. \*\*Save the Output\*\*.*$", "7. 默认在对话中交付。用户指定保存时遵循其位置与格式。", body)
    body = body.replace("Think step by step. Save the stakeholder map as a markdown document.",
                        "默认在对话中展示关系图，按用户要求保存。")
    if name == "strategy-red-team":
        body = re.sub(r"(?m)^7\. \*\*Optional cross-model mode\.\*\*.*$",
                      "7. 需要第二意见时先在当前环境独立复核，未经授权不把材料发给外部服务。", body)
    if name.endswith("-advisor"):
        start = body.index("## Communication\n")
        end = body.find("## Resources", start)
        body = body[:start] + (
            "## 交付前复核\n\n先给结论，再说明依据、假设、可替代方案及下一步。复核关键算式和信息来源。"
            "可参考当前项目已有的公司资料。跨部门建议标明有待哪个角色确认，不能声称已得到他人核准。\n\n"
        ) + (body[end:] if end != -1 else "")
        body = body.replace("python scripts/", "python3 scripts/")
    if name in ("deal-desk", "partnerships-architect"):
        body = re.sub(r"Walked one at a time by .*?\n\n", "下列问题按需选用，先利用现有材料。\n\n", body, flags=re.S)
        body = re.sub(r"(?ms)^Walk depth-first\..*\Z", "", body)
    if name == "senior-pm":
        body = body.replace("assets/sample_project_data.json", "references/project-example.json")

    guidance = "按用户的语言和交付要求作答。" + GUIDANCE[name]
    if name in ("competitor-analysis", "pre-mortem", "prospecting"):
        guidance += " 公开检索仅使用公开线索，遵守用户限定的资料范围，避免泄露内部项目与报价。"
    if name in ("deal-desk", "partnerships-architect", "senior-pm") or name.endswith("-advisor"):
        guidance += " 脚本路径相对本技能目录。只在模型与数据匹配时运行，示例、默认值与实测数据分开。"
    if name in ("prospecting", "sales-enablement", "deal-desk", "partnerships-architect"):
        guidance += " 文中的其他技能与集成均按可用性选用。"
    return "## Codex 使用说明\n\n" + guidance + "\n\n" + body.strip() + "\n"


def adapt(folder, item, source):
    if source["license"] == "dbskill":
        return  # Upstream already supplies Chinese instructions and Codex UI.
    name = item["name"]
    entry = folder / "SKILL.md"
    heading, meta, body = entry.read_text(encoding="utf-8").split("---\n", 2)
    description = item["title"] + "。" + item["description"]
    meta, count = re.subn(r"(?m)^description: .+$", lambda _: "description: " + quoted(description), meta)
    if heading or count != 1:
        raise ValueError("上游入口结构已变化 " + name)
    link = f"{source['url']}/tree/{source['ref']}/{item['path']}"
    note = f"<!-- Codex 中文适配 · 上游 {source['author']} · {link} · 许可见 LICENSE -->"
    entry.write_text(f"---\n{meta}---\n\n{note}\n\n{codex_body(name, body)}", encoding="utf-8")
    ui = folder / "agents" / "openai.yaml"
    ui.parent.mkdir(exist_ok=True)
    with ui.open("x", encoding="utf-8") as out:
        out.write("interface:\n")
        out.write("  display_name: " + quoted(item["title"]) + "\n")
        out.write("  short_description: " + quoted(item["description"]) + "\n")
        out.write("  default_prompt: " + quoted(f"请用 ${name}，" + item["example"]) + "\n")
    if name == "senior-pm":
        for filename in ("senior-pm-input.md", "project-example.json"):
            shutil.copyfile(HERE / "work-efficiency" / filename, folder / "references" / filename)
