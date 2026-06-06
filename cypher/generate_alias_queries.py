#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第七步：别名感知查询 Cypher
"""

import os

output = """// V4.4 别名感知增强查询 Cypher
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
// 示例：查询 "该顶管" 的标准实体
MATCH (s:Entity {name: '该顶管'})-[r:ALIAS_OF]->(t:Entity)
RETURN s.name as alias, t.name as standard_entity;

// ============================================================
// 3. 查询某标准实体的所有别名
// ============================================================
// 示例：查询 "顶管" 的所有别名
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity {name: '顶管'})
RETURN s.name as alias, t.name as standard_entity;

// ============================================================
// 4. 查询带 ALIAS_OF 扩展的一跳关系
// ============================================================
// 示例：查询 "该顶管" 及其别名 "顶管" 的一跳关系
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity)
WHERE s.name = '该顶管'
MATCH (t)-[r2:RELATES_TO]->(e:Entity)
RETURN s.name as query_entity, t.name as standard_entity, 
       e.name as related_entity, r2.relation_cn as relation,
       r2.evidence_text as evidence;

// ============================================================
// 5. 查询 V4.3 创建的 ALIAS_OF（带审核信息）
// ============================================================
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
RETURN r.reviewer_name as reviewer, r.review_time as review_time,
       r.review_comment as comment, r.confidence as confidence,
       r.status as status
LIMIT 20;

// ============================================================
// 6. 查询带 reviewer_name / review_time / review_comment 的 ALIAS_OF
// ============================================================
MATCH ()-[r:ALIAS_OF]->()
WHERE r.reviewer_name IS NOT NULL
RETURN startNode(r).name as source, endNode(r).name as target,
       r.reviewer_name as reviewer, r.review_time as review_time,
       r.review_comment as comment
LIMIT 50;

// ============================================================
// 7. 查询别名扩展后可召回的 RELATES_TO
// ============================================================
// 步骤1：找到别名
MATCH (s:Entity)-[r:ALIAS_OF]->(t:Entity)
WITH collect({alias: s.name, standard: t.name}) as alias_pairs
UNWIND alias_pairs as pair
// 步骤2：查询别名指向的标准实体的一跳关系
MATCH (std:Entity {name: pair.standard})-[r:RELATES_TO]->(e:Entity)
RETURN pair.alias as source_alias, pair.standard as standard_entity,
       std.name as head, r.relation_cn as relation, e.name as tail,
       r.evidence_text as evidence, r.source_file as source,
       r.priority as priority
LIMIT 100;

// ============================================================
// 8. 查询原始 RELATES_TO 是否未被破坏
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.relation_cn IS NOT NULL 
  AND r.evidence_text IS NOT NULL
  AND r.source_file IS NOT NULL
RETURN count(r) as relates_to_count,
       count(DISTINCT r.relation_cn) as unique_relations,
       count(DISTINCT r.source_file) as unique_files;

// ============================================================
// 9. 查询某关键词的扩展查询结果
// ============================================================
// 示例：查询 "工作坑" 的扩展结果
MATCH (s:Entity)-[r:RELATES_TO]->(t:Entity)
WHERE s.name = '工作坑' 
   OR s.name = (MATCH (a:Entity {name: '工作坑'})-[al:ALIAS_OF]->(b:Entity) RETURN b.name)
RETURN s.name as head, r.relation_cn as relation, t.name as tail,
       r.evidence_text as evidence, r.source_file as source
UNION ALL
// 别名扩展部分
MATCH (a:Entity)-[al:ALIAS_OF]->(b:Entity {name: '工作坑'})
MATCH (b)-[r:RELATES_TO]->(t:Entity)
RETURN b.name as head, r.relation_cn as relation, t.name as tail,
       r.evidence_text as evidence, r.source_file as source;

"""

base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation/cypher"
os.makedirs(base, exist_ok=True)
path = os.path.join(base, 'alias_aware_queries.cypher')
with open(path, 'w', encoding='utf-8') as f:
    f.write(output)
print(f"Cypher 已生成: {path}")
