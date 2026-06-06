# -*- coding: utf-8 -*-
import os
from typing import Any, Dict, List
from neo4j import GraphDatabase

NEO4J_URI = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', 'password')


def _run_query(query: str, **params) -> List[Dict[str, Any]]:
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as session:
        rows = session.run(query, **params).data()
    driver.close()
    normalized = []
    for row in rows:
        normalized.append({
            'head': row.get('head', ''),
            'relation': row.get('relation_cn', row.get('relation', '')),
            'tail': row.get('tail', ''),
            'source_file': row.get('source_file', ''),
            'source_type': row.get('source_type_norm', row.get('source_type', '')),
            'priority': row.get('priority', ''),
            'category': row.get('category', ''),
            'evidence_text': row.get('evidence_text', ''),
            'confidence': row.get('confidence', None),
        })
    return normalized


def connect_neo4j() -> List[Dict[str, Any]]:
    return _run_query("MATCH (n:Entity) WITH count(n) AS nodes MATCH ()-[r:RELATES_TO]->() RETURN toString(nodes) AS head, '图谱统计' AS relation_cn, toString(count(r)) AS tail, '' AS source_file, '' AS source_type_norm, '' AS priority, '' AS category, '' AS evidence_text, 1.0 AS confidence")


def query_entity(entity_name: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE h.name CONTAINS $name OR t.name CONTAINS $name RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", name=entity_name)


def query_relation(relation_cn: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]->(t:Entity) WHERE r.relation_cn = $relation RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", relation=relation_cn)


def query_by_keyword(keyword: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE h.name CONTAINS $kw OR t.name CONTAINS $kw OR r.evidence_text CONTAINS $kw RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", kw=keyword)


def query_by_priority(priority: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE r.priority = $priority RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", priority=priority)


def query_by_source_type(source_type_norm: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE r.source_type_norm = $st RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", st=source_type_norm)


def query_evidence(keyword: str) -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> '' AND r.evidence_text CONTAINS $kw RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80", kw=keyword)


def query_pipejacking_crossing() -> List[Dict[str, Any]]:
    return query_relation('穿越')


def query_settlement_alarm() -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE h.name CONTAINS '沉降' OR t.name CONTAINS '沉降' OR r.relation_cn IN ['报警值','控制值'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80")


def query_grouting_measures() -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE h.name CONTAINS '注浆' OR t.name CONTAINS '注浆' OR r.relation_cn IN ['注浆压力','注浆量','采用措施','施工操作'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80")


def query_pipeline_protection() -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE any(k IN ['管线','燃气','污水','供水','电缆'] WHERE h.name CONTAINS k OR t.name CONTAINS k) RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80")


def query_standard_constraints() -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE r.relation_cn IN ['规范要求','强制要求','控制值','报警值'] RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 80")


def query_risk_paths() -> List[Dict[str, Any]]:
    return _run_query("MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity) WHERE any(k IN ['风险','危险','隐患','坍塌','塌方','沉降','隆起','涌水','涌砂','流砂','漏水','渗漏','失稳','变形','超限','报警','破坏','影响','安全','应急','抢险'] WHERE h.name CONTAINS k OR t.name CONTAINS k OR r.evidence_text CONTAINS k) RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail, r.source_file AS source_file, r.source_type_norm AS source_type_norm, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text, r.confidence AS confidence LIMIT 100")
