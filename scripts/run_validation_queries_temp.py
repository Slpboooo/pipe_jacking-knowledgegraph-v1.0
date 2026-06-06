# -*- coding: utf-8 -*-
import json
from neo4j import GraphDatabase

PASSWORD = r"SObzR7WzHqoMFrj8e8O69ELs0jrH7arWSNpvKfE9XTQ"
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", PASSWORD))
queries = {}
with driver.session() as s:
    queries['counts'] = s.run("MATCH (n:Entity) WITH count(n) AS nodes MATCH ()-[r:RELATES_TO]->() RETURN nodes, count(r) AS rels").data()
    queries['top_entities'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-() RETURN n.name AS entity, count(r) AS degree ORDER BY degree DESC LIMIT 20").data()
    queries['relation_dist'] = s.run("MATCH ()-[r:RELATES_TO]->() RETURN r.relation_cn AS relation, count(*) AS count ORDER BY count DESC").data()
    queries['priority_dist'] = s.run("MATCH ()-[r:RELATES_TO]->() RETURN r.priority AS priority, count(*) AS count ORDER BY count DESC").data()
    queries['source_type_dist'] = s.run("MATCH ()-[r:RELATES_TO]->() RETURN r.source_type AS source_type, count(*) AS count ORDER BY count DESC").data()
    queries['dingguan'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '顶管' OR m.name CONTAINS '顶管' RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail LIMIT 15").data()
    queries['gongzuojing'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '工作井' OR m.name CONTAINS '工作井' RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail LIMIT 15").data()
    queries['diceng'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '地层' OR m.name CONTAINS '地层' RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail LIMIT 15").data()
    queries['chenjiang'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '沉降' OR m.name CONTAINS '沉降' RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail LIMIT 15").data()
    queries['zhujiang'] = s.run("MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity) WHERE n.name CONTAINS '注浆' OR m.name CONTAINS '注浆' RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail LIMIT 15").data()
    queries['path_risk'] = s.run("MATCH p=(n1:Entity)-[r1:RELATES_TO]->(n2:Entity)-[r2:RELATES_TO]->(n3:Entity) WHERE n1.name CONTAINS '地层' AND r1.relation_cn IN ['诱发风险','存在风险'] RETURN [x IN nodes(p) | x.name] AS nodes, [x IN relationships(p) | x.relation_cn] AS rels LIMIT 10").data()
    queries['path_monitor'] = s.run("MATCH p=(n1:Entity)-[r1:RELATES_TO]->(n2:Entity)-[r2:RELATES_TO]->(n3:Entity) WHERE (n1.name CONTAINS '周边' OR n1.name CONTAINS '环境' OR n1.name CONTAINS '建筑物') AND r2.relation_cn IN ['控制','监测','报警值','控制值'] RETURN [x IN nodes(p) | x.name] AS nodes, [x IN relationships(p) | x.relation_cn] AS rels LIMIT 10").data()
    queries['evidence'] = s.run("MATCH ()-[r:RELATES_TO]->() WHERE r.source_file <> '' OR r.evidence_text <> '' RETURN r.source_file AS source_file, r.chapter AS chapter, r.page AS page, r.evidence_text AS evidence_text, r.relation_cn AS relation LIMIT 10").data()
    queries['duplicate_nodes'] = s.run("MATCH (n:Entity) WITH n.name AS name, count(*) AS c WHERE c > 1 RETURN count(*) AS dup_names").data()
print(json.dumps(queries, ensure_ascii=False))
driver.close()
