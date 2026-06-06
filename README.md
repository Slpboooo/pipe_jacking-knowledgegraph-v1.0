# V4.5 主题挂接 BELONGS_TO 小批量写入与应用适配

## 概述

V4.5 阶段补充 ALIAS_OF 别名候选，完成 BELONGS_TO 主题挂接小批量写入，改造查询接口支持主题查询。

## 运行要求

```bash
cd v4_5_topic_attachment_writeback_adapter
python run_v45_pipeline.py
```

## 主要功能

- ALIAS_OF 和 BELONGS_TO 候选筛选
- 模拟人工审核
- 小批量写入 Neo4j
- 主题查询服务
- 设计系统主题适配器
- 回滚脚本生成
