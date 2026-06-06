# V3.3 运行命令

## 第一步：抽取待审查项

```bash
python v3_3_human_review_workflow/services/review_item_extractor.py
```

## 第二步：初始化审查任务

```bash
python v3_3_human_review_workflow/services/review_task_initializer.py
```

## 第三步：模拟人工审查

```bash
python v3_3_human_review_workflow/services/mock_human_review_service.py
```

## 第四步：审查结果回写

```bash
python v3_3_human_review_workflow/services/review_feedback_integrator.py
```

## 第五步：生成审查后大模型上下文

```bash
python v3_3_human_review_workflow/services/reviewed_context_packager.py
```

## 第六步：审查统计

```bash
python v3_3_human_review_workflow/services/review_statistics_service.py
```

## 运行全部测试脚本

```bash
python v3_3_human_review_workflow/tests/test_human_review_workflow.py
```

## 查看输出

```bash
python -c "from pathlib import Path; print(Path('v3_3_human_review_workflow/reports/v3_3_human_review_test_report.md').read_text(encoding='utf-8'))"
```
