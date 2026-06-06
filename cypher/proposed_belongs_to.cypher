// WARNING: This is candidate Cypher only.
// Do not execute before human review.

// V4.2 BELONGS_TO 候选关系 Cypher 脚本
// 生成时间: 2026-06-06T15:27:39.240565
// 用途: 为实体创建 BELONGS_TO 主题挂接关系（待人工审核后执行）
// 注意: 执行前请备份数据库

// 注浆压力 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '注浆压力'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-001',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 注浆加固 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '注浆加固'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-002',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 同步注浆 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '同步注浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-003',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 二次补浆 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '二次补浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-004',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 注浆 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '注浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-005',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 补浆 -> 注浆控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '补浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-08',
    candidate_id: 'TA-006',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 沉降报警值 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '沉降报警值'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-007',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 沉降监测 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '沉降监测'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-008',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 地表沉降 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '地表沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-009',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 沉降 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-010',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 监测 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '监测'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-011',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 监测点 -> 沉降监测主题
// Confidence: HIGH
MATCH (e:Entity {name: '监测点'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-07',
    candidate_id: 'TA-012',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 工作井 -> 工作井主题
// Confidence: HIGH
MATCH (e:Entity {name: '工作井'})
MERGE (t:Topic {topic_id: 'TOPIC-02', name: '工作井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-02',
    candidate_id: 'TA-013',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 工作坑 -> 工作井主题
// Confidence: HIGH
MATCH (e:Entity {name: '工作坑'})
MERGE (t:Topic {topic_id: 'TOPIC-02', name: '工作井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-02',
    candidate_id: 'TA-014',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 顶进井 -> 工作井主题
// Confidence: HIGH
MATCH (e:Entity {name: '顶进井'})
MERGE (t:Topic {topic_id: 'TOPIC-02', name: '工作井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-02',
    candidate_id: 'TA-015',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 接收井 -> 接收井主题
// Confidence: HIGH
MATCH (e:Entity {name: '接收井'})
MERGE (t:Topic {topic_id: 'TOPIC-03', name: '接收井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-03',
    candidate_id: 'TA-016',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 接收坑 -> 接收井主题
// Confidence: HIGH
MATCH (e:Entity {name: '接收坑'})
MERGE (t:Topic {topic_id: 'TOPIC-03', name: '接收井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-03',
    candidate_id: 'TA-017',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 粉砂层 -> 地层与水文主题
// Confidence: HIGH
MATCH (e:Entity {name: '粉砂层'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-04',
    candidate_id: 'TA-018',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 粉质粘土 -> 地层与水文主题
// Confidence: HIGH
MATCH (e:Entity {name: '粉质粘土'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-04',
    candidate_id: 'TA-019',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 地层 -> 地层与水文主题
// Confidence: HIGH
MATCH (e:Entity {name: '地层'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-04',
    candidate_id: 'TA-020',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 地下水 -> 地层与水文主题
// Confidence: HIGH
MATCH (e:Entity {name: '地下水'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-04',
    candidate_id: 'TA-021',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 燃气管线 -> 管线保护主题
// Confidence: HIGH
MATCH (e:Entity {name: '燃气管线'})
MERGE (t:Topic {topic_id: 'TOPIC-06', name: '管线保护主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-06',
    candidate_id: 'TA-022',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 既有管线 -> 管线保护主题
// Confidence: HIGH
MATCH (e:Entity {name: '既有管线'})
MERGE (t:Topic {topic_id: 'TOPIC-06', name: '管线保护主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-06',
    candidate_id: 'TA-023',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 管线 -> 管线保护主题
// Confidence: HIGH
MATCH (e:Entity {name: '管线'})
MERGE (t:Topic {topic_id: 'TOPIC-06', name: '管线保护主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-06',
    candidate_id: 'TA-024',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 管线保护 -> 管线保护主题
// Confidence: HIGH
MATCH (e:Entity {name: '管线保护'})
MERGE (t:Topic {topic_id: 'TOPIC-06', name: '管线保护主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-06',
    candidate_id: 'TA-025',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 强制要求 -> 规范约束主题
// Confidence: HIGH
MATCH (e:Entity {name: '强制要求'})
MERGE (t:Topic {topic_id: 'TOPIC-10', name: '规范约束主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-10',
    candidate_id: 'TA-026',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 规范要求 -> 规范约束主题
// Confidence: HIGH
MATCH (e:Entity {name: '规范要求'})
MERGE (t:Topic {topic_id: 'TOPIC-10', name: '规范约束主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-10',
    candidate_id: 'TA-027',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 禁止 -> 规范约束主题
// Confidence: HIGH
MATCH (e:Entity {name: '禁止'})
MERGE (t:Topic {topic_id: 'TOPIC-10', name: '规范约束主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-10',
    candidate_id: 'TA-028',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 顶管 -> 顶管主题
// Confidence: HIGH
MATCH (e:Entity {name: '顶管'})
MERGE (t:Topic {topic_id: 'TOPIC-01', name: '顶管主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-01',
    candidate_id: 'TA-029',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 泥水压力 -> 施工参数主题
// Confidence: HIGH
MATCH (e:Entity {name: '泥水压力'})
MERGE (t:Topic {topic_id: 'TOPIC-09', name: '施工参数主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-09',
    candidate_id: 'TA-030',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 顶进力 -> 施工参数主题
// Confidence: HIGH
MATCH (e:Entity {name: '顶进力'})
MERGE (t:Topic {topic_id: 'TOPIC-09', name: '施工参数主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-09',
    candidate_id: 'TA-031',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 顶进速度 -> 施工参数主题
// Confidence: HIGH
MATCH (e:Entity {name: '顶进速度'})
MERGE (t:Topic {topic_id: 'TOPIC-09', name: '施工参数主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-09',
    candidate_id: 'TA-032',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 涌水涌砂 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '涌水涌砂'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-033',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 工作面失稳 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '工作面失稳'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-034',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 地表沉降 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '地表沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-035',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 管线变形 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '管线变形'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-036',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 建筑物沉降 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '建筑物沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-037',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 道路沉降 -> 风险控制主题
// Confidence: HIGH
MATCH (e:Entity {name: '道路沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-11',
    candidate_id: 'TA-038',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 降水 -> 地层与水文主题
// Confidence: MEDIUM
MATCH (e:Entity {name: '降水'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'MEDIUM',
    topic_id: 'TOPIC-04',
    candidate_id: 'TA-039',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 建筑物 -> 周边环境主题
// Confidence: HIGH
MATCH (e:Entity {name: '建筑物'})
MERGE (t:Topic {topic_id: 'TOPIC-05', name: '周边环境主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-05',
    candidate_id: 'TA-040',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 道路 -> 周边环境主题
// Confidence: HIGH
MATCH (e:Entity {name: '道路'})
MERGE (t:Topic {topic_id: 'TOPIC-05', name: '周边环境主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-05',
    candidate_id: 'TA-041',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);


// 河道 -> 周边环境主题
// Confidence: HIGH
MATCH (e:Entity {name: '河道'})
MERGE (t:Topic {topic_id: 'TOPIC-05', name: '周边环境主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42_candidate',
    confidence: 'HIGH',
    topic_id: 'TOPIC-05',
    candidate_id: 'TA-042',
    created_at: '2026-06-06T15:27:39.240565',
    review_status: 'PENDING'
}]->(t);
