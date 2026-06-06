# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Any, Dict

CONFIG = Path(__file__).resolve().parents[1] / 'config' / 'field_mapping_config.json'
SYNONYMS = json.loads(CONFIG.read_text(encoding='utf-8')).get('synonym_mapping', {})


def _normalize_value(value: Any):
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return None
        return SYNONYMS.get(value, value)
    if isinstance(value, list):
        normalized = []
        for item in value:
            item = _normalize_value(item)
            if item not in [None, '', [], {}]:
                normalized.append(item)
        return normalized or None
    if isinstance(value, dict):
        normalized = {}
        for key, item in value.items():
            item = _normalize_value(item)
            if item not in [None, '', [], {}]:
                normalized[key] = item
        return normalized or None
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
