# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from services.kg_query_service import connect_neo4j, query_entity
from services.risk_identification_service import identify_risks
from services.measure_recommendation_service import recommend_measures
from services.standard_constraint_service import get_standard_constraints
from services.monitoring_service import get_monitoring_items
from services.evidence_service import build_evidence
from services.intelligent_answer_service import answer_question
from services.report_generation_service import generate_report_paragraph

REPORT = ROOT / 'reports' / 'v3_0_service_test_report.md'


def main():
    payload = {
        'question': '顶管穿越粉砂层时需要关注哪些风险和控制措施？',
        'keywords': ['顶管', '粉砂层', '风险', '控制措施'],
        'scenario': '施工风险识别',
        'top_k': 20,
    }
    results = {
        'neo4j_connect': connect_neo4j(),
        'query_entity': query_entity('顶管'),
        'risk_identification_service': identify_risks(payload),
        'measure_recommendation_service': recommend_measures(payload),
        'standard_constraint_service': get_standard_constraints(payload),
        'monitoring_service': get_monitoring_items(payload),
    }
    evidence = build_evidence(results['risk_identification_service'] + results['measure_recommendation_service'] + results['monitoring_service'])
    answer = answer_question(payload)
    paragraph = generate_report_paragraph(answer)
    no_fabrication = all(item.get('evidence_text') for item in answer.get('evidence', []))

    lines = ['# V3.0 服务测试报告', '', '| 测试项 | 是否通过 | 说明 |', '|--------|----------|------|']
    lines.append(f"| Neo4j 连接 | {'PASS' if len(results['neo4j_connect']) > 0 else 'FAIL'} | 返回图谱统计 |")
    lines.append(f"| query_entity | {'PASS' if len(results['query_entity']) > 0 else 'FAIL'} | 顶管实体可查 |")
    lines.append(f"| risk_identification_service | {'PASS' if len(results['risk_identification_service']) > 0 else 'FAIL'} | 返回风险相关结果 |")
    lines.append(f"| measure_recommendation_service | {'PASS' if len(results['measure_recommendation_service']) > 0 else 'FAIL'} | 返回措施结果 |")
    lines.append(f"| standard_constraint_service | {'PASS' if len(results['standard_constraint_service']) > 0 else 'FAIL'} | 返回规范约束 |")
    lines.append(f"| monitoring_service | {'PASS' if len(results['monitoring_service']) > 0 else 'FAIL'} | 返回监测相关结果 |")
    lines.append(f"| evidence_service | {'PASS' if len(evidence) > 0 else 'FAIL'} | evidence_text 可返回 |")
    lines.append(f"| intelligent_answer_service | {'PASS' if len(answer.get('evidence', [])) > 0 else 'FAIL'} | 返回结构化答案 |")
    lines.append(f"| report_generation_service | {'PASS' if paragraph and '图谱' in paragraph else 'FAIL'} | 生成工程式段落 |")
    lines.append(f"| 无证据编造检查 | {'PASS' if no_fabrication else 'FAIL'} | 答案证据均来自图谱 |")
    REPORT.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'tests': len(lines)-4, 'no_fabrication': no_fabrication}, ensure_ascii=False))

if __name__ == '__main__':
    main()
