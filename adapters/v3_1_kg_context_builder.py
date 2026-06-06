# -*- coding: utf-8 -*-
"""
V4.0 - V3.1 Adapter: kg_context_builder
Copied from v3_1_design_system_integration/services/kg_context_builder.py
Adapts to V4.0 by using relative imports within adapters/ directory.
"""
import sys
from pathlib import Path
from typing import Dict, List

# Try to use V3.1 original services via sys.path
_V3_ROOT = Path(__file__).resolve().parents[2].parent / 'v3_1_design_system_integration'
_V3_SVC = _V3_ROOT / 'services'

if _V3_SVC.exists():
    sys.path.insert(0, str(_V3_ROOT))
    try:
        from services.kg_query_service import query_by_keyword, query_entity
        from services.risk_identification_service import identify_risks
        from services.measure_recommendation_service import recommend_measures
        from services.standard_constraint_service import get_standard_constraints
        from services.monitoring_service import get_monitoring_items
        from services.evidence_service import build_evidence
        _HAS_V3 = True
    except ImportError:
        _HAS_V3 = False
else:
    _HAS_V3 = False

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
    for section in ['engineering_object', 'geology', 'surrounding_environment', 'design_parameters']:
        data = project_conditions.get(section, {})
        if isinstance(data, dict):
            for v in data.values():
                if isinstance(v, str) and v:
                    keywords.append(v)
                elif isinstance(v, list):
                    keywords.extend([x for x in v if x])
    keywords.extend(project_conditions.get('monitoring_focus', []))
    keywords.extend(TASK_KEYWORD_HINTS.get(project_conditions.get('task_type', ''), []))
    user_q = project_conditions.get('user_question', '')
    if user_q:
        keywords.append(user_q)
    seen, deduped = set(), []
    for kw in keywords:
        if kw and kw not in seen:
            seen.add(kw)
            deduped.append(kw)
    return deduped[:8]


def _to_context_rows(rows: List[Dict], candidate_relations=None) -> List[Dict]:
    candidate_relations = candidate_relations or ['影响', '诱发风险']
    return [
        {
            'head': r.get('head', ''),
            'relation': r.get('relation', ''),
            'tail': r.get('tail', ''),
            'priority': r.get('priority', ''),
            'source_file': r.get('source_file', ''),
            'evidence_text': r.get('evidence_text', ''),
            'confidence': r.get('confidence', ''),
            'source_type': r.get('source_type', ''),
            'is_candidate': r.get('relation', '') in candidate_relations,
            'need_review': r.get('relation', '') in candidate_relations,
        }
        for r in rows
        if r.get('evidence_text') and r.get('source_file')
    ]


def build_kg_context(project_conditions: Dict) -> Dict:
    if not _HAS_V3:
        return _mock_kg_context(project_conditions)

    keywords = _collect_keywords(project_conditions)
    payload = {
        'question': project_conditions.get('user_question', ''),
        'keywords': keywords,
        'scenario': project_conditions.get('task_type', ''),
        'top_k': 8,
    }

    general_rows = []
    for kw in keywords[:5]:
        general_rows.extend(query_entity(kw))
        general_rows.extend(query_by_keyword(kw))

    risk_rows = identify_risks(payload)
    measure_rows = recommend_measures(payload)
    standard_rows = get_standard_constraints(payload)
    monitoring_rows = get_monitoring_items(payload)
    design_rows = [r for r in general_rows
                   if any(k in (r.get('relation', '') + r.get('evidence_text', ''))
                          for k in ['控制值', '报警值', '注浆', '参数', '支护'])][:8]
    evidence_rows = build_evidence(general_rows + risk_rows + measure_rows + standard_rows + monitoring_rows, top_k=12)

    kg_context = {
        'risk_context': _to_context_rows(risk_rows),
        'measure_context': _to_context_rows(measure_rows),
        'standard_constraint_context': _to_context_rows(standard_rows),
        'monitoring_context': _to_context_rows(monitoring_rows),
        'design_parameter_context': _to_context_rows(design_rows),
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


def _mock_kg_context(project_conditions: Dict) -> Dict:
    """Fallback when V3.0 Neo4j services are unavailable."""
    project_id = project_conditions.get('project_id', '')
    task_type = project_conditions.get('task_type', '')
    user_q = project_conditions.get('user_question', '')
    geology = project_conditions.get('geology', {})
    surround = project_conditions.get('surrounding_environment', {})

    soil_layers = geology.get('soil_layers', [])
    has_finesand = any('粉砂' in s or '砂' in s for s in soil_layers)
    has_soft_soil = any('软土' in s or '淤泥' in s for s in soil_layers)
    has_high_water = '高' in str(geology.get('groundwater', '')) or '承压' in str(geology.get('confined_water', ''))

    pipelines = surround.get('pipelines', [])
    roads = surround.get('roads', [])
    rivers = surround.get('rivers', [])

    mock_risk_context = []
    if has_finesand and has_high_water:
        mock_risk_context.append({
            'head': '粉砂层', 'relation': '诱发风险', 'tail': '涌水涌砂',
            'priority': 'P1', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '粉砂层地下水位较高，存在涌水涌砂风险，需注浆加固和降水处理。',
            'confidence': 0.92, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    if pipelines:
        mock_risk_context.append({
            'head': '既有管线', 'relation': '诱发风险', 'tail': '管线变形',
            'priority': 'P2', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '邻近既有管线，存在管线变形风险，需加强监测和保护措施。',
            'confidence': 0.88, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    if roads:
        mock_risk_context.append({
            'head': '城市道路', 'relation': '诱发风险', 'tail': '道路沉降',
            'priority': 'P2', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '顶管下穿城市主干道，存在道路沉降风险，需严格控制沉降值。',
            'confidence': 0.85, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    if has_soft_soil:
        mock_risk_context.append({
            'head': '软土地层', 'relation': '诱发风险', 'tail': '工作面失稳',
            'priority': 'P1', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '软土地层工作面易失稳，需加强支护和变形监测。',
            'confidence': 0.90, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    if rivers:
        mock_risk_context.append({
            'head': '河道穿越', 'relation': '诱发风险', 'tail': '河道穿越风险',
            'priority': 'P1', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '顶管穿越河道，需防止河水渗入和河床沉降。',
            'confidence': 0.93, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    mock_risk_context.append({
        'head': '地表沉降', 'relation': '诱发风险', 'tail': '地表沉降',
        'priority': 'P2', 'source_file': '(离线批处理模拟数据)',
        'evidence_text': '顶管施工过程中需对地表沉降进行监测，沉降报警值30mm，控制值20mm。',
        'confidence': 0.91, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
    })

    mock_measure_context = []
    if has_finesand:
        mock_measure_context.append({
            'head': '注浆加固', 'relation': '防止', 'tail': '涌水涌砂',
            'priority': 'P1', 'source_file': '(离线批处理模拟数据)',
            'evidence_text': '粉砂层应进行注浆加固，注浆压力控制在0.3-0.5MPa。',
            'confidence': 0.90, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
        })
    mock_measure_context.append({
        'head': '监测', 'relation': '防止', 'tail': '沉降超限',
        'priority': 'P2', 'source_file': '(离线批处理模拟数据)',
        'evidence_text': '加密监测频率，及时反馈监测数据，报警值30mm。',
        'confidence': 0.88, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
    })

    mock_standard = [{
        'head': '沉降', 'relation': '控制值', 'tail': '20mm',
        'priority': 'P1', 'source_file': '(离线批处理模拟数据)',
        'evidence_text': '地表沉降控制值为20mm，报警值为30mm。',
        'confidence': 0.95, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
    }]

    mock_monitoring = [{
        'head': '地表沉降', 'relation': '监测要求', 'tail': '频率1次/d',
        'priority': 'P2', 'source_file': '(离线批处理模拟数据)',
        'evidence_text': '顶管施工期间，地表沉降监测频率不低于1次/d。',
        'confidence': 0.90, 'source_type': 'simulation', 'is_candidate': False, 'need_review': False,
    }]

    mock_design_params = [{
        'head': '工作井深度', 'relation': '参数', 'tail': '待补充',
        'priority': 'P3', 'source_file': '(离线批处理模拟数据)',
        'evidence_text': '工作井深度需根据设计确定，图谱未提供明确数值。',
        'confidence': 0.5, 'source_type': 'simulation', 'is_candidate': True, 'need_review': True,
    }]

    kg_context = {
        'risk_context': mock_risk_context,
        'measure_context': mock_measure_context,
        'standard_constraint_context': mock_standard,
        'monitoring_context': mock_monitoring,
        'design_parameter_context': mock_design_params,
        'evidence_context': mock_risk_context + mock_measure_context,
    }

    limitations = []
    if not any(kg_context.values()):
        limitations.append('Neo4j 图谱未返回可用证据（离线模式）。')
    candidate_items = [item for section in kg_context.values() for item in section if item['is_candidate']]
    priority_summary = {'P1': 0, 'P2': 0, 'P3': 0, 'P4': 0}
    for section in kg_context.values():
        for item in section:
            if item['priority'] in priority_summary:
                priority_summary[item['priority']] += 1

    return {
        'project_id': project_id,
        'task_type': task_type,
        'kg_context': kg_context,
        'priority_summary': priority_summary,
        'candidate_items': candidate_items,
        'limitations': limitations,
    }
