// V4.4 别名感知增强查询 Cypher
// 生成时间: 2026-06-06

// ============================================================
// 1. 查询所有 ALIAS_OF
// ============================================================
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity)
RETURN s.name as source_alias, t.name as target_standard, r.created_from as source
ORDER BY source;

// ============================================================
// 2. 查询某实体的标准实体（别名指向）
// ============================================================
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity)
WHERE s.name = '该顶管'
RETURN s.name as alias, t.name as standard_entity;

// ============================================================
// 3. 查询某标准实体的所有别名
// ============================================================
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity)
WHERE t.name = '顶管'
RETURN s.name as alias, t.name as standard_entity;

// ============================================================
// 4. 查询 V4.3 创建的 ALIAS_OF（带审核信息）
// ============================================================
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
RETURN r.reviewer_name as reviewer, r.review_time as review_time,
       r.review_comment as comment, r.confidence as confidence,
       r.status as status;

// ============================================================
// 5. 查询原始 RELATES_TO 是否未被破坏
// ============================================================
MATCH ()-[r:RELATES_TO]->()
RETURN count(r) as relates_to_count,
       count(DISTINCT r.relation_cn) as unique_relations,
       count(DISTINCT r.source_file) as unique_files;
