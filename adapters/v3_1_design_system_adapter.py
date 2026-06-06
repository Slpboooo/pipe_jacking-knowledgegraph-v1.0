# -*- coding: utf-8 -*-
"""
V4.0 - V3.1 Adapter: design_system_adapter
Copied from v3_1_design_system_integration/adapters/design_system_adapter.py
"""
from adapters.v3_1_design_input_normalizer import normalize_design_input
from adapters.v3_1_kg_context_builder import build_kg_context
from adapters.v3_1_llm_context_packager import package_llm_context


def build_kg_augmented_design_context(design_input: dict) -> dict:
    project_conditions = normalize_design_input(design_input)
    kg_result = build_kg_context(project_conditions)
    llm_context = package_llm_context(project_conditions, kg_result)
    return {
        'project_id': kg_result.get('project_id', ''),
        'task_type': kg_result.get('task_type', ''),
        'kg_context': kg_result.get('kg_context', {}),
        'priority_summary': kg_result.get('priority_summary', {}),
        'candidate_items': kg_result.get('candidate_items', []),
        'limitations': kg_result.get('limitations', []),
        'prompt_ready_text': llm_context.get('prompt_ready_text', ''),
        'llm_context_package': llm_context,
        'normalized_project_conditions': project_conditions,
    }
