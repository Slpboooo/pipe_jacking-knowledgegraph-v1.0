# -*- coding: utf-8 -*-
from typing import Dict, List
from services.kg_query_service import query_settlement_alarm, query_pipeline_protection, query_by_keyword


def get_monitoring_items(payload: Dict) -> List[Dict]:
    keywords = payload.get('keywords', [])
    rows = []
    rows.extend(query_settlement_alarm())
    if '管线' in keywords:
        rows.extend(query_pipeline_protection())
    for keyword in keywords:
        if keyword in ['沉降', '监测', '报警值', '工作井', '管线']:
            rows.extend(query_by_keyword(keyword))
    seen = set()
    filtered = []
    for row in rows:
        key = (row['head'], row['relation'], row['tail'], row['source_file'])
        if key not in seen and any(k in (row['head'] + row['tail'] + row['evidence_text'] + row['relation']) for k in ['监测', '沉降', '报警值', '控制值', '位移']):
            seen.add(key)
            filtered.append(row)
    return filtered[: payload.get('top_k', 20)]
