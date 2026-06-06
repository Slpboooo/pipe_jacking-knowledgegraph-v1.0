# V2.1 运行命令记录

## 1. Neo4j 启动说明

- 使用 Neo4j Desktop 启动本地数据库，确保 `bolt://localhost:7687` 可用。
- 或使用社区版服务：
  - `neo4j start`
  - `neo4j status`

## 2. 创建约束命令

在 Neo4j Browser 执行：

```cypher
CREATE CONSTRAINT entity_name_unique IF NOT EXISTS
FOR (e:Entity)
REQUIRE e.name IS UNIQUE;

CREATE INDEX entity_name_index IF NOT EXISTS
FOR (e:Entity) ON (e.name);
```

## 3. Python 导入命令

PowerShell：

```powershell
$env:NEO4J_PASSWORD="password"
python scripts/import_triples_to_neo4j.py
```

## 4. 查询验证命令

在 Neo4j Browser 执行：

```cypher
// 节点与关系统计
MATCH (n:Entity)
WITH count(n) AS nodes
MATCH ()-[r:RELATES_TO]->()
RETURN nodes, count(r) AS relations;

// 关系类型分布
MATCH ()-[r:RELATES_TO]->()
RETURN r.relation_cn AS relation, count(*) AS count
ORDER BY count DESC;

// 顶管相关一跳关系
MATCH (n:Entity)-[r:RELATES_TO]-(m:Entity)
WHERE n.name CONTAINS "顶管" OR m.name CONTAINS "顶管"
RETURN n.name, r.relation_cn, m.name
LIMIT 25;
```

## 5. 图谱预览生成命令

若后续补充可视化：

```bash
python scripts/generate_graph_preview.py
```
