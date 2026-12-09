# 测试数据规范

> 适用步骤: Step 4 - 测试准备（测试数据部分）
> 本规范定义测试数据的分类体系、数据工厂模式、脱敏规则和数据生命周期管理。

---

## 1. 数据分类体系

### 四类数据

| 数据类别 | 说明 | 示例 | 存储格式 |
|----------|------|------|---------|
| 基础数据 | 系统运行所需的最小数据集 | 用户、角色、权限、配置 | JSON |
| 业务数据 | 业务流程测试所需的数据 | 订单、商品、库存 | JSON（工厂生成） |
| 参数化数据 | 数据驱动测试的多组输入/输出 | 登录参数组合、搜索条件 | CSV/JSON |
| 边界数据 | 边界值、异常值、极端值 | 空字符串、最大长度、特殊字符 | JSON |

### 数据目录结构

```
workflow/{REQ-ID}/{REQ-ID}-test-data/
├── base/                    # 基础数据
│   ├── users.json
│   └── roles.json
├── params/                  # 参数化数据
│   ├── login_params.csv
│   └── search_params.json
├── boundary/                # 边界数据
│   └── boundary_values.json
├── config/                  # 配置数据
│   └── test_config.yaml
└── factory/                 # 数据工厂
    ├── base_factory.py
    ├── business_factory.py
    ├── init_base_data.py
    ├── cleanup.py
    └── validate.py
```

---

## 2. 数据需求分析

### 从测试用例提取数据需求

遍历测试用例文档，提取每个用例所需的测试数据：

```markdown
### 数据需求清单

| 用例 ID | 数据需求 | 数据类型 | 数据来源 |
|---------|---------|---------|---------|
| TC-USER-001 | 用户账号、密码 | 基础数据 | 数据库预置 |
| TC-ORDER-001 | 商品、订单信息 | 业务数据 | API 创建 |
| TC-API-001 | 请求参数组合 | 参数化数据 | CSV/JSON 文件 |
| TC-BOUND-001 | 边界值数据 | 边界数据 | 计算生成 |
```

---

## 3. 数据模型设计

### 模型定义模板

每个业务实体定义清晰的数据结构：

```markdown
### {实体名}数据模型

| 字段 | 类型 | 必填 | 约束 | 示例值 |
|------|------|:---:|------|--------|
| username | string | ✅ | 6-20位 | testuser001 |
| password | string | ✅ | 8-32位 | Test@12345 |
| email | string | ⬜ | 邮箱格式 | test@example.com |
| role | enum | ✅ | admin/user | user |
```

### 数据关联关系

```
用户 (1) ──── (N) 订单
订单 (1) ──── (N) 订单明细
商品 (1) ──── (N) 订单明细
```

---

## 4. 数据工厂模式

### 工厂基类

```python
class BaseDataFactory:
    """数据工厂基类 — 提供通用数据生成方法"""

    @staticmethod
    def generate_string(length=10, prefix="test"):
        """生成随机字符串"""

    @staticmethod
    def generate_email(domain="test.ims"):
        """生成随机邮箱"""

    @staticmethod
    def generate_phone():
        """生成测试手机号（1380000 号段）"""

    @staticmethod
    def generate_date(start_year=2020, end_year=2025):
        """生成随机日期"""

    @staticmethod
    def generate_number(min_val=0, max_val=10000):
        """生成随机数值"""
```

### 业务工厂模式

```python
class BusinessDataFactory(BaseDataFactory):
    """业务数据工厂 — 生成特定业务域数据"""

    @staticmethod
    def create_entity_data(**overrides):
        """创建单个实体数据，支持字段覆盖"""

    @staticmethod
    def batch_create(count=10, **overrides):
        """批量创建实体数据"""
```

### 工厂使用原则

| 原则 | 说明 |
|------|------|
| 默认生成假数据 | 工厂默认生成测试假数据，不从生产环境导入 |
| 支持字段覆盖 | 允许调用方覆盖特定字段值以构造边界场景 |
| 批量生成 | 支持一次性生成多组独立数据 |
| 唯一键管理 | 自动处理唯一键冲突，确保每次生成的 key 唯一 |

---

## 5. 参数化数据规范

### CSV 格式

```csv
# workflow/{REQ-ID}/{REQ-ID}-test-data/params/login_params.csv
username,password,expected_code,expected_message
admin_test,Admin@12345,200,登录成功
admin_test,wrong_password,401,密码错误
nonexistent,Admin@12345,404,用户不存在
,Admin@12345,400,用户名不能为空
admin_test,,400,密码不能为空
```

### JSON 格式

```json
{
  "test_cases": [
    {
      "id": "TC-SEARCH-001",
      "input": { "keyword": "测试商品", "page": 1, "size": 10 },
      "expected": { "status_code": 200, "total": "> 0" }
    }
  ]
}
```

### 参数化使用示例

```python
import pytest
import csv

@pytest.mark.parametrize("username,password,expected_code",
    read_csv('test-data/params/login_params.csv'))
def test_login(username, password, expected_code):
    response = login(username, password)
    assert response.status_code == expected_code
```

---

## 6. 边界数据集定义

### 标准边界值维度

| 维度 | 边界值集 |
|------|---------|
| 字符串 | 空字符串、单字符、最大长度、特殊字符(``!@#$%^&*()``)、中文、纯空格、SQL注入、XSS脚本 |
| 数值 | 0、负数、最大int(2147483647)、最小int(-2147483648)、小数(0.01)、大额(99999999.99) |
| 日期 | 最小日期(1900-01-01)、最大日期(2099-12-31)、无效日期(2024-02-30)、闰年(2024-02-29) |

### 边界数据集文件结构

```json
{
  "string_boundary": {
    "empty": "",
    "max_length": "...",
    "special_chars": "!@#$%^&*()_+{}|:<>?",
    "sql_injection": "' OR '1'='1",
    "xss_script": "<script>alert('xss')</script>"
  },
  "number_boundary": {
    "zero": 0,
    "negative": -1,
    "max_int": 2147483647,
    "decimal": 0.01
  },
  "date_boundary": {
    "min_date": "1900-01-01",
    "invalid_date": "2024-02-30",
    "leap_year": "2024-02-29"
  }
}
```

---

## 7. 数据脱敏规则

> ⚠️ IMS 涉及客户企业真实数据，任何从生产环境导入测试环境的数据必须经过脱敏处理。

### 脱敏映射表

| 数据类型 | 脱敏方式 | 示例 |
|---------|---------|------|
| 姓名/联系人 | 替换为随机中文名或 `测试用户{序号}` | 张三 → 测试用户001 |
| 手机号 | 替换为 `1380000{序号}` 格式 | 13812345678 → 13800000001 |
| 身份证号 | 替换为合法的测试身份证号 | 使用公开的测试用身份证号段 |
| 金额/价格 | 保留数值范围，替换具体值 | 使用数据工厂随机生成 |
| 地址 | 替换为 `测试地址{序号}` | 福建省厦门市... → 测试地址001 |
| 邮箱 | 替换为 `test{序号}@test.ims` | real@company.com → test001@test.ims |
| 企业名称 | 替换为 `测试企业{序号}` | 实际客户企业名 → 测试企业001 |
| 银行账号 | 替换为 `0000{序号}` 格式 | 实际账号 → 00000001 |

### 脱敏原则

1. 数据工厂默认生成**假数据**，不从生产环境导入
2. 如果必须导入生产数据，先执行脱敏脚本再导入测试环境
3. 客户模拟生产环境的数据**严禁复制**到其他环境
4. 脱敏后的数据保留原始数据的**结构特征**（长度、类型、关联关系）

### 脱敏工厂示例

```python
class BaseDataFactory:
    @staticmethod
    def generate_name():
        surnames = ["测试", "验证", "模拟"]
        return f"{random.choice(surnames)}用户{random.randint(1, 9999):04d}"

    @staticmethod
    def generate_phone():
        return f"1380000{random.randint(0, 9999):04d}"

    @staticmethod
    def generate_email():
        return f"test{random.randint(1, 9999):04d}@test.ims"
```

---

## 8. 数据生命周期管理

### 三步流水线

```
┌─ setup (运行前检查与准备) ─────────────────────────────┐
│  1. 清理旧数据: 按业务唯一键删除目标模块已有测试数据    │
│  2. 生成测试数据: 新建数据 (非模板复制)，无残留行      │
│  3. 导入/创建: 通过 UI 或 API 将测试数据写入系统       │
│  4. 前置计算/审批: 触发模块所需的预处理流程            │
└───────────────────────────────────────────────────────┘
                        │
                        ▼
┌─ execute ──────────────────────────────────────────────┐
│  5. test_dataset fixture: 提取数据 → 分类 → 缓存      │
│  6. 全量测试执行 (P0~P3)                               │
└───────────────────────────────────────────────────────┘
                        │
                        ▼
┌─ cleanup ──────────────────────────────────────────────┐
│  7. 自动清理: 删除本次导入/创建的所有测试数据          │
└───────────────────────────────────────────────────────┘
```

### 数据清理策略

| 清理时机 | 清理范围 | 清理方法 |
|----------|---------|---------|
| 测试前 | 上次测试残留数据 | cleanup.py |
| 测试后 | 本次测试创建的数据 | cleanup.py |
| 定期清理 | 超过 7 天的测试数据 | 定时任务 |

### 清理脚本模板

```python
def cleanup_test_data():
    """清理测试数据"""
    delete_test_users(prefix="test_")
    delete_test_orders(created_after="2024-01-01")
    remove_temp_files()
```

---

## 9. 数据完整性验证

### 验证检查清单

| 检查项 | 检查方法 | 通过标准 |
|--------|---------|---------|
| 基础数据完整 | 检查所有必需数据是否存在 | 100% |
| 参数化数据完整 | 检查所有用例是否有对应数据 | 100% |
| 数据格式正确 | 验证数据类型和格式 | 无格式错误 |
| 数据关联正确 | 验证外键关联关系 | 无孤立数据 |

### 验证脚本模式

```python
def validate_json_files(data_dir):
    """验证 JSON 文件格式正确"""
    errors = []
    for root, _, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.json'):
                try:
                    with open(filepath, 'r') as f:
                        json.load(f)
                except json.JSONDecodeError as e:
                    errors.append(f"{filepath}: {e}")
    return errors
```

---

## 10. 规范不可用时的默认规则

当本规范文件不完整时，使用以下默认规范：

| 维度 | 默认规范 |
|------|---------|
| 数据分类 | 基础数据(JSON)、业务数据(JSON工厂)、参数化数据(CSV/JSON)、边界数据(JSON) |
| 数据目录 | base/ + params/ + boundary/ + config/ + factory/ |
| 数据工厂 | 基类提供通用生成方法（字符串/邮箱/手机/日期/数值），业务工厂继承并扩展 |
| 参数化 | pytest parametrize + CSV/JSON，每个测试场景必有对应数据行 |
| 边界值 | 必含：空值、最大值、最小值、特殊字符、SQL注入、XSS |
| 脱敏 | 假数据优先，必须导入时脱敏后方可入测试环境，客户数据严禁跨环境复制 |
| 生命周期 | setup(清理→生成→导入) → execute(提取→分类→缓存→执行) → cleanup(自动清理) |
| 数据验证 | JSON格式校验 + 用例覆盖检查 + 外键关联校验 |
| 数据隔离 | 测试数据与生产数据严格隔离，测试数据按 REQ-ID 命名空间隔离 |
