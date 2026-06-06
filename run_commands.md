# V3.1 运行命令记录

## Neo4j 启动说明

确保本地 Neo4j 已启动：

- `bolt://localhost:7687`

## 运行联调测试命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python tests/test_design_system_integration.py
```

## 生成上下文样例命令

```powershell
$env:NEO4J_PASSWORD="你的密码"
python examples/generate_integration_outputs.py
```

## API 调用示例

```python
from api.kg_design_integration_api import get_kg_context

result = get_kg_context(design_input)
print(result['prompt_ready_text'])
```
