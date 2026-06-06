// V2.1 Neo4j 约束与索引初始化

// 1. 创建唯一约束
CREATE CONSTRAINT entity_name_unique IF NOT EXISTS
FOR (e:Entity)
REQUIRE e.name IS UNIQUE;

// 2. 创建索引
CREATE INDEX entity_name_index IF NOT EXISTS
FOR (e:Entity) ON (e.name);

// 3. 查询节点数量
MATCH (n:Entity)
RETURN count(n) AS entity_count;

// 4. 查询关系数量
MATCH ()-[r:RELATES_TO]->()
RETURN count(r) AS relation_count;
