// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 风险链补强候选 Cypher 脚本
// 生成时间: 2026-06-06T15:27:39.247942
// 用途: 为风险链条创建 RELATES_TO 关系（待人工审核后执行）
// 注意: 执行前请备份数据库

// 粉砂层 -[诱发风险]-> 涌水涌砂
// Priority: P1, Confidence: HIGH
// Evidence: 粉砂层地下水位较高，存在涌水涌砂风险，需注浆加固和降水处理...
MATCH (h:Entity {name: '粉砂层'})
MATCH (t:Entity {name: '涌水涌砂'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '粉砂层地下水位较高，存在涌水涌砂风险，需注浆加固和降水处理',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-001',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 高水位 -[诱发风险]-> 涌水涌砂
// Priority: P1, Confidence: HIGH
// Evidence: 地下水位较高区域施工存在涌水涌砂风险...
MATCH (h:Entity {name: '高水位'})
MATCH (t:Entity {name: '涌水涌砂'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '地下水位较高区域施工存在涌水涌砂风险',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-002',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 顶管施工 -[诱发风险]-> 地表沉降
// Priority: P1, Confidence: HIGH
// Evidence: 顶管施工会引起地表沉降，需进行沉降监测...
MATCH (h:Entity {name: '顶管施工'})
MATCH (t:Entity {name: '地表沉降'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '顶管施工会引起地表沉降，需进行沉降监测',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-003',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 顶管穿越 -[诱发风险]-> 管线变形
// Priority: P1, Confidence: HIGH
// Evidence: 顶管穿越管线附近存在管线变形风险...
MATCH (h:Entity {name: '顶管穿越'})
MATCH (t:Entity {name: '管线变形'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '顶管穿越管线附近存在管线变形风险',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-004',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 顶管穿越 -[诱发风险]-> 建筑物沉降
// Priority: P1, Confidence: HIGH
// Evidence: 顶管穿越建筑物附近存在建筑物沉降风险...
MATCH (h:Entity {name: '顶管穿越'})
MATCH (t:Entity {name: '建筑物沉降'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '顶管穿越建筑物附近存在建筑物沉降风险',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-005',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 顶管穿越河道 -[存在风险]-> 坍塌冒顶
// Priority: P1, Confidence: HIGH
// Evidence: 顶管上部河道存在坍塌冒顶风险...
MATCH (h:Entity {name: '顶管穿越河道'})
MATCH (t:Entity {name: '坍塌冒顶'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '存在风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '顶管上部河道存在坍塌冒顶风险',
    source_file: '东风一级干渠专项施工方案',
    candidate_id: 'RC-006',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 工作井深基坑 -[诱发风险]-> 支护结构破坏
// Priority: P1, Confidence: HIGH
// Evidence: 过大的变形将造成支护结构的破坏...
MATCH (h:Entity {name: '工作井深基坑'})
MATCH (t:Entity {name: '支护结构破坏'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '过大的变形将造成支护结构的破坏',
    source_file: '基坑专项施工方案',
    candidate_id: 'RC-007',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 注浆不足 -[诱发风险]-> 地面沉降
// Priority: P2, Confidence: MEDIUM
// Evidence: 注浆不足可能导致地面沉降...
MATCH (h:Entity {name: '注浆不足'})
MATCH (t:Entity {name: '地面沉降'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'MEDIUM',
    priority: 'P2',
    evidence_text: '注浆不足可能导致地面沉降',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-008',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 泥水压力异常 -[诱发风险]-> 工作面失稳
// Priority: P1, Confidence: HIGH
// Evidence: 泥水压力异常可能导致工作面失稳...
MATCH (h:Entity {name: '泥水压力异常'})
MATCH (t:Entity {name: '工作面失稳'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '泥水压力异常可能导致工作面失稳',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-009',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 顶进偏差 -[诱发风险]-> 管道变形
// Priority: P2, Confidence: MEDIUM
// Evidence: 顶进偏差可能导致管道变形...
MATCH (h:Entity {name: '顶进偏差'})
MATCH (t:Entity {name: '管道变形'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'MEDIUM',
    priority: 'P2',
    evidence_text: '顶进偏差可能导致管道变形',
    source_file: 'V4.0模拟数据',
    candidate_id: 'RC-010',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 监测超限 -[诱发风险]-> 沉降报警
// Priority: P1, Confidence: HIGH
// Evidence: 监测数据达到监测报警值的累计值...
MATCH (h:Entity {name: '监测超限'})
MATCH (t:Entity {name: '沉降报警'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '监测数据达到监测报警值的累计值',
    source_file: '基坑专项施工方案',
    candidate_id: 'RC-011',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);


// 邻近建筑 -[诱发风险]-> 不均匀沉降
// Priority: P1, Confidence: HIGH
// Evidence: 邻近建筑突发较大沉降、不均匀沉降或出现严重开裂...
MATCH (h:Entity {name: '邻近建筑'})
MATCH (t:Entity {name: '不均匀沉降'})
WHERE h IS NOT NULL AND t IS NOT NULL
CREATE (h)-[:RELATES_TO {
    relation_cn: '诱发风险',
    source: 'v42_risk_chain',
    confidence: 'HIGH',
    priority: 'P1',
    evidence_text: '邻近建筑突发较大沉降、不均匀沉降或出现严重开裂',
    source_file: '顶管专项施工方案',
    candidate_id: 'RC-012',
    created_at: '2026-06-06T15:27:39.247942',
    review_status: 'PENDING'
}]->(t);
