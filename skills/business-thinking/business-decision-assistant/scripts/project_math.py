"""Read one project scenario as JSON on stdin. See references/project-math.md."""
import json
import sys
from decimal import Decimal, DecimalException, ROUND_CEILING, ROUND_HALF_UP

CENT = Decimal("0.01")
ZERO = Decimal("0")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"字段重复，请合并或重命名 {key}")
        result[key] = value
    return result


def number(value, label):
    if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
        raise ValueError(f"{label} 应为非负数字")
    if value != value.quantize(CENT):
        raise ValueError(f"{label} 最多保留两位小数")
    return value


def fmt(value):
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))


def cash_flow(events):
    if not isinstance(events, list) or not events:
        raise ValueError("cash 应包含至少一个收付节点")
    balance = received = paid = gap = ZERO
    at = None
    for index, row in enumerate(events, 1):
        if not isinstance(row, list) or len(row) != 3 or not isinstance(row[0], str) or not row[0].strip():
            raise ValueError(f"节点 {index} 需要依次填写名称、收款、付款")
        label = row[0]
        received += number(row[1], label + "收款")
        paid += number(row[2], label + "付款")
        balance = received - paid
        if -balance > gap:
            gap, at = -balance, label
    return {"received": fmt(received), "paid": fmt(paid), "end_balance": fmt(balance),
            "peak_gap": fmt(gap), "first_peak_at": at}


def analyze(data):
    if not isinstance(data, dict) or set(data) - {"quote", "costs", "target_pct", "cash"}:
        raise ValueError("请传入一个对象，仅支持 quote、costs、target_pct、cash")
    quote = number(data.get("quote"), "quote")
    costs = data.get("costs")
    if not quote or not isinstance(costs, dict) or not costs or any(not k.strip() for k in costs):
        raise ValueError("报价须大于零，costs 需要有名称的成本明细")
    total = sum(number(amount, key) for key, amount in costs.items())
    contribution = quote - total
    result = {"quote": fmt(quote), "cost": fmt(total), "contribution": fmt(contribution),
              "margin_pct": fmt(contribution * 100 / quote), "cash": None}
    if "target_pct" in data:
        target = number(data["target_pct"], "target_pct")
        if target >= 100:
            raise ValueError("目标贡献率必须低于 100%")
        floor = max(CENT, (total * 100 / (100 - target)).quantize(CENT, rounding=ROUND_CEILING))
        result.update(target_pct=fmt(target), minimum_quote=fmt(floor),
                      price_room=fmt(quote - floor), target_met=quote >= floor)
    if "cash" in data:
        result["cash"] = cash_flow(data["cash"])
    return result


if __name__ == "__main__":
    try:
        case = json.load(sys.stdin, parse_float=Decimal, parse_int=Decimal, object_pairs_hook=unique_keys)
        print(json.dumps(analyze(case), ensure_ascii=False, indent=2))
    except (ValueError, DecimalException) as exc:
        sys.exit(f"输入有误，请检查金额和格式。{exc}")
