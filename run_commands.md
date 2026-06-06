# V2.0 运行命令

## 完整运行

```bash
python v2_0_batch_real_project_ingestion/run_v2.py \
  --input "D:\杂\顶管数据\顶管方案" \
  --min-level P3
```

## 仅规则抽取（跳过 A27）

```bash
python v2_0_batch_real_project_ingestion/run_v2.py \
  --input "D:\杂\顶管数据\顶管方案" \
  --min-level P3 \
  --skip-a27
```

