# -*- coding: utf-8 -*-
from typing import Dict, List
from services.kg_query_service import query_risk_paths, query_by_keyword


def identify_risks(payload: Dict) -> List[Dict]:
    keywords = payload.get('keywords', [])
    results = []
    for keyword in keywords:
        if keyword in ['风险', '危险', '隐患', '沉降']:
            results.extend(query_risk_paths())
        else:
            results.extend(query_by_keyword(keyword))
    seen = set()
    filtered = []
    for row in results:
        key = (row['head'], row['relation'], row['tail'], row['source_file'])
        if key not in seen and any(k in (row['head'] + row['tail'] + row['evidence_text']) for k in ['风险', '危险', '隐患', '沉降', '涌水', '涌砂', '失稳', '变形']):
            seen.add(key)
            filtered.append(row)
    return filtered[: payload.get('top_k', 20)]
