# V3.0 运行命令记录

## 1. Neo4j 启动说明

确保本地 Neo4j 已启动，Bolt 地址可访问：

- `bolt://localhost:7687`

## 2. 运行应用层问答脚本

```powershell
$env:NEO4J_PASSWORD="你的密码"
python app/run_kg_assistant.py
```

## 3. 运行快速导出版问答脚本

```powershell
$env:NEO4J_PASSWORD="你的密码"
python app/run_kg_assistant_fast.py
```

## 4. 运行测试命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python tests/test_v3_services.py
```

## 5. 生成报告段落

通过 `intelligent_answer_service.py` 返回结果后，调用：

```python
from services.report_generation_service import generate_report_paragraph
paragraph = generate_report_paragraph(question_result)
```

## 6. 风险候选审核表生成命令

```powershell
python services/risk_candidate_review_service.py
```
