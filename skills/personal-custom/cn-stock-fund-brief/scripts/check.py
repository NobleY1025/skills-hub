"""Offline calculations. Read one JSON object on stdin, write one JSON object on stdout."""
import json
import sys
from decimal import Decimal, InvalidOperation, getcontext
from fractions import Fraction
from datetime import datetime

getcontext().prec = 40

def value(raw, positive=False, nonnegative=False):
    if isinstance(raw, bool) or raw is None or isinstance(raw, (dict, list)):
        raise ValueError("请提供明确的数字。")
    number = Decimal(str(raw))
    if not number.is_finite() or abs(number.adjusted()) > 25:
        raise ValueError("金额或数量不在可用范围内。")
    if (positive and number <= 0) or (nonnegative and number < 0):
        raise ValueError("请核实金额、价格、费用或数量的正负。")
    return number

def show(number, precision=4):
    if isinstance(number, Fraction):
        number = Decimal(number.numerator) / Decimal(number.denominator)
    return format(number, f'.{precision}f')

def drawdown(rows):
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("至少需要两个可比观测点。")
    index = peak = Fraction(1)
    worst = curr = Fraction(0)
    previous = last = peak_date = worst_peak = trough = None
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'time', 'balance', 'flow'}:
            raise ValueError("每个观测点都要明确 time、balance 和 flow。")
        timestamp = row['time']
        stamp = datetime.fromisoformat(timestamp)
        if stamp.tzinfo is not None or (last is not None and stamp <= last):
            raise ValueError("时间需为递增的北京时间，使用不带时区的 ISO 格式。")
        balance = Fraction(value(row['balance'], nonnegative=True))
        flow = Fraction(value(row['flow']))
        if previous is None:
            if flow or not balance:
                raise ValueError("起点使用建账后的正余额，首条 flow 设为零。")
            peak_date = timestamp
        else:
            if previous <= 0 or balance - flow < 0 or index <= 0:
                raise ValueError("余额非正或外部资金流不匹配，请核对或分段计算。")
            index *= (balance - flow) / previous
            if index >= peak:
                peak, peak_date = index, timestamp
            curr = 1 - index / peak
            if curr > worst:
                worst, worst_peak, trough = curr, peak_date, timestamp
        previous, last = balance, stamp
    return dict(current_drawdown_pct=show(curr*100), current_peak=peak_date,
                max_observed_drawdown_pct=show(worst*100), worst_peak=worst_peak,
                worst_trough=trough, through=timestamp, observations=len(rows))

def scenario(data):
    if set(data) != {'entry', 'exit', 'quantity', 'fixed_costs'}:
        raise ValueError("需要 entry、exit、quantity、fixed_costs 四项。")
    entry, exit_price, qty = (value(data[k], positive=True) for k in ('entry','exit','quantity'))
    if qty != qty.to_integral_value():
        raise ValueError("场内交易数量须为整数。")
    costs = data['fixed_costs']
    if not isinstance(costs, list) or not costs:
        raise ValueError("请明确给出已知的往返费用金额数组。")
    total = sum(value(c, nonnegative=True) for c in costs)
    gross = qty * (exit_price - entry)
    return dict(gross=show(gross), cost=show(total), net=show(gross-total),
                breakeven_if_costs_fixed=show(entry+total/qty,8))

def main():
    def unique(items):
        obj = dict(items)
        if len(items) != len(obj):
            raise ValueError("输入字段重复。")
        return obj
    data = json.load(sys.stdin, parse_float=Decimal, object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("需要 JSON 对象。")
    if set(data) == {'observations'}:
        return drawdown(data['observations'])
    return scenario(data)

if __name__ == '__main__':
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (ValueError, TypeError, InvalidOperation, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
