# V4.2b 真实 Neo4j 连通性与增强候选复核

## 概述

V4.2b 阶段修复 V4.2 中的 Neo4j 认证问题，使用真实 Neo4j 数据库重新执行连通性分析，并对 V4.2 生成的候选进行复核。

## 运行要求

### 1. 设置环境变量

```bash
export NEO4J_PASSWORD=your_neo4j_password
```

或使用 PowerShell：

```powershell
$env:NEO4J_PASSWORD="your_neo4j_password"
```

### 2. 运行管道

```bash
cd v4_2b_real_neo4j_graph_enhancement_review
python run_v42b_pipeline.py
```

## 目录结构

```
v4_2b_real_neo4j_graph_enhancement_review/
├── inputs/          # 从 V4.2 复制的候选文件
├── scripts/         # 分析脚本
├── services/        # 复核服务
├── outputs/        # 输出结果
├── reports/        # 分析报告
├── figures/        # 可视化图表
├── cypher/        # reviewed Cypher 脚本
├── logs/          # 日志
├── config/        # 配置
├── tests/         # 测试文件
└── README.md
```

## 输出文件

### 关键输出
- `outputs/real_graph_connectivity_stats.json` - 真实连通性统计
- `outputs/entity_normalization_candidates_reviewed.csv` - 实体归一复核
- `outputs/alias_of_candidates_reviewed.csv` - ALIAS_OF 复核
- `outputs/topic_attachment_candidates_reviewed.csv` - 主题挂接复核
- `outputs/risk_chain_candidates_reviewed.csv` - 风险链复核
- `outputs/graph_enhancement_candidates_reviewed_all.csv` - 汇总复核

### Cypher 脚本
- `cypher/reviewed_proposed_alias_of.cypher`
- `cypher/reviewed_proposed_belongs_to.cypher`
- `cypher/reviewed_proposed_risk_chain.cypher`

## 重要提示

- 所有 Cypher 脚本包含 `WARNING` 注释，**执行前必须经过人工审核**
- 不会修改正式 RELATES_TO 关系
- 不会删除原始节点
