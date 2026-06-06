# V5.0 真实工程样本试运行与系统级应用验证

## 概述

V5.0 阶段使用真实工程样本进行系统试运行，验证 V4.6 固化版本的实际效果。

## 运行要求

```bash
cd v5_0_real_project_trial_validation
python tests/run_real_project_trial.py
python evaluation/run_real_trial_evaluation.py
```

## 真实工程样本

1. REAL_TRIAL_001: 粉砂层顶管穿越工程
2. REAL_TRIAL_002: 顶管邻近燃气管线工程
3. REAL_TRIAL_003: 软土地层工作井支护工程
4. REAL_TRIAL_004: 顶管穿越河道工程
5. REAL_TRIAL_005: 综合复杂工况顶管工程

## 核心成果

| 指标 | 数值 |
|------|------|
| 样本数量 | 5 |
| 成功率 | 100% |
| 证据覆盖率 | 100% |
| 来源覆盖率 | 100% |
| 优先级覆盖率 | 100% |

## 当前系统边界

**已验证**：批量工程任务输入、知识图谱上下文召回、大模型设计辅助接口等

**需要改进**：综合复杂工况查询结果较少，需要补充知识三元组
