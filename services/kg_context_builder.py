# -*- coding: utf-8 -*-
from typing import Dict, List
from services.kg_query_service import query_by_keyword, query_entity
from services.risk_identification_service import identify_risks
from services.measure_recommendation_service import recommend_measures
from services.standard_constraint_service import get_standard_constraints
from services.monitoring_service import get_monitoring_items
from services.evidence_service import build_evidence

TASK_KEYWORD_HINTS = {
    'DESIGN_PARAMETER_COMPLETION': ['参数', '控制值', '报警值', '注浆'],
    'RISK_IDENTIFICATION': ['风险', '沉降', '变形', '涌水', '涌砂'],
    'MEASURE_RECOMMENDATION': ['措施', '注浆', '保护', '支护'],
    'STANDARD_CONSTRAINT_CHECK': ['规范要求', '强制要求', '报警值', '控制值'],
    'MONITORING_REQUIREMENT_RETRIEVAL': ['监测', '沉降', '报警值', '位移'],
    'COMPREHENSIVE_DESIGN_ASSISTANCE': ['风险', '措施', '规范要求', '监测', '注浆'],
}


def _collect_keywords(project_conditions: Dict) -> List[str]:
    keywords = []
    engineering_object = project_conditions.get('engineering_object', {})
    geology = project_conditions.get('geology', {})
    surrounding = project_conditions.get('surrounding_environment', {})
    design_parameters = project_conditions.get('design_parameters', {})
    for value in engineering_object.values():
        if isinstance(value, str) and value:
            keywords.append(value)
    for value in geology.values():
        if isinstance(value, str) and value:
            keywords.append(value)
        elif isinstance(value, list):
            keywords.extend([v for v in value if v])
    for value in surrounding.values():
        if isinstance(value, list):
            keywords.extend([v for v in value if v])
    for value in design_parameters.values():
        if isinstance(value, str) and value:
            keywords.append(value)
    keywords.extend(project_conditions.get('monitoring_focus', []))
    keywords.extend(TASK_KEYWORD_HINTS.get(project_conditions.get('task_type', ''), []))
    user_question = project_conditions.get('user_question', '')
    if user_question:
        keywords.append(user_question)
    deduped = []
    seen = set()
    for kw in keywords:
        if kw and kw not in seen:
            seen.add(kw)
            deduped.append(kw)
    return deduped[:8]


def _to_context_rows(rows: List[Dict], candidate_relations=None) -> List[Dict]:
    candidate_relations = candidate_relations or ['影响', '诱发风险']
    normalized = []
    for row in rows:
        if row.get('evidence_text') and row.get('source_file'):
            normalized.append({
                'head': row.get('head', ''),
                'relation': row.get('relation', ''),
                'tail': row.get('tail', ''),
                'priority': row.get('priority', ''),
                'source_file': row.get('source_file', ''),
                'evidence_text': row.get('evidence_text', ''),
                'confidence': row.get('confidence', ''),
                'source_type_norm': row.get('source_type', row.get('source_type_norm', '')),
                'is_candidate': row.get('relation', '') in candidate_relations,
                'need_review': row.get('relation', '') in candidate_relations,
            })
    return normalized


def build_kg_context(project_conditions: Dict) -> Dict:
    keywords = _collect_keywords(project_conditions)
    payload = {
        'question': project_conditions.get('user_question', ''),
        'keywords': keywords,
        'scenario': project_conditions.get('task_type', ''),
        'top_k': 8,
    }
    general_rows = []
    for keyword in keywords[:5]:
        general_rows.extend(query_entity(keyword))
        general_rows.extend(query_by_keyword(keyword))
    risk_rows = identify_risks(payload)
    measure_rows = recommend_measures(payload)
    standard_rows = get_standard_constraints(payload)
    monitoring_rows = get_monitoring_items(payload)
    design_parameter_rows = [
        r for r in general_rows
        if any(k in (r['relation'] + r['evidence_text']) for k in ['控制值', '报警值', '注浆', '参数', '支护'])
    ][:8]
    evidence_rows = build_evidence(general_rows + risk_rows + measure_rows + standard_rows + monitoring_rows, top_k=12)

    kg_context = {
        'risk_context': _to_context_rows(risk_rows),
        'measure_context': _to_context_rows(measure_rows),
        'standard_constraint_context': _to_context_rows(standard_rows),
        'monitoring_context': _to_context_rows(monitoring_rows),
        'design_parameter_context': _to_context_rows(design_parameter_rows),
        'evidence_context': _to_context_rows(evidence_rows),
    }
    candidate_items = [item for section in kg_context.values() for item in section if item['is_candidate']]
    limitations = []
    if not any(kg_context.values()):
        limitations.append('Neo4j 图谱未返回可用证据。')
    for section_name, section_rows in kg_context.items():
        if not section_rows:
            limitations.append(f'{section_name} 未检索到足够结果。')
    priority_summary = {'P1': 0, 'P2': 0, 'P3': 0, 'P4': 0}
    for section in kg_context.values():
        for item in section:
            if item['priority'] in priority_summary:
                priority_summary[item['priority']] += 1
    return {
        'project_id': project_conditions.get('project_id', ''),
        'task_type': project_conditions.get('task_type', ''),
        'kg_context': kg_context,
        'priority_summary': priority_summary,
        'candidate_items': candidate_items,
        'limitations': limitations,
    }
