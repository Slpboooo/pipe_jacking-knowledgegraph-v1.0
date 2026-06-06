// WARNING: Candidate Cypher only.
// Human review required before execution.
// This file was generated from real Neo4j candidate review.

// V4.2b reviewed BELONGS_TO 候选关系 Cypher
// 生成时间: 2026-06-06T15:43:09.644027
// 候选数量: 11

// 注浆 -> 注浆控制主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '注浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-08',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 补浆 -> 注浆控制主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '补浆'})
MERGE (t:Topic {topic_id: 'TOPIC-08', name: '注浆控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-08',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 监测 -> 沉降监测主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '监测'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-07',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 监测点 -> 沉降监测主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '监测点'})
MERGE (t:Topic {topic_id: 'TOPIC-07', name: '沉降监测主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-07',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 工作井 -> 工作井主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '工作井'})
MERGE (t:Topic {topic_id: 'TOPIC-02', name: '工作井主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-02',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 管线 -> 管线保护主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '管线'})
MERGE (t:Topic {topic_id: 'TOPIC-06', name: '管线保护主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-06',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 顶管 -> 顶管主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '顶管'})
MERGE (t:Topic {topic_id: 'TOPIC-01', name: '顶管主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-01',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 顶进速度 -> 施工参数主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '顶进速度'})
MERGE (t:Topic {topic_id: 'TOPIC-09', name: '施工参数主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-09',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 道路沉降 -> 风险控制主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '道路沉降'})
MERGE (t:Topic {topic_id: 'TOPIC-11', name: '风险控制主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-11',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 降水 -> 地层与水文主题
// Validity: NEED_MANUAL_REVIEW, Confidence: MEDIUM
MATCH (e:Entity {name: '降水'})
MERGE (t:Topic {topic_id: 'TOPIC-04', name: '地层与水文主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'MEDIUM',
    validity: 'NEED_MANUAL_REVIEW',
    topic_id: 'TOPIC-04',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);


// 道路 -> 周边环境主题
// Validity: VALID, Confidence: HIGH
MATCH (e:Entity {name: '道路'})
MERGE (t:Topic {topic_id: 'TOPIC-05', name: '周边环境主题'})
WHERE e IS NOT NULL
CREATE (e)-[:BELONGS_TO {
    source: 'v42b_reviewed',
    confidence: 'HIGH',
    validity: 'VALID',
    topic_id: 'TOPIC-05',
    created_at: '2026-06-06T15:43:09.644027',
    review_status: 'PENDING'
}]->(t);
