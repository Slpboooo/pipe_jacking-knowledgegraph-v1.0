# -*- coding: utf-8 -*-
"""
V4.0 - V3.2 Adapter: risk_joint_analysis_service
Copied from v3_2_design_assistant_joint_test/services/risk_joint_analysis_service.py
"""
from typing import Dict, List

RISK_PATTERNS = {
    '涌水涌砂': ['涌水', '涌砂', '流砂', '地下水', '承压水'],
    '工作面失稳': ['失稳', '坍塌', '塌方', '工作面'],
    '地表沉降': ['沉降', '地表'],
    '管线变形': ['管线', '燃气', '给水', '电缆', '变形'],
    '建筑物沉降或倾斜': ['建筑', '构筑物', '沉降', '倾斜'],
    '道路沉降': ['道路', '路面', '沉降'],
    '河道穿越风险': ['河道', '水体', '穿越'],
    '工作井支护风险': ['工作井', '接收井', '支护', '围护'],
    '注浆不足': ['注浆', '补浆'],
    '泥水压力异常': ['泥水压力', '压力'],
    '顶进偏差': ['顶进', '偏差', '坡度'],
    '监测超限': ['报警', '超限', '控制值'],
}


def _summarize_row(row: Dict, candidate: bool = False) -> Dict:
    return {
        'risk_name': row.get('tail') or row.get('head') or '需人工识别风险',
        'relation': row.get('relation', ''),
        'priority': row.get('priority', ''),
        'source_file': row.get('source_file', ''),
        'evidence_text': row.get('evidence_text', ''),
        'candidate': candidate,
    }


def analyze_joint_risks(design_input: Dict, kg_context: Dict, candidate_items: List[Dict]) -> Dict:
    risk_rows = kg_context.get('risk_context', [])
    confirmed_risks, candidate_risks = [], []
    risk_reasoning, evidence, human_review_required = [], [], []

    text_blob = ' '.join([
        str(design_input.get('user_question', '')),
        str(design_input.get('engineering_object', {})),
        str(design_input.get('geology', {})),
        str(design_input.get('surrounding_environment', {})),
    ])

    seen_confirmed = set()
    for category, keywords in RISK_PATTERNS.items():
        category_hit = any(k in text_blob for k in keywords)
        supporting = [r for r in risk_rows
                     if any(k in (r.get('head', '') + r.get('tail', '') + r.get('evidence_text', ''))
                            for k in keywords)]
        if supporting:
            row = supporting[0]
            key = (category, row.get('source_file', ''), row.get('evidence_text', ''))
            if key not in seen_confirmed:
                seen_confirmed.add(key)
                confirmed_risks.append({'risk_category': category, 'summary': _summarize_row(row, candidate=False)})
                risk_reasoning.append(f'{category}：存在图谱证据支撑。')
                evidence.append(_summarize_row(row, candidate=False))
        elif category_hit:
            candidate_risks.append({'risk_category': category, 'summary': 'candidate：由工况关键词触发，需人工复核'})
            human_review_required.append(f'{category} 仅由关键词触发，需人工复核')

    for item in candidate_items[:6]:
        candidate_risks.append({
            'risk_category': item.get('tail') or item.get('head') or '候选风险',
            'summary': _summarize_row(item, candidate=True),
        })
        human_review_required.append(f"候选风险需复核：{item.get('head', '')}-{item.get('relation', '')}-{item.get('tail', '')}")

    if not confirmed_risks:
        human_review_required.append('未检索到明确风险证据，需人工审查。')

    return {
        'confirmed_risks': confirmed_risks,
        'candidate_risks': candidate_risks,
        'risk_reasoning': risk_reasoning,
        'evidence': evidence,
        'human_review_required': sorted(set(human_review_required)),
    }
