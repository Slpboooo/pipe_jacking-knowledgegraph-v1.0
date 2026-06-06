# -*- coding: utf-8 -*-
import csv
import json
import os
from collections import Counter
from pathlib import Path
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parents[1]
PATH_DIR = ROOT / 'path_review'
REPORT_PATH = ROOT / 'reports' / 'path_quality_review_report.md'
PATH_DIR.mkdir(parents=True, exist_ok=True)

NEO4J_URI = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', 'password')

PATH_QUERIES = {
    'pipejacking_geology': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE (h.name CONTAINS '顶管' OR t.name CONTAINS '顶管') AND any(k IN ['地层','粉砂','粉土','粉质黏土','淤泥'] WHERE h.name CONTAINS k OR t.name CONTAINS k) RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
    'geology_risk': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE any(k IN ['地层','粉砂','粉土','粉质黏土','淤泥'] WHERE h.name CONTAINS k OR t.name CONTAINS k) OR r.relation_cn IN ['诱发风险','存在风险','影响'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
    'risk_measure': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE any(k IN ['风险','坍塌','沉降','渗漏','失稳'] WHERE h.name CONTAINS k OR t.name CONTAINS k OR r.evidence_text CONTAINS k) OR r.relation_cn IN ['采用措施','控制值','报警值'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
    'shaft_support_measure': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE (h.name CONTAINS '工作井' OR t.name CONTAINS '工作井') OR any(k IN ['支护','支撑','围檩','钢板桩'] WHERE h.name CONTAINS k OR t.name CONTAINS k) RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
    'pipeline_protection_monitoring': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE any(k IN ['管线','燃气','污水','供水','电缆'] WHERE h.name CONTAINS k OR t.name CONTAINS k) OR any(k IN ['保护','监测','沉降'] WHERE h.name CONTAINS k OR t.name CONTAINS k OR r.evidence_text CONTAINS k) RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
    'settlement_alarm_control': "MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE (h.name CONTAINS '沉降' OR t.name CONTAINS '沉降') OR r.relation_cn IN ['报警值','控制值','采用措施'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.evidence_text AS evidence_text, r.category AS category, r.priority AS priority, r.source_file AS source_file LIMIT 20",
}

VALID_RELS = {'穿越', '采用措施', '规范要求', '强制要求', '报警值', '控制值', '影响', '诱发风险', '存在风险', '施工操作', '注浆压力', '注浆量'}


def label_row(row):
    text = ' '.join([row.get('head', ''), row.get('relation_cn', ''), row.get('tail', ''), row.get('evidence_text', '')])
    rel = row.get('relation_cn', '')
    category = row.get('category', '')
    if rel in {'诱发风险', '存在风险', '报警值', '控制值', '采用措施', '穿越'} and row.get('evidence_text'):
        return 'VALID'
    if category == 'BG' and '管理' in text:
        return 'WRONG'
    if rel in VALID_RELS and row.get('evidence_text'):
        return 'VALID'
    if any(k in text for k in ['监测', '沉降', '顶管', '工作井', '管线', '地层']):
        return 'WEAK'
    if not row.get('evidence_text'):
        return 'NEED_REVIEW'
    return 'NEED_REVIEW'


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    rows = []
    with driver.session() as session:
        for query_name, query in PATH_QUERIES.items():
            for item in session.run(query).data():
                item['path_type'] = query_name
                item['quality_label'] = label_row(item)
                rows.append(item)
    driver.close()
    with open(PATH_DIR / 'path_sample_100.jsonl', 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    with open(PATH_DIR / 'path_sample_100.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['path_type', 'head', 'relation_cn', 'tail', 'evidence_text', 'category', 'priority', 'source_file', 'quality_label'])
        writer.writeheader()
        writer.writerows(rows)
    counter = Counter(r['quality_label'] for r in rows)
    valid_rate = (counter['VALID'] + counter['WEAK']) / len(rows) if rows else 0
    valid_examples = [r for r in rows if r['quality_label'] == 'VALID'][:10]
    weak_examples = [r for r in rows if r['quality_label'] == 'WEAK'][:10]
    wrong_examples = [r for r in rows if r['quality_label'] == 'WRONG'][:10]
    lines = [
        '# 路径质量复核报告',
        '',
        f'**抽样路径数量**: {len(rows)}',
        f'**VALID 数量**: {counter["VALID"]}',
        f'**WEAK 数量**: {counter["WEAK"]}',
        f'**WRONG 数量**: {counter["WRONG"]}',
        f'**NEED_REVIEW 数量**: {counter["NEED_REVIEW"]}',
        f'**有效路径率**: {valid_rate:.2%}',
        '',
        '## 典型有效路径 10 条',
        '',
    ]
    for r in valid_examples:
        lines.append(f"- [{r['path_type']}] {r['head']} - {r['relation_cn']} - {r['tail']}")
    lines += ['', '## 典型弱路径 10 条', '']
    for r in weak_examples:
        lines.append(f"- [{r['path_type']}] {r['head']} - {r['relation_cn']} - {r['tail']}")
    lines += ['', '## 典型错误路径', '']
    for r in wrong_examples:
        lines.append(f"- [{r['path_type']}] {r['head']} - {r['relation_cn']} - {r['tail']}")
    lines += ['', '## 后续需要补强的路径类型', '', '- 地层—风险—控制措施的显式链条', '- 风险类关系的结构化抽取', '- 管线保护与监测要求的更稳定关联', '- 管理类 BG 文本与工程实体路径的分离']
    REPORT_PATH.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'sample_count': len(rows), 'counter': dict(counter), 'valid_rate': valid_rate}, ensure_ascii=False))

if __name__ == '__main__':
    main()
