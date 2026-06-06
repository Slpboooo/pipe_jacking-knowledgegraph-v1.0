# -*- coding: utf-8 -*-
import csv
import json
import os
from pathlib import Path
from typing import List, Dict
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "query_results"
OUT.mkdir(parents=True, exist_ok=True)

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "password")

QUERIES = [
    ("query_01_graph_count", "MATCH (n:Entity) WITH count(n) AS nodes MATCH ()-[r:RELATES_TO]->() RETURN nodes, count(r) AS relations"),
    ("query_02_relation_distribution", "MATCH ()-[r:RELATES_TO]->() RETURN r.relation_cn AS relation_cn, count(*) AS count ORDER BY count DESC"),
    ("query_03_priority_distribution", "MATCH ()-[r:RELATES_TO]->() RETURN r.priority AS priority, count(*) AS count ORDER BY count DESC"),
    ("query_04_source_type_distribution", "MATCH ()-[r:RELATES_TO]->() RETURN r.source_type AS source_type, count(*) AS count ORDER BY count DESC"),
    ("query_05_top_entities", "MATCH (n:Entity)-[r:RELATES_TO]-() RETURN n.name AS entity, count(r) AS degree ORDER BY degree DESC LIMIT 30"),
    ("query_06_pipejacking_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '顶管' OR m.name CONTAINS '顶管' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_07_working_shaft_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '工作井' OR m.name CONTAINS '工作井' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_08_receiving_shaft_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '接收井' OR m.name CONTAINS '接收井' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_09_pipeline_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '管道' OR m.name CONTAINS '管道' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_10_pipe_segment_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '管节' OR m.name CONTAINS '管节' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_11_geology_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '地层' OR m.name CONTAINS '地层' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_12_soil_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE any(k IN ['粉砂', '粉土', '粉质黏土', '淤泥'] WHERE n.name CONTAINS k OR m.name CONTAINS k) RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_13_groundwater_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE any(k IN ['地下水', '水位', '承压水'] WHERE n.name CONTAINS k OR m.name CONTAINS k) RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_14_settlement_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '沉降' OR m.name CONTAINS '沉降' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_15_grouting_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '注浆' OR m.name CONTAINS '注浆' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_16_parameter_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE any(k IN ['泥水压力', '土压力', '顶进力', '顶进速度'] WHERE n.name CONTAINS k OR m.name CONTAINS k) RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_17_utility_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE any(k IN ['管线', '燃气', '污水', '供水', '电缆'] WHERE n.name CONTAINS k OR m.name CONTAINS k) RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_18_surrounding_entities", "MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE any(k IN ['建筑物', '道路', '河道', '桥梁'] WHERE n.name CONTAINS k OR m.name CONTAINS k) RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_19_crossing_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '穿越' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_20_measure_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '采用措施' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_21_control_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '控制' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_22_alarm_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '报警值' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_23_mandatory_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '强制要求' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_24_forbidden_relations", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.relation_cn = '禁止' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail LIMIT 80"),
    ("query_25_evidence_triples", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> '' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail, r.source_file AS source_file, r.source_type AS source_type, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text LIMIT 100"),
    ("query_26_evidence_sample_50", "MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity) WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> '' RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail, r.source_file AS source_file, r.source_type AS source_type, r.priority AS priority, r.category AS category, r.evidence_text AS evidence_text LIMIT 50"),
]

PATH_QUERIES = [
    ("path_01_pipejacking_geology", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE (a.name CONTAINS '顶管' OR b.name CONTAINS '顶管') AND (a.name CONTAINS '地层' OR b.name CONTAINS '地层' OR a.name CONTAINS '粉砂' OR b.name CONTAINS '粉砂' OR a.name CONTAINS '粉土' OR b.name CONTAINS '粉土' OR a.name CONTAINS '粉质黏土' OR b.name CONTAINS '粉质黏土' OR a.name CONTAINS '淤泥' OR b.name CONTAINS '淤泥') RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_02_pipejacking_environment", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE (a.name CONTAINS '顶管' OR b.name CONTAINS '顶管') AND any(k IN ['建筑物','道路','河道','桥梁','周边','环境'] WHERE a.name CONTAINS k OR b.name CONTAINS k) RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_03_geology_risk", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE (a.name CONTAINS '地层' OR b.name CONTAINS '地层') OR any(k IN ['粉砂','粉土','粉质黏土','淤泥'] WHERE a.name CONTAINS k OR b.name CONTAINS k) RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_04_risk_measure", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE any(k IN ['风险','沉降','变形','突涌','渗漏'] WHERE a.name CONTAINS k OR b.name CONTAINS k) OR r.relation_cn IN ['控制','控制值','采用措施','强制要求'] RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_05_parameter_monitoring", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE any(k IN ['泥水压力','土压力','顶进力','顶进速度'] WHERE a.name CONTAINS k OR b.name CONTAINS k) OR any(k IN ['监测','水位','沉降','位移'] WHERE a.name CONTAINS k OR b.name CONTAINS k) RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_06_standard_design", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE r.relation_cn IN ['规范要求','强制要求','控制值','报警值'] RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_07_shaft_support_measure", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE (a.name CONTAINS '工作井' OR b.name CONTAINS '工作井') OR any(k IN ['支护','支撑','围檩','钢板桩'] WHERE a.name CONTAINS k OR b.name CONTAINS k) RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_08_pipeline_protection_monitoring", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE any(k IN ['管线','燃气','污水','供水','电缆'] WHERE a.name CONTAINS k OR b.name CONTAINS k) OR any(k IN ['保护','监测','沉降','位移'] WHERE a.name CONTAINS k OR b.name CONTAINS k) RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_09_waterbody_crossing_control", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE any(k IN ['河道','河','水体','水'] WHERE a.name CONTAINS k OR b.name CONTAINS k) OR r.relation_cn IN ['穿越','采用措施','控制'] RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
    ("path_10_settlement_alarm_control", "MATCH (a:Entity)-[r:RELATES_TO]-(b:Entity) WHERE (a.name CONTAINS '沉降' OR b.name CONTAINS '沉降') OR r.relation_cn IN ['报警值','控制','控制值','采用措施'] RETURN a.name AS head, r.relation_cn AS relation_cn, b.name AS tail LIMIT 50"),
]

def write_csv(rows: List[Dict], path: Path):
    if not rows:
        with open(path, 'w', encoding='utf-8-sig', newline='') as f:
            f.write('no_data\n')
        return
    fieldnames = list(rows[0].keys())
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def write_json(rows: List[Dict], path: Path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    summary = []
    with driver.session() as session:
        for name, query in QUERIES + PATH_QUERIES:
            rows = session.run(query).data()
            write_csv(rows, OUT / f"{name}.csv")
            write_json(rows, OUT / f"{name}.json")
            summary.append({"query_name": name, "rows": len(rows), "hit": int(len(rows) > 0)})
    write_csv(summary, OUT / "query_execution_summary.csv")
    write_json(summary, OUT / "query_execution_summary.json")
    driver.close()
    print(f"Saved {len(summary)} query result sets to {OUT}")

if __name__ == '__main__':
    main()
