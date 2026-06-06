// V4.1 审查结论回写 Neo4j 验证查询
// ============================================================
// 使用方式：在 Neo4j Browser 中粘贴执行，或通过 cypher-shell 执行

// ============================================================
// 1. 查询已写入 review_decision 的关系数量
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_decision IS NOT NULL
RETURN count(r) AS reviewed_relationship_count;

// ============================================================
// 2. 查询 final_status 分布
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.final_status IS NOT NULL
RETURN r.final_status AS final_status, count(r) AS count
ORDER BY count DESC;

// ============================================================
// 3. 查询 CONFIRMED 关系（已审查确认）
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.final_status = 'CONFIRMED'
RETURN r.head AS head, r.relation_cn AS relation, r.tail AS tail,
       r.source_file AS source_file, r.reviewer_name AS reviewer_name,
       r.review_time AS review_time
LIMIT 20;

// ============================================================
// 4. 查询 CANDIDATE 关系（候选知识）
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.final_status = 'CANDIDATE'
RETURN r.head AS head, r.relation_cn AS relation, r.tail AS tail,
       r.review_decision AS decision, r.reviewer_name AS reviewer
LIMIT 20;

// ============================================================
// 5. 查询 NEED_MORE_EVIDENCE 关系（需补充证据）
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.final_status = 'NEED_MORE_EVIDENCE'
RETURN r.head AS head, r.relation_cn AS relation, r.tail AS tail,
       r.review_comment AS comment, r.reviewer_name AS reviewer
LIMIT 20;

// ============================================================
// 6. 查询 reviewer_name 分布
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.reviewer_name IS NOT NULL
RETURN r.reviewer_name AS reviewer_name, count(r) AS reviewed_count
ORDER BY reviewed_count DESC;

// ============================================================
// 7. 查询 review_time 非空数量
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_time IS NOT NULL AND r.review_time <> ''
RETURN count(r) AS reviewed_with_timestamp;

// ============================================================
// 8. 查询 CandidateKnowledge 节点数量
// ============================================================
MATCH (n:CandidateKnowledge)
RETURN count(n) AS candidate_knowledge_count;

// ============================================================
// 9. 查询 CandidateKnowledge 与 Entity 的关联
// ============================================================
MATCH (n:CandidateKnowledge)
OPTIONAL MATCH (n)-[:RELATED_TO_ENTITY]->(e:Entity)
RETURN n.candidate_id AS candidate_id, n.content AS content,
       n.final_status AS status, e.name AS related_entity
LIMIT 20;

// ============================================================
// 10. 查询未写入原因统计
// ============================================================
MATCH (n:CandidateKnowledge)
RETURN n.final_status AS status, count(n) AS count
ORDER BY count DESC;

// ============================================================
// 11. 综合统计：审查覆盖率
// ============================================================
MATCH ()-[r:RELATES_TO]->()
WITH count(r) AS total_relationships,
     count(CASE WHEN r.review_decision IS NOT NULL THEN 1 END) AS reviewed_count,
     count(CASE WHEN r.final_status = 'CONFIRMED' THEN 1 END) AS confirmed_count,
     count(CASE WHEN r.final_status = 'CANDIDATE' THEN 1 END) AS candidate_count,
     count(CASE WHEN r.final_status = 'NEED_MORE_EVIDENCE' THEN 1 END) AS need_evidence_count
RETURN total_relationships, reviewed_count,
       round(reviewed_count * 100.0 / total_relationships, 2) AS review_coverage_pct,
       confirmed_count, candidate_count, need_evidence_count;

// ============================================================
// 12. 批量删除 CandidateKnowledge 节点（谨慎使用）
// ============================================================
// MATCH (n:CandidateKnowledge) DELETE n;

// ============================================================
// 13. 回滚 review 属性（谨慎使用）
// ============================================================
// MATCH ()-[r:RELATES_TO]->()
// WHERE r.review_source = 'V4.0_offline_batch_review'
// REMOVE r.review_decision, r.final_status, r.review_comment,
//        r.reviewer_name, r.reviewer_id, r.review_time,
//        r.review_source, r.review_batch_id, r.review_item_id,
//        r.reviewed, r.need_kg_update, r.need_llm_context_update,
//        r.need_design_parameter_update, r.match_confidence, r.match_strategy_used;
