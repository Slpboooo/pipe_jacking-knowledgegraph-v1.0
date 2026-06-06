# -*- coding: utf-8 -*-
"""
V4.0 - V3.1 Adapter: design_input_normalizer
Copied from v3_1_design_system_integration/adapters/design_input_normalizer.py
"""
import json
from pathlib import Path
from typing import Any, Dict

CONFIG = Path(__file__).parent / '..' / 'config' / 'synonym_mapping.json'
_SYN = {}
if CONFIG.exists():
    _SYN = json.loads(CONFIG.read_text(encoding='utf-8')).get('synonym_mapping', {})


def _normalize_value(value: Any):
    if isinstance(value, str):
        value = value.strip()
        return _SYN.get(value, value) if value else None
    if isinstance(value, list):
        normalized = [_normalize_value(item) for item in value]
        return [x for x in normalized if x not in (None, '', [], {})] or None
    if isinstance(value, dict):
        normalized = {k: _normalize_value(v) for k, v in value.items()}
        return {k: v for k, v in normalized.items() if v not in (None, '', [], {})} or None
    return value


def normalize_design_input(design_input: Dict) -> Dict:
    normalized = _normalize_value(design_input) or {}
    project_conditions = {
        'project_id': normalized.get('project_id', ''),
        'project_name': normalized.get('project_name', ''),
        'task_type': normalized.get('task_type', ''),
        'design_stage': normalized.get('design_stage', ''),
        'engineering_object': normalized.get('engineering_object', {}),
        'geology': normalized.get('geology', {}),
        'surrounding_environment': normalized.get('surrounding_environment', {}),
        'design_parameters': normalized.get('design_parameters', {}),
        'monitoring_focus': normalized.get('monitoring_focus', []),
        'user_question': normalized.get('user_question', ''),
    }
    return _normalize_value(project_conditions) or {}
