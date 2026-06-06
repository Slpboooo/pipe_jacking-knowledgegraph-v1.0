# Neo4j 连接检查报告

URI: bolt://localhost:7687
User: neo4j
密码来源: 环境变量 NEO4J_PASSWORD
密码长度: 43 字符

## 结果: 成功
节点总数: 2625

RELATES_TO 关系总数: 1366
带 source_unit_id 的关系: 1366
带 evidence_text 的关系: 1366
带 source_file 的关系: 1366

## 示例关系（前3条）
- source_unit_id: `V2-KU-003921`, source_file: `5.1联络线2穿越变电站顶管专项施工方案.doc`, evidence_text: `、施工用水主要包括生活用水、泥水平衡顶管机施工用水、工作井和接收井土体加固的泥浆护壁用水；`
- source_unit_id: `V2-KU-003921`, source_file: `5.1联络线2穿越变电站顶管专项施工方案.doc`, evidence_text: `、施工用水主要包括生活用水、泥水平衡顶管机施工用水、工作井和接收井土体加固的泥浆护壁用水；`
- source_unit_id: `V2-KU-003924`, source_file: `5.1联络线2穿越变电站顶管专项施工方案.doc`, evidence_text: `生活用水持续时间长，用水量小，可以利用蓄水池储存工作井和接收井降水时收集的地下水进行供给；`

## 结论
Neo4j 连接正常，可以继续执行回写验证。