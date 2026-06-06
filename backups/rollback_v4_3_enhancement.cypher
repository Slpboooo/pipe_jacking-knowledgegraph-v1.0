// V4.3 增强写入回滚脚本
// 生成时间: 2026-06-06T16:07:42.382389
// 注意: 默认不执行回滚，仅生成脚本供紧急情况下使用

// 1. 删除 V4.3 创建的 ALIAS_OF 关系
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
DELETE r;

// 2. 删除 V4.3 创建的 BELONGS_TO 关系
MATCH ()-[r:BELONGS_TO]->()
WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
DELETE r;

// 3. 删除 V4.3 创建的 Topic 节点（如果没有其他关系）
MATCH (t:Topic)
WHERE NOT EXISTS(()-[]->(t)) AND NOT EXISTS((t)-[]->())
DELETE t;

// 4. 删除 V4.3 创建的 CandidateRiskChain 节点
MATCH (n:CandidateRiskChain)
WHERE n.created_from = 'V4.3_human_review_graph_enhancement'
DELETE n;

// 注意: 此脚本不删除任何原始 Entity 节点
// 注意: 此脚本不删除任何原始 RELATES_TO 关系
