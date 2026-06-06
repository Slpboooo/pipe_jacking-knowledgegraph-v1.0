# -*- coding: utf-8 -*-
from typing import Dict, List

MEASURE_TYPES = [
    '注浆加固', '补浆', '降水', '排水', '支护', '止水', '封堵', '泥水压力控制',
    '顶进速度控制', '管线保护', '加密监测', '沉降监测', '应急处置', '专项设计', '专项监测', '人工复核'
]

MEASURE_KEYWORDS = {
    '注浆加固': ['注浆', '加固'],
    '补浆': ['补浆'],
    '降水': ['降水'],
    '排水': ['排水'],
    '支护': ['支护', '围护'],
    '止水': ['止水'],
    '封堵': ['封堵'],
    '泥水压力控制': ['泥水压力', '压力'],
    '顶进速度控制': ['顶进速度', '坡度', '顶进'],
    '管线保护': ['管线', '燃气', '电缆'],
    '加密监测': ['监测', '报警'],
    '沉降监测': ['沉降监测', '沉降'],
    '应急处置': ['报警', '抢险', '应急'],
    '专项设计': ['专项设计'],
    '专项监测': ['专项监测', '监测方案'],
}


def recommend_joint_measures(risk_result: Dict, kg_context: Dict) -> Dict:
    measure_rows = kg_context.get('measure_context', [])
    monitoring_rows = kg_context.get('monitoring_context', [])
    recommended_measures = []
    measure_source = []
    applicable_condition = []
    evidence = []
    human_review_required = []

    for measure_type, keywords in MEASURE_KEYWORDS.items():
        matched = [
            row for row in (measure_rows + monitoring_rows)
            if any(k in (row.get('head', '') + row.get('tail', '') + row.get('evidence_text', '') + row.get('relation', '')) for k in keywords)
        ]
        if matched:
            row = matched[0]
            recommended_measures.append({
                'measure_type': measure_type,
                'measure': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
                'priority': row.get('priority', ''),
            })
            measure_source.append(row.get('source_file', ''))
            applicable_condition.append({
                'measure_type': measure_type,
                'condition': '基于图谱证据匹配当前工况',
            })
            evidence.append({
                'measure_type': measure_type,
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
            })
        elif any(measure_type.replace('控制', '') in str(r) for r in risk_result.get('confirmed_risks', [])):
            human_review_required.append(f'{measure_type} 缺少直接证据，仅建议人工复核。')

    if not recommended_measures:
        human_review_required.append('未检索到有证据支撑的正式措施建议。')

    return {
        'recommended_measures': recommended_measures,
        'measure_source': sorted(set([s for s in measure_source if s])),
        'applicable_condition': applicable_condition,
        'evidence': evidence,
        'human_review_required': sorted(set(human_review_required)),
    }
