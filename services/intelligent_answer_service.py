# -*- coding: utf-8 -*-
from typing import Dict
from services.risk_identification_service import identify_risks
from services.measure_recommendation_service import recommend_measures
from services.standard_constraint_service import get_standard_constraints
from services.monitoring_service import get_monitoring_items
from services.evidence_service import build_evidence
from services.report_generation_service import generate_report_paragraph
from services.kg_query_service import query_by_keyword, query_entity


def answer_question(payload: Dict) -> Dict:
    question = payload.get('question', '')
    keywords = payload.get('keywords', [])
    top_k = payload.get('top_k', 20)

    general_rows = []
    for keyword in keywords:
        general_rows.extend(query_entity(keyword))
        general_rows.extend(query_by_keyword(keyword))

    risk_rows = identify_risks(payload)
    measure_rows = recommend_measures(payload)
    standard_rows = get_standard_constraints(payload)
    monitoring_rows = get_monitoring_items(payload)

    merged_rows = general_rows + risk_rows + measure_rows + standard_rows + monitoring_rows
    evidence = build_evidence(merged_rows, top_k=10)

    risk_points = list(dict.fromkeys([r['tail'] for r in risk_rows[:top_k] if r.get('tail')]))[:10]
    control_measures = list(dict.fromkeys([r['tail'] for r in measure_rows[:top_k] if r.get('tail')]))[:10]
    monitoring_items = list(dict.fromkeys([r['tail'] for r in monitoring_rows[:top_k] if r.get('tail')]))[:10]
    standard_constraints = list(dict.fromkeys([r['tail'] for r in standard_rows[:top_k] if r.get('tail')]))[:10]

    limitations = []
    if not evidence:
        limitations.append('图谱中证据不足，无法形成完整结论。')
    if len(risk_rows) == 0 and '风险' in question:
        limitations.append('风险链条命中较少，建议结合 V2.3 风险候选关系人工复核。')

    answer = {
        'question': question,
        'answer_summary': '基于图谱查询结果，已返回与问题相关的风险、措施、监测和规范约束证据。' if evidence else '图谱中未检索到足够证据，答案存在局限。',
        'risk_points': risk_points,
        'control_measures': control_measures,
        'monitoring_items': monitoring_items,
        'standard_constraints': standard_constraints,
        'evidence': evidence,
        'limitations': limitations,
    }
    answer['report_paragraph'] = generate_report_paragraph(answer)
    return answer
