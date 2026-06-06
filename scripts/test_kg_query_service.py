# -*- coding: utf-8 -*-
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api.kg_query_service import (
    connect_neo4j,
    query_entity,
    query_relation,
    query_by_priority,
    query_by_source_type,
    query_evidence,
)

RESULT_DIR = ROOT / 'query_results'
REPORT_PATH = ROOT / 'reports' / 'kg_query_service_test_report.md'
RESULT_DIR.mkdir(parents=True, exist_ok=True)

def save_json(name, rows):
    path = RESULT_DIR / f'{name}.json'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

def main():
    tests = {
        'connect_neo4j': connect_neo4j(),
        'query_entity_顶管': query_entity('顶管'),
        'query_entity_工作井': query_entity('工作井'),
        'query_entity_沉降': query_entity('沉降'),
        'query_entity_注浆': query_entity('注浆'),
        'query_entity_管线': query_entity('管线'),
        'query_relation_穿越': query_relation('穿越'),
        'query_relation_报警值': query_relation('报警值'),
        'query_priority_P1': query_by_priority('P1'),
        'query_source_type_CONSTRUCTION_PLAN': query_by_source_type('CONSTRUCTION_PLAN'),
        'query_evidence_监测': query_evidence('监测'),
    }
    summary = []
    for name, rows in tests.items():
        save_json(name, rows)
        summary.append({'test_name': name, 'rows': len(rows), 'success': 'PASS' if len(rows) > 0 else 'FAIL'})
    with open(RESULT_DIR / 'kg_query_service_test_summary.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['test_name', 'rows', 'success'])
        writer.writeheader()
        writer.writerows(summary)
    lines = ['# kg_query_service 测试报告', '', '| 测试项 | 返回条数 | 是否成功 |', '|--------|----------|----------|']
    for row in summary:
        lines.append(f"| {row['test_name']} | {row['rows']} | {row['success']} |")
    REPORT_PATH.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == '__main__':
    main()
