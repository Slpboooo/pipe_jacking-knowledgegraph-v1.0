# -*- coding: utf-8 -*-
import csv
import json
import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api.kg_query_service import query_pipejacking_crossing, query_entity, query_settlement_alarm, query_grouting_measures, query_pipeline_protection, query_by_priority, query_by_source_type, query_standard_constraints, query_evidence, query_risk_paths

FONT_CANDIDATES = ['Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', 'Arial Unicode MS']
for name in FONT_CANDIDATES:
    try:
        font_manager.findfont(name, fallback_to_default=False)
        plt.rcParams['font.sans-serif'] = [name]
        break
    except Exception:
        pass
plt.rcParams['axes.unicode_minus'] = False

RESULT_DIR = ROOT / 'query_results'
FIG_DIR = ROOT / 'figures'
REPORT_DIR = ROOT / 'reports'
RESULT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)


def read_csv(path):
    if not path.exists():
        return []
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def save_bar(labels, values, title, out_name):
    plt.figure(figsize=(12, 6))
    plt.bar(range(len(labels)), values, color='#5B8FF9')
    plt.xticks(range(len(labels)), labels, rotation=45, ha='right')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(FIG_DIR / out_name, dpi=220, bbox_inches='tight')
    plt.close()


def main():
    examples = [
        ('顶管穿越相关对象有哪些？', 'query_pipejacking_crossing()', query_pipejacking_crossing()),
        ('工作井有哪些支护和控制措施？', "query_entity('工作井')", query_entity('工作井')),
        ('沉降相关的报警值和监测要求有哪些？', 'query_settlement_alarm()', query_settlement_alarm()),
        ('注浆相关措施和参数有哪些？', 'query_grouting_measures()', query_grouting_measures()),
        ('管线保护有哪些措施？', 'query_pipeline_protection()', query_pipeline_protection()),
        ('哪些关系来自 P1 高优先级知识？', "query_by_priority('P1')", query_by_priority('P1')),
        ('哪些知识来自施工方案？', "query_by_source_type('CONSTRUCTION_PLAN')", query_by_source_type('CONSTRUCTION_PLAN')),
        ('规范要求主要约束哪些设计或施工参数？', 'query_standard_constraints()', query_standard_constraints()),
        ('哪些证据文本涉及地下水或水位？', "query_evidence('水位')", query_evidence('水位')),
        ('哪些证据文本涉及风险或应急处置？', 'query_risk_paths()', query_risk_paths()),
    ]
    output = []
    for question, query_expr, rows in examples:
        output.append({
            'question': question,
            'query': query_expr,
            'return_count': len(rows),
            'top_10_results': rows[:10],
            'supports_engineering_explanation': len(rows) > 0,
            'issues': '结果可用，但部分路径仍需人工复核' if len(rows) > 0 else '未命中，需要进一步补强',
        })
    with open(RESULT_DIR / 'engineering_question_examples.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    md = ['# 工程问题查询样例', '']
    for item in output:
        md += [f"## {item['question']}", '', f"- 查询语句: `{item['query']}`", f"- 返回条数: {item['return_count']}", f"- 是否能支撑工程解释: {'是' if item['supports_engineering_explanation'] else '否'}", f"- 存在的���题: {item['issues']}", '']
    (RESULT_DIR / 'engineering_question_examples.md').write_text('\n'.join(md), encoding='utf-8')

    norm_rows = read_csv(REPORT_DIR.parent / 'query_results' / 'source_type_norm_distribution.csv')
    if norm_rows:
        save_bar([r['source_type_norm'] for r in norm_rows], [int(r['count']) for r in norm_rows], 'source_type_norm 分布图', 'source_type_norm_distribution.png')

    path_rows = read_csv(ROOT / 'path_review' / 'path_quality_distribution.csv')
    if path_rows:
        save_bar([r['quality_label'] for r in path_rows], [int(r['count']) for r in path_rows], '路径质量标签分布图', 'path_quality_distribution.png')

    hit_labels = [item['question'][:10] for item in output]
    hit_values = [item['return_count'] for item in output]
    save_bar(hit_labels, hit_values, '工程问题查询命中数量图', 'engineering_question_hits.png')

    risk_rows = read_csv(ROOT / 'query_results' / 'risk_relation_candidate_distribution.csv')
    if risk_rows:
        save_bar([r['suggested_relation'] for r in risk_rows], [int(r['count']) for r in risk_rows], '风险候选关系类型分布图', 'risk_relation_distribution.png')

    plt.figure(figsize=(12, 6))
    plt.text(0.5, 0.8, '顶管知识图谱查询服务流程图', ha='center', fontsize=18)
    plt.text(0.5, 0.62, '工程问题输入', ha='center', fontsize=13)
    plt.text(0.5, 0.52, '↓', ha='center', fontsize=18)
    plt.text(0.5, 0.42, 'kg_query_service 接口层', ha='center', fontsize=13)
    plt.text(0.5, 0.32, '↓', ha='center', fontsize=18)
    plt.text(0.5, 0.22, 'Neo4j 查询 + evidence/source/priority 返回', ha='center', fontsize=13)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(FIG_DIR / 'pipejacking_kg_service_flow.png', dpi=220, bbox_inches='tight')
    plt.close()

    print(json.dumps({'example_count': len(output)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
