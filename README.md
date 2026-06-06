# V2.0 批量真实工程资料接入

本目录为 V2.0 批量真实工程资料接入工作区。

## 运行方式

```bash
python run_v2.py --input "D:\杂\顶管数据\顶管方案"
```

## 目录结构

- `raw_materials/` - 原始资料归档
- `extracted_text/` - 解析后块级文本
- `processed_data/` - 知识单元
- `priority_results/` - 优先级结果
- `triples/` - 三元组
- `graph_results/` - A27 图谱
- `reports/` - 报告
- `results/` - 统计表

## 验收报告

- 知识单元数: 476379
- 规则三元组: 6774
- 合并后三元组: 6774
