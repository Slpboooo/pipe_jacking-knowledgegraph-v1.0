# -*- coding: utf-8 -*-
from typing import Dict, List
from services.kg_query_service import query_grouting_measures, query_pipeline_protection, query_by_keyword


def recommend_measures(payload: Dict) -> List[Dict]:
    keywords = payload.get('keywords', [])
    results = []
    if '注浆' in keywords:
        results.extend(query_grouting_measures())
    if '管线' in keywords:
        results.extend(query_pipeline_protection())
    for keyword in keywords:
        results.extend(query_by_keyword(keyword))
    seen = set()
    measures = []
    for row in results:
        key = (row['head'], row['relation'], row['tail'], row['source_file'])
        if key not in seen and (row['relation'] in ['采用措施', '施工操作', '强制要求', '规范要求', '注浆压力', '注浆量']):
            seen.add(key)
            measures.append(row)
    return measures[: payload.get('top_k', 20)]
