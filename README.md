# V4.3 人工审核增强候选与小批量图谱增强写入

## 概述

V4.3 阶段对 V4.2b reviewed 候选进行人工审核，并将 APPROVED 候选写入 Neo4j。

## 运行要求

```bash
cd v4_3_human_review_graph_enhancement_writeback
python run_v43_pipeline.py
```

## 目录结构

```
v4_3_human_review_graph_enhancement_writeback/
├── inputs/          # V4.2b reviewed 候选
├── review/          # 审核样本和结果
├── scripts/         # 脚本
├── services/        # 服务模块
├── cypher/         # Cypher 脚本
├── outputs/        # 输出结果
├── reports/        # 分析报告
├── backups/        # 备份
└── README.md
```

## 重要提示

- 所有写入包含 reviewer_name, review_time, review_comment
- 风险链候选不转为正式 RELATES_TO
- 原始 RELATES_TO 不被修改
- 回滚脚本已生成
