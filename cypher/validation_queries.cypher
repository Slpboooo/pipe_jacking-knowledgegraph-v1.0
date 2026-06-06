// V2.1 查询验证脚本

// 1. 图谱总节点数和关系数
MATCH (n:Entity)
WITH count(n) AS nodes
MATCH ()-[r:RELATES_TO]->()
RETURN nodes, count(r) AS relations;

// 2. 出现次数最多的前 20 个实体
MATCH (n:Entity)-[r:RELATES_TO]-()
RETURN n.name AS entity, count(r) AS degree
ORDER BY degree DESC
LIMIT 20;

// 3. 关系类型 relation_cn 分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.relation_cn AS relation, count(*) AS count
ORDER BY count DESC;

// 4. priority 分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.priority AS priority, count(*) AS count
ORDER BY count DESC;

// 5. source_type 分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.source_type AS source_type, count(*) AS count
ORDER BY count DESC;

// 6. 包含“顶管”的实体及其一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "顶管" OR m.name CONTAINS "顶管"
RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail
LIMIT 25;

// 7. 包含“工作井”的实体及其一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "工作井" OR m.name CONTAINS "工作井"
RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail
LIMIT 25;

// 8. 包含“地层”的实体及其一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "地层" OR m.name CONTAINS "地层"
RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail
LIMIT 25;

// 9. 包含“沉降”的实体及其一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "沉降" OR m.name CONTAINS "沉降"
RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail
LIMIT 25;

// 10. 包含“注浆”的实体及其一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "注浆" OR m.name CONTAINS "注浆"
RETURN n.name AS head, r.relation_cn AS relation, m.name AS tail
LIMIT 25;

// 11. 查询“地层—风险—措施”路径（示例：地层-诱发风险-某措施）
MATCH p=(n1:Entity)-[r1:RELATES_TO]->(n2:Entity)-[r2:RELATES_TO]->(n3:Entity)
WHERE n1.name CONTAINS "地层"
  AND r1.relation_cn IN ["诱发风险", "存在风险"]
RETURN p
LIMIT 25;

// 12. 查询“周边环境—监测指标—控制措施”路径
MATCH p=(n1:Entity)-[r1:RELATES_TO]->(n2:Entity)-[r2:RELATES_TO]->(n3:Entity)
WHERE (n1.name CONTAINS "周边" OR n1.name CONTAINS "环境" OR n1.name CONTAINS "建筑物")
  AND r2.relation_cn IN ["控制", "监测", "报警值", "控制值"]
RETURN p
LIMIT 25;

// 13. 查询带 source_file、chapter、page、evidence_text 的关系证据
MATCH ()-[r:RELATES_TO]->()
WHERE r.source_file <> "" OR r.evidence_text <> ""
RETURN r.source_file AS source_file,
       r.chapter AS chapter,
       r.page AS page,
       r.evidence_text AS evidence_text,
       r.relation_cn AS relation
LIMIT 20;
