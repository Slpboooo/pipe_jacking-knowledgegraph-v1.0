# -*- coding: utf-8 -*-
import csv
import json
import os
from collections import Counter
from pathlib import Path
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / 'reports' / 'risk_relation_candidate_report.md'
JSON_PATH = ROOT / 'query_results' / 'risk_relation_candidates.json'
CSV_PATH = ROOT / 'query_results' / 'risk_relation_candidates.csv'
NEO4J_URI = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', 'password')
KEYWORDS = ['风险', '危险', '隐患', '坍塌', '塌方', '沉降', '隆起', '涌水', '涌砂', '流砂', '漏水', '渗漏', '失稳', '变形', '超限', '报警', '破坏', '影响', '安全', '应急', '抢险']


def suggest_relation(text):
    if any(k in text for k in ['报警', '超限']):
        return '报警值'
    if any(k in text for k in ['监测', '观测']):
        return '监测指标'
    if any(k in text for k in ['应急', '抢险', '措施', '加固', '注浆']):
        return '采用措施'
    if any(k in text for k in ['影响', '破坏', '变形']):
        return '影响'
    if any(k in text for k in ['风险', '隐患', '危险', '坍塌', '塌方', '涌水', '涌砂', '流砂', '失稳', '渗漏', '漏水']):
        return '存在风险'
    return '诱发风险'


def infer_head_tail(text):
    head = text[:20].strip()
    tail = text[-20:].strip()
    return head, tail


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    rows = []
    with driver.session() as session:
        data = session.run("MATCH ()-[r:RELATES_TO]->() WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> '' RETURN r.source_unit_id AS source_unit_id, r.evidence_text AS evidence_text, r.source_file AS source_file, r.priority AS priority, r.category AS category, r.confidence AS confidence LIMIT 1366").data()
        for item in data:
            text = item.get('evidence_text', '')
            if any(k in text for k in KEYWORDS):
                head, tail = infer_head_tail(text)
                relation = suggest_relation(text)
                rows.append({
                    'source_unit_id': item.get('source_unit_id', ''),
                    'evidence_text': text,
                    'possible_head': head,
                    'suggested_relation': relation,
                    'possible_tail': tail,
                    'source_file': item.get('source_file', ''),
                    'priority': item.get('priority', ''),
                    'category': item.get('category', ''),
                    'confidence': item.get('confidence', ''),
                    'action_suggestion': '人工复核后决定是否补入 Neo4j',
                })
    driver.close()
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    with open(CSV_PATH, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['source_unit_id', 'evidence_text', 'possible_head', 'suggested_relation', 'possible_tail', 'source_file', 'priority', 'category', 'confidence', 'action_suggestion'])
        writer.writeheader()
        writer.writerows(rows)
    counts = Counter(r['suggested_relation'] for r in rows)
    lines = ['# 风险关系候选报告', '', f'**候选数量**: {len(rows)}', '', '## 候选关系类型分布', '', '| suggested_relation | count |', '|--------------------|-------|']
    for k, v in counts.most_common():
        lines.append(f'| {k} | {v} |')
    lines += ['', '## 候选示例（前 20 条）', '']
    for row in rows[:20]:
        lines.append(f"- {row['source_unit_id']} | {row['suggested_relation']} | {row['possible_head']} -> {row['possible_tail']}")
    REPORT_PATH.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'candidate_count': len(rows), 'relation_counts': dict(counts)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
