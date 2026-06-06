# V3.2 运行命令

## 运行联合测试命令

```bash
python v3_2_design_assistant_joint_test/tests/run_joint_tests.py
```

## 运行评价脚本命令

```bash
python v3_2_design_assistant_joint_test/evaluation/run_evaluation.py
```

## 查看输出结果命令

```bash
python -c "from pathlib import Path; print(Path('v3_2_design_assistant_joint_test/outputs/joint_test_results.md').read_text(encoding='utf-8'))"
```
