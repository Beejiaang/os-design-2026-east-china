"""Single-process streaming integer group-by; deterministic output only."""
import argparse
import csv
import json
import sys
from itertools import islice


def aggregate(path, limit=None):
    """逐行聚合为 [组号, 行数, 总和]；limit 仅用于额外工作量实验。"""
    # 内存随实际组数增长；不把整个 CSV 一次性读入列表。
    groups = {}
    rows = 0
    with open(path, newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != ["group", "value"]:
            raise ValueError("Expected group,value header")
        for fields in islice(reader, limit):
            if len(fields) != 2:
                raise ValueError("Expected two columns")
            key, value = map(int, fields)
            if not 0 <= key < 2**63 or not -10000 <= value <= 10000:
                raise ValueError("Input outside supported integer bounds")
            count, total = groups.get(key, (0, 0))
            groups[key] = count + 1, total + value
            rows += 1
    # 排序保证相同输入的输出确定，不受组首次出现顺序影响。
    return {"rows": rows, "groups": [[key, *groups[key]] for key in sorted(groups)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--passes", type=int, choices=range(1, 5), default=1,
                        help="Controlled extra full passes for known-slow validation")
    parser.add_argument("--extra-percent", type=int, choices=range(101), default=0,
                        help="Controlled additional partial pass, output unchanged")
    args = parser.parse_args()
    for _ in range(args.passes):
        # 额外完整遍历重新计算相同答案，而不是重复累加上一轮的结果。
        result = aggregate(args.input)
    if args.extra_percent:
        # 丢弃额外前缀聚合结果，只增加工作量，最终功能输出保持不变。
        aggregate(args.input, max(1, result["rows"] * args.extra_percent // 100))
    # Stable canonical bytes even when Windows text stdout translates LF to CRLF.
    sys.stdout.buffer.write((json.dumps(result, separators=(",", ":")) + "\n").encode("utf-8"))

