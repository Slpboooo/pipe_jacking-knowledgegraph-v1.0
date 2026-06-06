# V2.2 运行命令记录

## 1. Neo4j 启动说明

确保 Neo4j 已启动且 Bolt 地址可访问：

- `bolt://localhost:7687`

## 2. 查询脚本运行命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/run_neo4j_queries.py
```

## 3. 图谱可视化脚本运行命令

```powershell
python scripts/generate_visualizations.py
```

## 4. 结果与报告检查

```powershell
# 查询结果
explorer query_results

# 图谱图片
explorer figures

# 报告
explorer reports
```

## 5. 如需重新导出 V2.2 材料

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/run_neo4j_queries.py
python scripts/generate_visualizations.py
```
