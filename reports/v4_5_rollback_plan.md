# V4.5 回滚计划

## 回滚操作

1. 删除 V4.5 创建的 ALIAS_OF
2. 删除 V4.5 创建的 BELONGS_TO
3. 删除无其他关系的 Topic 节点

## 安全保证

- 不删除 Entity 节点
- 不删除 RELATES_TO 关系
- 不修改原始图谱
