"""Portable fixed-seed input and independent SQLite reference (outside timing)."""
import csv
import hashlib
import json
import sqlite3
from pathlib import Path


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def generate(path, rows, groups, seed):
    """生成可复现 CSV，返回规模、种子和内容哈希；已有文件绝不覆盖。"""
    # bool 是 int 的子类，所以这里检查精确类型，拒绝把 True 当成一行。
    if type(rows) is not int or rows < 1 or type(groups) is not int or groups < 1:
        raise ValueError("rows and groups must be positive integers")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be a uint32")
    state = seed
    # x 模式防止覆盖历史输入；显式 LF 让不同系统的输入哈希保持一致。
    with Path(path).open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["group", "value"])
        for _ in range(rows):
            # 每行推进两次固定的 32 位递推：一次选组，一次选值。
            # 这是实验输入生成器，不用于密码学；少量行不保证覆盖所有组。
            state = (1664525 * state + 1013904223) % 2**32
            key = (state >> 8) % groups
            state = (1664525 * state + 1013904223) % 2**32
            writer.writerow([key, state % 20001 - 10000])
    return {"generator": "lcg32-csv-v1", "rows": rows, "groups_requested": groups,
            "seed": seed, "sha256": sha256(path)}


def reference(path):
    """用 SQLite 独立计算期望值，放在计时区间之外。"""
    # Different implementation: SQLite GROUP BY, no import of the workload.
    # Integer input bounds keep sums within signed 64-bit for supported sizes.
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE data (g INTEGER, v INTEGER)")
        with Path(path).open(newline="", encoding="utf-8") as stream:
            reader = csv.reader(stream)
            if next(reader, None) != ["group", "value"]:
                raise ValueError("Expected group,value header")
            def records():
                for fields in reader:
                    if len(fields) != 2:
                        raise ValueError("Expected two columns")
                    key, value = map(int, fields)
                    if not 0 <= key < 2**63 or not -10000 <= value <= 10000:
                        raise ValueError("Input outside reference bounds")
                    yield key, value
            db.executemany("INSERT INTO data VALUES (?, ?)", records())
        return {"rows": db.execute("SELECT COUNT(*) FROM data").fetchone()[0],
                "groups": [list(row) for row in db.execute(
                    "SELECT g, COUNT(*), SUM(v) FROM data GROUP BY g ORDER BY g")]}


def check_output(path, expected):
    """检查规范输出字节，避免 Python 中 True == 1 掩盖错误类型。"""
    # Compare the exact deterministic serialization, rejecting duplicate keys,
    # bool-as-int, extra text, reordered groups and all altered values.
    canonical = (json.dumps(expected, separators=(",", ":")) + "\n").encode()
    return Path(path).read_bytes() == canonical

