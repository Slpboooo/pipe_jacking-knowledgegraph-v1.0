// WARNING: Candidate Cypher only.
// Human review required before execution.
// This file was generated from real Neo4j candidate review.

// V4.2b reviewed ALIAS_OF 候选关系 Cypher
// 生成时间: 2026-06-06T15:43:09.643020
// 候选数量: 2
// 状态: VALID 或 NEED_MANUAL_REVIEW

// 该顶管 -> 顶管
// Validity: VALID, Confidence: MEDIUM
MATCH (s:Entity {name: '该顶管'})
MATCH (t:Entity {name: '顶管'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42b_reviewed',
    confidence: 'MEDIUM',
    validity: 'VALID',
    created_at: '2026-06-06T15:43:09.643020',
    review_status: 'PENDING'
}]->(t);


// 补浆 -> 注浆
// Validity: VALID, Confidence: HIGH
MATCH (s:Entity {name: '补浆'})
MATCH (t:Entity {name: '注浆'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    created_at: '2026-06-06T15:43:09.643020',
    review_status: 'PENDING'
}]->(t);
