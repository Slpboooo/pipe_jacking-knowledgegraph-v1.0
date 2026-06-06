# V4.2 图谱增强与实体归一候选分析

## 概述

V4.2 阶段专注于分析 Neo4j 图谱中的散点、小团簇和低连接节点，识别实体归一候选、别名关系候选、主题挂接候选、风险链条补强候选，并输出候选清单供后续人工审核。

## 目录结构

```
v4_2_graph_enhancement_candidates/
├── inputs/              # 输入文件
├── scripts/             # 分析脚本
├── services/            # 服务模块
├── cypher/              # Cypher 候选脚本
├── outputs/             # 输出结果
├── reports/             # 分析报告
├── figures/             # 可视化图表
├── config/              # 配置文件
├── tests/               # 测试文件
├── run_commands.py      # 运行命令
├── run_v42_pipeline.py  # 主管道脚本
└── README.md
```

## 运行命令

### 1. 运行完整管道

```bash
cd v4_2_graph_enhancement_candidates
python run_v42_pipeline.py
```

### 2. 单独运行各步骤

```bash
# 图谱连通性分析
python scripts/analyze_graph_connectivity.py

# 实体归一候选识别
python -c "from services.entity_normalization_candidate_service import *; s=EntityNormalizationCandidateService();c=s.identify_candidates();s.save_candidates(c,'outputs/en.csv','outputs/en.jsonl')"

# 别名候选生成
python -c "from services.alias_candidate_service import *; s=AliasCandidateService();c=s.generate_alias_candidates();s.save_candidates(c,'outputs/alias.csv','outputs/alias.jsonl')"

# 主题挂接候选
python -c "from services.topic_attachment_candidate_service import *; s=TopicAttachmentCandidateService();c=s.generate_topic_attachment_candidates();s.save_candidates(c,'outputs/topic.csv','outputs/topic.jsonl')"

# 风险链候选
python -c "from services.risk_chain_candidate_service import *; s=RiskChainCandidateService();c=s.generate_risk_chain_candidates();s.save_candidates(c,'outputs/risk.csv','outputs/risk.jsonl')"

# 补图候选
python -c "from services.unmatched_review_candidate_service import *; s=UnmatchedReviewCandidateService();c=s.generate_kg_update_candidates();s.save_candidates(c,'outputs/kg.csv','outputs/kg.jsonl')"

# 汇总
python -c "from services.enhancement_candidate_aggregator import *; a=EnhancementCandidateAggregator('outputs');c=a.run_aggregation();a.save_all_candidates(c,'outputs/all.csv','outputs/all.jsonl')"
```

### 3. 生成可视化

```bash
python scripts/generate_visualizations.py
```

### 4. 生成 Cypher 脚本

```bash
python -c "from services.cypher_generator import *; g=CypherCandidateGenerator('outputs');g.generate_all()"
```

### 5. 运行测试

```bash
cd v4_2_graph_enhancement_candidates
python tests/test_graph_enhancement_candidates.py
```

## 输出文件

### 核心输出

- `outputs/graph_connectivity_stats.json` - 图谱连通性统计
- `outputs/entity_normalization_candidates.csv` - 实体归一候选
- `outputs/alias_of_candidates.csv` - ALIAS_OF 候选
- `outputs/topic_attachment_candidates.csv` - BELONGS_TO 候选
- `outputs/risk_chain_candidates.csv` - 风险链候选
- `outputs/unmatched_review_kg_update_candidates.csv` - 补图候选
- `outputs/graph_enhancement_candidates_all.csv` - 所有候选汇总

### 报告

- `reports/graph_connectivity_report.md` - 连通性分析报告
- `reports/aggregation_summary_report.md` - 候选汇总报告
- `reports/v42_test_report.md` - 测试报告

### Cypher 候选脚本

- `cypher/proposed_alias_of.cypher` - 别名关系候选
- `cypher/proposed_belongs_to.cypher` - 主题挂接候选
- `cypher/proposed_risk_chain.cypher` - 风险链候选

## 重要提示

- 所有 Cypher 脚本仅作为候选，**执行前必须经过人工审核**
- 不会修改正式 RELATES_TO 关系
- 不会删除原始节点
- 不会覆盖 clean_v3 文件

## 后续步骤

V4.2 通过后，建议进入 **V4.3：人工审核增强候选与小批量图谱增强写入**
