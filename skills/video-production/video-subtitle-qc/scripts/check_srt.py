"""Read-only SRT checks for Chinese subtitles. Uses only the standard library."""

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path


CLOCK = r"[0-9]{2}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"({CLOCK})[ \t]+-->[ \t]+({CLOCK})")
STYLE = re.compile(r"</?(?:i|b|u|font)(?:\s[^>]*)?>|\{\\[^}]*\}|\s+", re.I)


def milliseconds(clock):
    h, m, s, ms = map(int, re.split("[:,]", clock))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def blocks(text):
    block = []
    for row, line in enumerate(text.splitlines(), 1):
        if line.strip():
            block.append(line.strip())
        elif block:
            yield row - len(block), block
            block = []
    if block:
        yield row - len(block) + 1, block


def check(text, args):
    counts = Counter()
    spans = []
    previous = -1
    total = 0

    def report(kind, location, message):
        counts[kind] += 1
        print(f"[{kind}] {location}  {message}")

    for total, (row, lines) in enumerate(blocks(text), 1):
        numbered = bool(re.fullmatch(r"[0-9]+", lines[0]))
        label = f"第 {row} 行"
        if numbered:
            number = lines.pop(0)
            label += f"  #{number}"
            if number != str(total):
                report("复核", label, f"序号应为 {total}")
        else:
            report("错误", label, "缺少有效序号")

        match = TIMING.fullmatch(lines[0]) if lines else None
        if not match:
            report("错误", label, "缺失或无效的时间码，示例 00:00:01,200 --> 00:00:03,800")
            continue
        label += f"  {lines.pop(0)}"
        start, end = map(milliseconds, match.groups())
        if start < previous:
            report("错误", label, "起始时间早于上一条")
        previous = start
        duration = end - start
        if duration <= 0:
            report("错误", label, "结束时间应晚于开始时间")
        else:
            spans.append((start, end, label))
            if duration < args.min_ms:
                report("复核", label, f"显示时间短，仅 {duration} 毫秒")

        if any(TIMING.fullmatch(line) for line in lines):
            report("错误", label, "正文含另一条时间码，请检查条目之间的空行")
            continue
        lengths = [len(STYLE.sub("", line)) for line in lines]
        if not sum(lengths):
            report("错误", label, "字幕正文为空")
            continue
        if len(lines) > args.max_lines:
            report("复核", label, f"共 {len(lines)} 行")
        for index, size in enumerate(lengths, 1):
            if size > args.max_chars:
                report("复核", label, f"第 {index} 行正文过长，共 {size} 个字符")
        if duration > 0:
            cps = sum(lengths) * 1000 / duration
            if cps > args.max_cps:
                report("复核", label, f"阅读速度偏快，每秒 {cps:.1f} 个字符")

    # Track the furthest end so a short nested cue cannot mask a later overlap.
    latest_end, owner = -1, ""
    for start, end, label in sorted(spans):
        if start < latest_end:
            overlap = min(end, latest_end) - start
            report("复核", label, f"与 {owner} 重叠 {overlap} 毫秒")
        if end > latest_end:
            latest_end, owner = end, label
    if not total:
        report("错误", "文件", "未找到字幕条目")
    print(f"共 {total} 个字幕块，{counts['错误']} 个错误，{counts['复核']} 项待复核")
    return int(bool(counts))


def main():
    parser = argparse.ArgumentParser(description="离线检查 UTF-8 编码的 SRT 字幕，不修改文件。")
    parser.add_argument("file", type=Path)
    parser.add_argument("--min-ms", type=int, default=800)
    parser.add_argument("--max-cps", type=float, default=8)
    parser.add_argument("--max-chars", type=int, default=16)
    parser.add_argument("--max-lines", type=int, default=2)
    args = parser.parse_args()
    if args.min_ms < 0 or args.max_chars <= 0 or args.max_lines <= 0 or not 0 < args.max_cps < math.inf:
        parser.error("最短时长不能为负，其他阈值须为有限正数。")
    try:
        text = args.file.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print("无法按 UTF-8 解码，请核对源文件编码。", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"无法读取文件。{exc}", file=sys.stderr)
        return 2
    return check(text, args)


if __name__ == "__main__":
    sys.exit(main())
