#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.6 生成核心指标总表
"""

import os
import csv
import json
from datetime import datetime

base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_6_mainline_version_freeze"
os.makedirs(os.path.join(base, 'tables'), exist_ok=True)

metrics = [
    {'category': '三元组质量', 'metric': 'clean_v3三元组数量', 'value': '1366', 'unit': '条', 'version': 'V2.0'},
    {'category': '三元组质量', 'metric': 'V2.0抽样正确率', 'value': '~90', 'unit': '%', 'version': 'V2.0'},
    {'category': '三元组质量', 'metric': 'V2.0实体边界错误率', 'value': '~5', 'unit': '%', 'version': 'V2.0'},
    {'category': '三元组质量', 'metric': 'source_type_norm UNKNOWN占比', 'value': '~10', 'unit': '%', 'version': 'V2.3'},
    {'category': 'Neo4j图谱', 'metric': 'Neo4j Entity节点数', 'value': '2148', 'unit': '个', 'version': 'V2.1'},
    {'category': 'Neo4j图谱', 'metric': 'Neo4j RELATES_TO关系数', 'value': '1366', 'unit': '条', 'version': 'V2.1'},
    {'category': 'Neo4j图谱', 'metric': 'V2.3路径有效率', 'value': '~75', 'unit': '%', 'version': 'V2.3'},
    {'category': '接口联调', 'metric': 'V3.1联调样例成功率', 'value': '100', 'unit': '%', 'version': 'V3.1'},
    {'category': '接口联调', 'metric': 'V3.2联合测试成功率', 'value': '100', 'unit': '%', 'version': 'V3.2'},
    {'category': '人工审查', 'metric': 'V3.3待审查项数量', 'value': '318', 'unit': '个', 'version': 'V3.3'},
    {'category': '人工审查', 'metric': 'V3.3审查完成率', 'value': '100', 'unit': '%', 'version': 'V3.3'},
    {'category': '批处理', 'metric': 'V4.0批处理任务数量', 'value': '10', 'unit': '个', 'version': 'V4.0'},
    {'category': '批处理', 'metric': 'V4.0批处理成功率', 'value': '100', 'unit': '%', 'version': 'V4.0'},
    {'category': '图谱增强', 'metric': 'V4.1b真实写回样本数', 'value': '20', 'unit': '个', 'version': 'V4.1b'},
    {'category': '图谱增强', 'metric': 'V4.2增强候选总数', 'value': '102', 'unit': '个', 'version': 'V4.2'},
    {'category': '图谱增强', 'metric': 'V4.2b复核VALID数量', 'value': '13', 'unit': '个', 'version': 'V4.2b'},
    {'category': '图谱增强', 'metric': 'V4.3 ALIAS_OF新增数', 'value': '2', 'unit': '条', 'version': 'V4.3'},
    {'category': '图谱增强', 'metric': 'V4.4别名查询提升测试用例', 'value': '1/6', 'unit': '个', 'version': 'V4.4'},
    {'category': '图谱增强', 'metric': 'V4.4该顶管召回提升', 'value': '244', 'unit': '%', 'version': 'V4.4'},
    {'category': '图谱增强', 'metric': 'V4.5 BELONGS_TO新增数', 'value': '4', 'unit': '条', 'version': 'V4.5'},
    {'category': '图谱增强', 'metric': 'V4.5 Topic节点新增数', 'value': '3', 'unit': '个', 'version': 'V4.5'},
    {'category': '稳定性', 'metric': 'RELATES_TO稳定性', 'value': '1366', 'unit': '条未减少', 'version': 'V4.3-V4.5'},
    {'category': '稳定性', 'metric': 'relation_cn保留率', 'value': '100', 'unit': '%', 'version': 'V4.3-V4.5'},
    {'category': '稳定性', 'metric': 'evidence_text保留率', 'value': '100', 'unit': '%', 'version': 'V4.3-V4.5'},
]

# 保存CSV
csv_path = os.path.join(base, 'tables/core_metrics_summary.csv')
with open(csv_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=metrics[0].keys())
    writer.writeheader()
    writer.writerows(metrics)

# 保存JSON
json_path = os.path.join(base, 'tables/core_metrics_summary.json')
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(metrics, f, ensure_ascii=False, indent=2)

# 生成Markdown
md = f"""# 核心指标总表

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 指标清单

| 类别 | 指标 | 数值 | 单位 | 版本 |
|------|------|------|------|------|
"""

for m in metrics:
    md += f"| {m['category']} | {m['metric']} | {m['value']} | {m['unit']} | {m['version']} |\n"

md_path = os.path.join(base, 'tables/core_metrics_summary.md')
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(md)

print(f"核心指标总表已生成: {len(metrics)} 个指标")
