# -*- coding: utf-8 -*-
"""
V4.0 - V3.2 Adapter: design_parameter_completion_service
Copied from v3_2_design_assistant_joint_test/services/design_parameter_completion_service.py
"""
from typing import Dict, List

PARAMETER_RULES = [
    ('pipe_diameter', '管径'), ('pipe_material', '管材'), ('cover_depth', '覆土厚度'),
    ('buried_depth', '埋深'), ('jacking_length', '顶进长度'),
    ('working_shaft_depth', '工作井深度'), ('receiving_shaft_parameters', '接收井参数'),
    ('clear_distance', '水平净距'), ('vertical_clear_distance', '竖向净距'),
    ('pipe_segment_length', '管节长度'), ('joint_type', '接口形式'),
    ('support_type', '支护形式'), ('grouting_range', '注浆范围'),
    ('grouting_pressure', '注浆压力'), ('mud_pressure', '泥水压力'),
    ('jacking_speed', '顶进速度'), ('alarm_value', '沉降报警值'),
    ('allowable_value', '允许沉降值'), ('monitoring_frequency', '监测频率'),
]


def _flatten_evidence(rows: List[Dict], limit: int = 8) -> List[Dict]:
    return [
        {
            'parameter_hint': f"{item.get('head', '')}-{item.get('relation', '')}",
            'source_file': item.get('source_file', ''),
            'priority': item.get('priority', ''),
            'evidence_text': item.get('evidence_text', ''),
        }
        for item in rows[:limit]
        if item.get('source_file') and item.get('evidence_text')
    ]


def complete_design_parameters(design_input: Dict, kg_context: Dict) -> Dict:
    eng_obj = design_input.get('engineering_object', {})
    des_params = design_input.get('design_parameters', {})
    param_rows = kg_context.get('design_parameter_context', [])
    constraint_rows = kg_context.get('standard_constraint_context', [])
    evidence_rows = kg_context.get('evidence_context', [])

    missing_parameters = []
    need_human_review = []
    related_constraints = []

    for key, label in PARAMETER_RULES:
        value = eng_obj.get(key) or des_params.get(key)
        if not value:
            missing_parameters.append({
                'parameter_key': key,
                'parameter_name': label,
                'status': '需补充',
                'note': '图谱未提供明确数值',
            })
            need_human_review.append(f'{label} 需人工审查')

    for row in (param_rows + constraint_rows)[:10]:
        related_constraints.append({
            'constraint': f"{row.get('head', '')}-{row.get('relation', '')}-{row.get('tail', '')}",
            'source_file': row.get('source_file', ''),
            'priority': row.get('priority', ''),
            'note': '可参考相关证据',
        })

    return {
        'missing_parameters': missing_parameters,
        'related_constraints': related_constraints,
        'evidence': _flatten_evidence(evidence_rows),
        'need_human_review': sorted(set(need_human_review)),
    }
