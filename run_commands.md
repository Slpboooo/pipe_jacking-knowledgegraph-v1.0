# V4.0 运行命令

## 运行 V4.0 批处理

```bash
python v4_0_offline_batch_pipeline/pipeline/run_v4_batch.py
```

或：

```bash
python -m v4_0_offline_batch_pipeline.pipeline.offline_batch_runner
```

## 运行测试脚本

```bash
python v4_0_offline_batch_pipeline/tests/test_offline_batch_pipeline.py
```

## 重新运行失败任务

修改 `batch_inputs/batch_design_inputs_sample.json`，删除已成功的 project，只保留失败的 project_id，然后重新运行。

## 查看日志

```bash
# 结构化日志
type v4_0_offline_batch_pipeline\logs\batch_run.log

# JSONL 日志
type v4_0_offline_batch_pipeline\logs\batch_run.jsonl

# 错误日志
type v4_0_offline_batch_pipeline\logs\error_log.jsonl
```

## 查看统计报告

```bash
type v4_0_offline_batch_pipeline\reports\batch_statistics_report.md
```

## 查看单个项目结果

```bash
type v4_0_offline_batch_pipeline\outputs\V4-PROJ-001\project_result.json
```

## 查看审查后上下文

```bash
type v4_0_offline_batch_pipeline\outputs\V4-PROJ-001\review\reviewed_prompt_context.md
```

## 从 Checkpoint 恢复

```python
from services.checkpoint_service import CheckpointService
cp = CheckpointService('v4_0_offline_batch_pipeline/checkpoints')
data = cp.load_latest('V4-BATCH-001', 'V4-PROJ-001')
print(data)
```
