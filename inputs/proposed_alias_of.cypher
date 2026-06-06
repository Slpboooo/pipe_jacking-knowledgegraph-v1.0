// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 ALIAS_OF 候选关系 Cypher 脚本
// 生成时间: 2026-06-06T15:27:39.231758
// 用途: 为别名实体创建 ALIAS_OF 关系（待人工审核后执行）
// 注意: 执行前请备份数据库

// 坑井同义
// Confidence: HIGH
MATCH (s:Entity {name: '工作坑'})
MATCH (t:Entity {name: '工作井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '坑井同义',
    candidate_id: 'ALIAS-001',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 井类同义
// Confidence: HIGH
MATCH (s:Entity {name: '顶进井'})
MATCH (t:Entity {name: '工作井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '井类同义',
    candidate_id: 'ALIAS-002',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 坑井同义
// Confidence: HIGH
MATCH (s:Entity {name: '接收坑'})
MATCH (t:Entity {name: '接收井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '坑井同义',
    candidate_id: 'ALIAS-003',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 土质术语统一
// Confidence: HIGH
MATCH (s:Entity {name: '粉质粘土'})
MATCH (t:Entity {name: '粉质黏土'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '土质术语统一',
    candidate_id: 'ALIAS-004',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 观测监测统一
// Confidence: HIGH
MATCH (s:Entity {name: '沉降观测'})
MATCH (t:Entity {name: '沉降监测'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '观测监测统一',
    candidate_id: 'ALIAS-005',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 管线保护语义扩展
// Confidence: MEDIUM
MATCH (s:Entity {name: '管线保护'})
MATCH (t:Entity {name: '既有管线保护'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '管线保护语义扩展',
    candidate_id: 'ALIAS-006',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 指代消解
// Confidence: MEDIUM
MATCH (s:Entity {name: '该顶管'})
MATCH (t:Entity {name: '顶管'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '指代消解',
    candidate_id: 'ALIAS-007',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 指代消解
// Confidence: MEDIUM
MATCH (s:Entity {name: '该工作井'})
MATCH (t:Entity {name: '工作井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '指代消解',
    candidate_id: 'ALIAS-008',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 指代消解
// Confidence: MEDIUM
MATCH (s:Entity {name: '该接收井'})
MATCH (t:Entity {name: '接收井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '指代消解',
    candidate_id: 'ALIAS-009',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 指代消解
// Confidence: MEDIUM
MATCH (s:Entity {name: '该管道'})
MATCH (t:Entity {name: '管道'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '指代消解',
    candidate_id: 'ALIAS-010',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 注浆操作变体
// Confidence: HIGH
MATCH (s:Entity {name: '补浆'})
MATCH (t:Entity {name: '注浆'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '注浆操作变体',
    candidate_id: 'ALIAS-011',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 注浆时机变体
// Confidence: HIGH
MATCH (s:Entity {name: '同步注浆'})
MATCH (t:Entity {name: '注浆'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '注浆时机变体',
    candidate_id: 'ALIAS-012',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 注浆操作变体
// Confidence: HIGH
MATCH (s:Entity {name: '二次补浆'})
MATCH (t:Entity {name: '注浆'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '注浆操作变体',
    candidate_id: 'ALIAS-013',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 沉降主题统一
// Confidence: HIGH
MATCH (s:Entity {name: '地表沉降'})
MATCH (t:Entity {name: '沉降'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '沉降主题统一',
    candidate_id: 'ALIAS-014',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 监测是沉降的子概念
// Confidence: MEDIUM
MATCH (s:Entity {name: '沉降监测'})
MATCH (t:Entity {name: '沉降'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '监测是沉降的子概念',
    candidate_id: 'ALIAS-015',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 沉降相关参数
// Confidence: MEDIUM
MATCH (s:Entity {name: '沉降报警值'})
MATCH (t:Entity {name: '沉降'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '沉降相关参数',
    candidate_id: 'ALIAS-016',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 管线类型统一
// Confidence: HIGH
MATCH (s:Entity {name: '燃气管线'})
MATCH (t:Entity {name: '管线'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'HIGH',
    reason: '管线类型统一',
    candidate_id: 'ALIAS-017',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 管线限定统一
// Confidence: MEDIUM
MATCH (s:Entity {name: '既有管线'})
MATCH (t:Entity {name: '管线'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '管线限定统一',
    candidate_id: 'ALIAS-018',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);


// 工作坑即顶进井
// Confidence: MEDIUM
MATCH (s:Entity {name: '工作坑'})
MATCH (t:Entity {name: '顶进井'})
WHERE s IS NOT NULL AND t IS NOT NULL
CREATE (s)-[:ALIAS_OF {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    reason: '工作坑即顶进井',
    candidate_id: 'ALIAS-019',
    created_at: '2026-06-06T15:27:39.231758',
    review_status: 'PENDING'
}]->(t);
