# -*- coding: utf-8 -*-
"""
V4.0 - V3.1 Adapter: llm_context_packager
Copied from v3_1_design_system_integration/services/llm_context_packager.py
"""
from typing import Dict, List


def _join_context(items: List[Dict], limit: int = 5) -> str:
    return '\n'.join([
        f"- [{item['priority']}] {item['head']} - {item['relation']} - {item['tail']} | 来源: {item['source_file']} | 证据: {item['evidence_text']}"
        for item in items[:limit]
    ]) or '无'


def package_llm_context(project_conditions: Dict, kg_result: Dict) -> Dict:
    kg_context = kg_result.get('kg_context', {})
    candidate_items = kg_result.get('candidate_items', [])
    confirmed_items = [item for section in kg_context.values() for item in section if not item.get('is_candidate')]
    need_review = [item for item in candidate_items if item.get('need_review')]
    evidence_list = kg_context.get('evidence_context', [])[:10]
    engineering_summary = (
        f"项目ID: {project_conditions.get('project_id', '')}; "
        f"任务类型: {project_conditions.get('task_type', '')}; "
        f"工程问题: {project_conditions.get('user_question', '')}"
    )
    prompt_ready_text = '\n'.join([
        '【工程条件摘要】', engineering_summary,
        '【P1/P2 高优先级知识】',
        _join_context([i for i in confirmed_items if i.get('priority') in ['P1', 'P2']], limit=8),
        '【设计约束】',
        _join_context(kg_context.get('standard_constraint_context', []), limit=6),
        '【风险点】',
        _join_context(kg_context.get('risk_context', []), limit=6),
        '【控制措施】',
        _join_context(kg_context.get('measure_context', []), limit=6),
        '【监测要求】',
        _join_context(kg_context.get('monitoring_context', []), limit=6),
        '【原文证据】',
        _join_context(evidence_list, limit=8),
        '【证据不足说明】',
        '; '.join(kg_result.get('limitations', [])) or '无',
        '【候选知识】',
        _join_context(candidate_items, limit=6),
        '【人工复核项】',
        _join_context(need_review, limit=6),
        '【图谱未覆盖内容】',
        '若上述分项为空，则表示当前图谱未提供足够覆盖，不得由模型自行编造。',
    ])
    return {
        'system_context': '你是顶管设计智能辅助系统中的知识增强模块，只能引用经知识图谱检索到的内容。',
        'engineering_context': engineering_summary,
        'kg_verified_knowledge': _join_context(confirmed_items, limit=12),
        'candidate_knowledge': _join_context(candidate_items, limit=8),
        'evidence_list': evidence_list,
        'human_review_required': need_review,
        'prompt_ready_text': prompt_ready_text,
    }
