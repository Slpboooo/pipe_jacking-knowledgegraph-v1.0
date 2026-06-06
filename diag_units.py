# -*- coding: utf-8 -*-
import json
from pathlib import Path

path = Path(__file__).parent / "processed_data" / "batch_knowledge_units_with_source.jsonl"
with open(path, "r", encoding="utf-8") as f:
    lines = [l for l in f if l.strip()]

print(f"总行数: {len(lines)}")

# 采样
for line in lines[:5]:
    u = json.loads(line)
    print(f"  [{u['unit_type']}] len={len(u['unit_text'])} | {u['unit_text'][:60]}")

# 长度分布
lens = [len(json.loads(l)["unit_text"]) for l in lines]
print(f"\n句子长度统计:")
print(f"  <5字符: {sum(1 for l in lens if l < 5)} ({sum(1 for l in lens if l < 5)/len(lens)*100:.1f}%)")
print(f"  5-20字符: {sum(1 for l in lens if 5 <= l < 20)}")
print(f"  20-50字符: {sum(1 for l in lens if 20 <= l < 50)}")
print(f"  50-200字符: {sum(1 for l in lens if 50 <= l < 200)}")
print(f"  >=200字符: {sum(1 for l in lens if l >= 200)}")

# 类型分布
from collections import Counter
types = Counter(json.loads(l)["unit_type"] for l in lines)
print(f"\n类型分布: {dict(types.most_common())}")

# 包含句号的比例
with_period = sum(1 for l in lines if "。" in json.loads(l)["unit_text"])
print(f"\n包含句号(。): {with_period} ({with_period/len(lines)*100:.1f}%)")
