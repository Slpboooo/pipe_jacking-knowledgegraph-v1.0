// V4.5 回滚脚本
// 生成时间: 2026-06-06T16:22:44.086602
// 注意: 默认不执行回滚

// 删除 V4.5 创建的 ALIAS_OF
MATCH ()-[r:ALIAS_OF]->()
WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter'
DELETE r;

// 删除 V4.5 创建的 BELONGS_TO
MATCH ()-[r:BELONGS_TO]->()
WHERE r.created_from = 'V4.5_topic_attachment_writeback_adapter'
DELETE r;

// 删除无其他关系的 Topic 节点
MATCH (t:Topic)
WHERE NOT EXISTS(()-[]->(t)) AND NOT EXISTS((t)-[]->())
DELETE t;
