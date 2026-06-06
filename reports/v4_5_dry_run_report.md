# V4.5 Dry-run 报告

## 待写入候选

| ID | 类型 | 源实体 | 目标实体 | 可写入 |
|----|------|--------|----------|--------|
| V45-ALIAS-01 | ALIAS_OF | 工作坑 | 工作井 | False |
| V45-ALIAS-02 | ALIAS_OF | 顶进井 | 工作井 | False |
| V45-ALIAS-03 | ALIAS_OF | 接收坑 | 接收井 | False |
| V45-ALIAS-04 | ALIAS_OF | 粉质粘土 | 粉质黏土 | False |
| V45-ALIAS-05 | ALIAS_OF | 沉降观测 | 沉降监测 | False |
| V45-ALIAS-06 | ALIAS_OF | 管线保护 | 既有管线保护 | False |
| V45-BELONGS-01 | BELONGS_TO | 工作井 | 工作井 | True |
| V45-BELONGS-02 | BELONGS_TO | 接收井 | 接收井 | False |
| V45-BELONGS-03 | BELONGS_TO | 注浆 | 注浆控制 | True |
| V45-BELONGS-04 | BELONGS_TO | 补浆 | 注浆控制 | True |
| V45-BELONGS-05 | BELONGS_TO | 沉降 | 沉降监测 | False |
| V45-BELONGS-06 | BELONGS_TO | 管线 | 管线保护 | True |
| V45-BELONGS-07 | BELONGS_TO | 燃气管线 | 管线保护 | False |
| V45-BELONGS-08 | BELONGS_TO | 粉砂层 | 地层与水文 | False |
| V45-BELONGS-09 | BELONGS_TO | 地下水 | 地层与水文 | False |
| V45-BELONGS-10 | BELONGS_TO | 规范要求 | 规范约束 | False |
| V45-BELONGS-11 | BELONGS_TO | 强制要求 | 规范约束 | False |
