# V2.3 运行命令记录

## 1. source_type 规范化脚本

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/normalize_source_type.py
```

## 2. 查询接口测试命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/test_kg_query_service.py
```

## 3. 路径样本抽取与质量复核命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/path_quality_review.py
```

## 4. 风险候选生成命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/generate_risk_candidates.py
```

## 5. 样例与图表生成命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/generate_examples_and_figures.py
```

## 6. 全流程重跑命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/normalize_source_type.py
python scripts/test_kg_query_service.py
python scripts/path_quality_review.py
python scripts/generate_risk_candidates.py
python scripts/generate_examples_and_figures.py
```
