// V2.3 工程问题查询模板

// E01 某个顶管相关实体的一跳关系
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE h.name CONTAINS "顶管" OR t.name CONTAINS "顶管"
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E02 顶管穿越了哪些对象
MATCH (h:Entity)-[r:RELATES_TO]->(t:Entity)
WHERE r.relation_cn = "穿越" AND (h.name CONTAINS "顶管" OR t.name CONTAINS "顶管")
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E03 工作井采用了哪些支护或施工措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE (h.name CONTAINS "工作井" OR t.name CONTAINS "工作井")
  AND (r.relation_cn IN ["采用措施", "施工操作", "强制要求", "规范要求"]
       OR h.name CONTAINS "支护" OR t.name CONTAINS "支护"
       OR h.name CONTAINS "支撑" OR t.name CONTAINS "支撑")
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E04 接收井相关参数和措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE h.name CONTAINS "接收井" OR t.name CONTAINS "接收井"
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E05 地层相关风险和控制措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE (h.name CONTAINS "地层" OR t.name CONTAINS "地层" OR h.name CONTAINS "粉土" OR t.name CONTAINS "粉土" OR h.name CONTAINS "粉砂" OR t.name CONTAINS "粉砂")
  AND (r.relation_cn IN ["诱发风险", "存在风险", "影响", "采用措施", "控制值", "报警值"])
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E06 地下水、水位、承压水相关控制措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE any(k IN ["地下水", "水位", "承压水"] WHERE h.name CONTAINS k OR t.name CONTAINS k)
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E07 沉降相关报警值、控制值、监测措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE (h.name CONTAINS "沉降" OR t.name CONTAINS "沉降")
   OR r.relation_cn IN ["报警值", "控制值", "规范要求", "强制要求"]
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E08 注浆相关参数、措施和施工操作
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE h.name CONTAINS "注浆" OR t.name CONTAINS "注浆" OR r.relation_cn IN ["注浆压力", "注浆量", "采用措施", "施工操作"]
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E09 管线相关保护措施和监测要求
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE any(k IN ["管线", "燃气", "污水", "供水", "电缆"] WHERE h.name CONTAINS k OR t.name CONTAINS k)
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E10 河道/水体穿越相关措施
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE any(k IN ["河道", "河", "水体", "水"] WHERE h.name CONTAINS k OR t.name CONTAINS k)
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E11 规范要求约束了哪些参数
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE r.relation_cn IN ["规范要求", "强制要求", "控制值", "报警值"]
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E12 强制要求和禁止性规定
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE r.relation_cn IN ["强制要求", "禁止"]
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E13 P1 高优先级知识查询
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE r.priority = "P1"
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E14 P2 核心设计边界知识查询
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE r.priority = "P2"
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 80;

// E15 带 evidence_text 的证据追溯查询
MATCH (h:Entity)-[r:RELATES_TO]-(t:Entity)
WHERE r.evidence_text IS NOT NULL AND trim(r.evidence_text) <> ""
RETURN h.name AS head, r.relation_cn AS relation_cn, t.name AS tail,
       r.source_file AS source_file, r.source_type_norm AS source_type_norm,
       r.priority AS priority, r.category AS category,
       r.evidence_text AS evidence_text, r.confidence AS confidence
LIMIT 100;
