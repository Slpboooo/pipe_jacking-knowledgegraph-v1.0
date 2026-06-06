// V2.2 路径查询模板

// P01 顶管区间—地层路径（优先二跳，未命中可退化一跳）
MATCH p=(a:Entity)-[r1:RELATES_TO]-(b:Entity)
WHERE (a.name CONTAINS "顶管" OR b.name CONTAINS "顶管")
  AND (a.name CONTAINS "地层" OR b.name CONTAINS "地层"
       OR a.name CONTAINS "粉砂" OR b.name CONTAINS "粉砂"
       OR a.name CONTAINS "粉土" OR b.name CONTAINS "粉土"
       OR a.name CONTAINS "粉质黏土" OR b.name CONTAINS "粉质黏土"
       OR a.name CONTAINS "淤泥" OR b.name CONTAINS "淤泥")
RETURN p LIMIT 50;

// P02 顶管区间—周边环境路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE (a.name CONTAINS "顶管" OR b.name CONTAINS "顶管")
  AND any(k IN ["建筑物", "道路", "河道", "桥梁", "周边", "环境"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
RETURN p LIMIT 50;

// P03 地层—风险路径（退化为地层相关一跳）
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE (a.name CONTAINS "地层" OR b.name CONTAINS "地层")
   OR any(k IN ["粉砂", "粉土", "粉质黏土", "淤泥"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
RETURN p LIMIT 50;

// P04 风险—控制措施路径（按风险/控制关键词宽松查询）
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE any(k IN ["风险", "沉降", "变形", "突涌", "渗漏"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
   OR r.relation_cn IN ["控制", "控制值", "采用措施", "强制要求"]
RETURN p LIMIT 50;

// P05 施工参数—监测指标路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE any(k IN ["泥水压力", "土压力", "顶进力", "顶进速度"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
   OR any(k IN ["监测", "水位", "沉降", "位移"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
RETURN p LIMIT 50;

// P06 规范要求—设计参数路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE r.relation_cn IN ["规范要求", "强制要求", "控制值", "报警值"]
RETURN p LIMIT 50;

// P07 工作井—支护形式—控制措施路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE (a.name CONTAINS "工作井" OR b.name CONTAINS "工作井")
   OR any(k IN ["支护", "支撑", "围檩", "钢板桩"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
RETURN p LIMIT 50;

// P08 管线—保护措施—监测指标路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE any(k IN ["管线", "燃气", "污水", "供水", "电缆"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
   OR any(k IN ["保护", "监测", "沉降", "位移"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
RETURN p LIMIT 50;

// P09 河道/水体—穿越关系—控制措施路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE any(k IN ["河道", "河", "水体", "水"] WHERE a.name CONTAINS k OR b.name CONTAINS k)
   OR r.relation_cn IN ["穿越", "采用措施", "控制"]
RETURN p LIMIT 50;

// P10 沉降—报警值—控制措施路径
MATCH p=(a:Entity)-[r:RELATES_TO]-(b:Entity)
WHERE (a.name CONTAINS "沉降" OR b.name CONTAINS "沉降")
   OR r.relation_cn IN ["报警值", "控制", "控制值", "采用措施"]
RETURN p LIMIT 50;
