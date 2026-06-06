# -*- coding: utf-8 -*-
from typing import Dict, List
from services.kg_query_service import query_standard_constraints


def get_standard_constraints(payload: Dict) -> List[Dict]:
    rows = query_standard_constraints()
    keywords = payload.get('keywords', [])
    if not keywords:
        return rows[: payload.get('top_k', 20)]
    filtered = [r for r in rows if any(k in (r['head'] + r['tail'] + r['evidence_text']) for k in keywords)]
    return (filtered or rows)[: payload.get('top_k', 20)]
