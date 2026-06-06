# -*- coding: utf-8 -*-
"""
V4.0 - V3.3 Adapter: monitoring_requirements_service
Generates monitoring requirements based on kg_context for V4.0 batch pipeline.
"""
from typing import Dict, List


def get_monitoring_requirements(kg_context: Dict) -> Dict:
    monitoring_rows = kg_context.get('monitoring_context', [])
    risk_rows = kg_context.get('risk_context', [])
    recommended = []
    human_review_required = []
    evidence = []

    for row in monitoring_rows:
        if row.get('source_file'):
            recommended.append({
                'monitoring_item': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
                'priority': row.get('priority', ''),
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
            })
            evidence.append({
                'item': row.get('head', ''),
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
            })

    risk_keywords = ['沉降', '变形', '位移', '涌水', '压力']
    for risk in risk_rows:
        content = risk.get('head', '') + risk.get('tail', '') + risk.get('evidence_text', '')
        if any(k in content for k in risk_keywords):
            if not any(r.get('head', '') == risk.get('head', '') for r in recommended):
                recommended.append({
                    'monitoring_item': f"风险监测: {risk.get('head', '')}-{risk.get('relation', '')}",
                    'priority': risk.get('priority', 'P2'),
                    'source_file': risk.get('source_file', ''),
                    'evidence_text': risk.get('evidence_text', ''),
                })

    if not recommended:
        human_review_required.append('未检索到监测要求证据，需人工补充。')

    return {
        'recommended_monitoring': recommended,
        'evidence': evidence,
        'human_review_required': sorted(set(human_review_required)),
    }


def get_standard_constraints(kg_context: Dict) -> Dict:
    standard_rows = kg_context.get('standard_constraint_context', [])
    recommended = []
    human_review_required = []
    evidence = []

    for row in standard_rows:
        if row.get('source_file'):
            recommended.append({
                'constraint': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
                'priority': row.get('priority', ''),
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
            })
            evidence.append({
                'constraint': row.get('head', ''),
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
            })

    if not recommended:
        human_review_required.append('未检索到规范约束证据，需人工补充。')

    return {
        'recommended_constraints': recommended,
        'evidence': evidence,
        'human_review_required': sorted(set(human_review_required)),
    }
