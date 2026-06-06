// V2.2 工程查询模板

// Q01 图谱总节点数和关系数
MATCH (n:Entity)
WITH count(n) AS nodes
MATCH ()-[r:RELATES_TO]->()
RETURN nodes, count(r) AS relations;

// Q02 relation_cn 关系类型分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.relation_cn AS relation_cn, count(*) AS count
ORDER BY count DESC;

// Q03 priority 优先级分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.priority AS priority, count(*) AS count
ORDER BY count DESC;

// Q04 source_type 来源资料分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.source_type AS source_type, count(*) AS count
ORDER BY count DESC;

// Q05 出现次数最多的前 30 个实体
MATCH (n:Entity)-[r:RELATES_TO]-()
RETURN n.name AS entity, count(r) AS degree
ORDER BY degree DESC
LIMIT 30;

// Q06 包含“顶管”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "顶管" OR m.name CONTAINS "顶管"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q07 包含“工作井”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "工作井" OR m.name CONTAINS "工作井"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q08 包含“接收井”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "接收井" OR m.name CONTAINS "接收井"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q09 包含“管道”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "管道" OR m.name CONTAINS "管道"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q10 包含“管节”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "管节" OR m.name CONTAINS "管节"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q11 包含“地层”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "地层" OR m.name CONTAINS "地层"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q12 包含“粉砂”“粉土”“粉质黏土”“淤泥”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE any(k IN ["粉砂", "粉土", "粉质黏土", "淤泥"] WHERE n.name CONTAINS k OR m.name CONTAINS k)
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q13 包含“地下水”“水位”“承压水”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE any(k IN ["地下水", "水位", "承压水"] WHERE n.name CONTAINS k OR m.name CONTAINS k)
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q14 包含“沉降”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "沉降" OR m.name CONTAINS "沉降"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q15 包含“注浆”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "注浆" OR m.name CONTAINS "注浆"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q16 包含“泥水压力”“土压力”“顶进力”“顶进速度”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE any(k IN ["泥水压力", "土压力", "顶进力", "顶进速度"] WHERE n.name CONTAINS k OR m.name CONTAINS k)
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q17 包含“管线”“燃气”“污水”“供水”“电缆”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE any(k IN ["管线", "燃气", "污水", "供水", "电缆"] WHERE n.name CONTAINS k OR m.name CONTAINS k)
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q18 包含“建筑物”“道路”“河道”“桥梁”的实体及一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE any(k IN ["建筑物", "道路", "河道", "桥梁"] WHERE n.name CONTAINS k OR m.name CONTAINS k)
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q19 所有 relation_cn = “穿越” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "穿越"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q20 所有 relation_cn = “采用措施” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "采用措施"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q21 所有 relation_cn = “控制” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "控制"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q22 所有 relation_cn = “报警值” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "报警值"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q23 所有 relation_cn = “强制要求” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "强制要求"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q24 所有 relation_cn = “禁止” 的关系
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.relation_cn = "禁止"
RETURN n.name AS head, r.relation_cn AS relation_cn, m.name AS tail
LIMIT 80;

// Q25 带 evidence_text 的三元组证据
MATCH (n:Entity)-[r:RELATES_TO]->(m:Entity)
WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> ""
RETURN n.name AS head,
       r.relation_cn AS relation_cn,
       m.name AS tail,
       r.source_file AS source_file,
       r.source_type AS source_type,
       r.priority AS priority,
       r.category AS category,
       r.evidence_text AS evidence_text
LIMIT 100;
