# 测试数据模板

> 使用说明: 基于 Step 2 测试用例设计，准备数据驱动的测试数据。
>
> ⚠️ 测试数据必须与生产数据严格隔离，不得包含真实敏感信息。

---

## 基本信息

| 字段 | 内容 |
|------|------|
| 需求 ID | {REQ-ID} |
| 迭代版本 | {iteration} |
| 同源依据 | 知识库 {REQ-ID}_qa-case_{server-name}_{version}.md |
| 准备人 | ____ |
| 准备时间 | YYYY-MM-DD |

---

## 1. 数据概览

| 数据类别 | 文件路径 | 数据量 | 说明 |
|----------|---------|--------|------|
| 基础数据 | test-data/base/____.json | ____ | ____ |
| 参数化数据 | test-data/params/____.csv | ____ | ____ |
| 边界数据 | test-data/boundary/____.json | ____ | ____ |
| 配置数据 | test-data/config/____.yaml | - | ____ |

---

## 2. 数据目录结构

```
workflow/{REQ-ID}-test-data/
├── base/                    # 基础数据
│   └── ____
├── params/                  # 参数化数据
│   └── ____
├── boundary/                # 边界数据
│   └── ____
├── config/                  # 配置数据
│   └── ____
└── factory/                 # 数据工厂
    ├── base_factory.py
    ├── business_factory.py
    ├── init_base_data.py
    ├── cleanup.py
    └── validate.py
```

---

## 3. 数据模型定义

### 3.1 {数据模型名}

| 字段 | 类型 | 必填 | 约束 | 示例值 |
|------|------|------|------|--------|
| ____ | string/int/enum | ✅/⬜ | ____ | ____ |

---

## 4. 基础数据

### 4.1 {数据名称} (____.json)

```json
{
  "____": [
    {
      "field": "value"
    }
  ]
}
```

---

## 5. 参数化数据

### 5.1 {数据名称} (____.csv)

```csv
field1,field2,expected_code,expected_message
____,____,____,____
```

### 5.2 {数据名称} (____.json)

```json
{
  "test_cases": [
    {
      "id": "TC-____-001",
      "input": {},
      "expected": {}
    }
  ]
}
```

---

## 6. 边界数据

### 6.1 边界值数据 (____.json)

```json
{
  "string_boundary": {
    "empty": "",
    "max_length": "____"
  },
  "number_boundary": {
    "zero": 0,
    "negative": -1,
    "max_int": ____
  },
  "date_boundary": {
    "min_date": "____",
    "max_date": "____"
  }
}
```

---

## 7. 配置数据

### 7.1 测试配置

> 环境配置规范详见 [test-environment-config.md](../references/test-environment-config.md)

```yaml
# 配置文件路径: workflow/{REQ-ID}-test-config.yaml
# 完整配置规范见 references/test-environment-config.md
environment:
  name: "____"
  base_url: "____"
  timeout: ____
```

---

## 8. 数据使用说明

### 8.1 基础数据使用

```python
# 加载基础数据
with open('test-data/base/____.json', 'r') as f:
    data = json.load(f)
```

### 8.2 参数化数据使用

```python
import pytest

@pytest.mark.parametrize("field1,field2,expected", 
    read_csv('test-data/params/____.csv'))
def test_____(field1, field2, expected):
    # 测试逻辑
    pass
```

### 8.3 数据工厂使用

```python
from factory.business_factory import BusinessDataFactory

# 创建单个数据
data = BusinessDataFactory.create_____()

# 批量创建
data_list = BusinessDataFactory.batch_create(count=10)
```

---

## 9. 数据清理策略

| 清理时机 | 清理范围 | 清理方法 |
|----------|---------|---------|
| 测试前 | 上次测试残留数据 | cleanup.py |
| 测试后 | 本次测试创建的数据 | cleanup.py |
| 定期清理 | 超过 7 天的测试数据 | 定时任务 |

---

## 10. 数据依赖关系

```
基础数据（____）
  └── 业务数据（____）
        └── 参数化数据（测试用例输入）
```

---

## 11. 数据验证检查

| 检查项 | 检查方法 | 通过标准 | 状态 |
|--------|---------|---------|------|
| 基础数据完整 | 检查所有必需数据是否存在 | 100% | ✅/❌ |
| 参数化数据完整 | 检查所有用例是否有对应数据 | 100% | ✅/❌ |
| 数据格式正确 | 验证数据类型和格式 | 无格式错误 | ✅/❌ |
| 数据关联正确 | 验证外键关联关系 | 无孤立数据 | ✅/❌ |

---

## 12. 待确认项

- [ ] ____
- [ ] ____

---

## 13. 审核记录

| 版本 | 日期 | 审核人 | 结论 |
|------|------|--------|------|
| v1.0 | YYYY-MM-DD | ____ | ✅ 通过 / 🔄 需调整 |

---

## 备注

- 本测试数据文档为本地文件，**不上传知识库**
- 测试数据必须与生产数据严格隔离
- 测试数据中不得包含真实敏感信息
- 数据文件应纳入版本控制
