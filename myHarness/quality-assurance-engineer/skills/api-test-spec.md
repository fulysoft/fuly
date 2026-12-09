# API 测试规范

> 适用步骤: Step 5 - API 测试
> 本规范定义 API 接口测试的请求/响应格式、状态码、认证方式、超时设置和性能基线。
> 📌 **共享模块**: 本规范中的固定 Header、Query 参数、超时策略已实现在 `.claude/claude_tests/api_client.py` 的 `BaseAPIClient` 基类中，测试脚本继承即可自动应用。

---

## 1. 请求规范

| 维度 | 规范 |
|------|------|
| 请求格式 | JSON |
| Content-Type | `application/json` |
| 认证方式 | Bearer Token (JWT) |
| 超时设置 | 请求超时 30 秒 |

---

## 2. 响应规范

### 标准响应体结构

```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `code` | int | 业务状态码，0 表示成功 |
| `message` | string | 提示信息 |
| `data` | object/array/null | 响应数据 |

### HTTP 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 请求成功 |
| 400 | 参数校验失败 |
| 401 | 认证失败 / Token 过期 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务端错误 |

---

## 3. 接口测试维度

| 维度 | 测试内容 |
|------|---------|
| 参数校验 | 必填参数、类型校验、长度校验、格式校验 |
| 响应验证 | 状态码、响应体结构、字段类型、业务码 |
| 认证测试 | Token 有效性、权限校验、过期处理 |
| 异常测试 | 参数缺失、参数越界、重复提交 |
| 数据一致性 | 接口操作后的数据库状态验证 |

---

## 4. 接口测试用例结构

```markdown
#### TC-API-{SEQ}: {接口名称} - {测试场景}

- **优先级**: P0/P1/P2/P3
- **测试类型**: 接口测试
- **接口信息**:
  - 请求方法: {METHOD}
  - 接口路径: {path}
  - Content-Type: {type}
- **前置条件**:
  1. {条件1}
  2. {条件2}
- **请求参数**:
  ```json
  {
    "field1": "value1",
    "field2": "value2"
  }
  ```
- **预期结果**:
  - 状态码: {status_code}
  - 响应体: {结构描述}
- **验证点**:
  - {验证点1}
  - {验证点2}
```

---

## 5. 性能基线

| 指标 | 目标值 |
|------|--------|
| 平均响应时间 | ≤ 500ms |
| P95 响应时间 | ≤ 1000ms |
| P99 响应时间 | ≤ 2000ms |

---

## 6. IMS REST/MCP 混合测试

### 测试流水线

```
contract lint → preflight → setup → REST/MCP/hybrid tests → always cleanup → report/traceability
```

### 核心规则

| 规则 | 说明 |
|------|------|
| MCP tool 不得绕过 API contract | 租户/scope 校验和 side-effect gate 必须执行 |
| 参数先 validate 后 autofill | 不得静默补业务必填字段 |
| 凭据仅来自 secret reference | 日志只记录脱敏 hash；生产地址默认 deny |
| 写操作需要 owner tag | 幂等键；失败仍执行逆序清理 |

### API 测试报告区分

| 类别 | 说明 |
|------|------|
| 测试框架缺陷 | 测试代码问题，非产品缺陷 |
| 服务端观察行为 | 服务端返回异常，需确认是否为缺陷 |
| 契约漂移 | API 与文档不一致，需更新文档或修复代码 |
| 产品缺陷 | 功能逻辑错误，需修复 |

---

## 7. API 测试脚本目录结构

```
workflow/{REQ-ID}/{REQ-ID}-api-tests/
├── conftest.py              # 测试配置与 fixtures（引用 claude_tests 共享模块）
├── test_auth.py             # 认证接口测试
├── test_users.py            # 用户接口测试
├── test_orders.py           # 订单接口测试（按模块拆分）
├── test_search.py           # 搜索接口测试（数据驱动）
├── utils/
│   ├── assertions.py        # 自定义断言
│   └── data_loader.py       # 数据加载工具（CSV/JSON）
└── reports/                 # 测试报告目录
```

### conftest.py 标准模式

```python
# 使用 claude_tests 共享模块
# ⚠️ 跨目录 import 强制使用 sys.path.insert(0, ...) 绝对路径模式
# 不要使用相对导入（from .. import），在 pytest 下因工作目录不同不可靠
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '.claude'))
from claude_tests import get_config, BaseAPIClient, auth_manager

CONFIG = get_config("workflow/{REQ-ID}/{REQ-ID}-test-config.yaml")

@pytest.fixture(scope="session")
def api_client(base_url):
    client = BaseAPIClient(base_url)
    account_type = CONFIG.get_requirement_overrides().get("account_type", "pc")
    auth_manager.get_token(account_type, api_client=client)
    yield client
    client.close()

@pytest.fixture(scope="session")
def base_url():
    # 从 environments/{env}.yaml 动态加载
    ...
```

---

## 8. IMS 多终端认证规范

> 📌 完整的 IMS 认证知识参见 [ims-auth-guide.md](../references/ims-auth-guide.md)。
> 认证端点探测脚本: `python scripts/auth_probe.py --env {env} --terminal {terminal}`

### 8.1 终端认证速查

| 终端 | 认证端点 | 密码格式 | Token Header | 特殊要求 |
|------|---------|:---:|------|------|
| PC | `POST /api/ims-auth/auth/login` | 明文 | `Authorization: Bearer {token}` | SIT/UAT 需选择企业 |
| PAD | `POST /api/ims-auth/auth/login-pad` | **MD5 加密** | `Authorization: Bearer {token}` | 部分环境需 cardCode |
| PDA | 同 PC | 明文 | `Authorization: Bearer {token}` | — |

### 8.2 Python 认证示例

```python
import hashlib
from claude_tests import BaseAPIClient

client = BaseAPIClient(base_url)

# PC/PDA 端 — 密码明文
resp = client.post('/api/ims-auth/auth/login', json={
    'username': username,
    'password': password
})

# PAD 端 — 密码需 MD5 加密
password_md5 = hashlib.md5(password.encode()).hexdigest()
resp = client.post('/api/ims-auth/auth/login-pad', json={
    'username': username,
    'password': password_md5
})

# 提取 Token
token = resp.json()['data']['token']
client.set_header('Authorization', f'Bearer {token}')
```

### 8.3 不可用的标准路径

以下路径在 IMS 平台上已验证返回 404，**不要尝试**：
- `/api/v1/auth/login`
- `/api/login`
- `/api/blade-auth/oauth/token`

### 8.4 认证故障排查

遇到认证问题时，按以下顺序排查：
1. 执行认证探测脚本: `python scripts/auth_probe.py --env {env} --terminal {terminal}`
2. 查阅 [ims-auth-guide.md](../references/ims-auth-guide.md) 确认终端差异
3. 查阅 [debug-playbook.yaml](../config/debug-playbook.yaml) 的 DEBUG-002/008/009
4. 使用 Playwright 抓包（浏览器 DevTools → Network → 过滤 `login`）

---

## 9. IMS API 参数与路由实战指南

> ⚠️ 本章基于 REQ-4227 API 测试实战经验总结。**编写 API 测试脚本前必读**，避免常见的路由、参数类型、数据设计陷阱。

### 9.1 Gateway 路由规则

IMS 平台的 API 请求必须经过 Gateway 路由，路径格式为：

```
/api/{service-name}/{controller-path}/{method}
```

| 路径写法 | 结果 | 说明 |
|---------|------|------|
| `/{controller}/{method}` | HTTP 405 | 未经过 Gateway，被 nginx 拒绝 |
| `/api/{controller}/{method}` | HTTP 404 `{}` | 经过 Gateway 但缺少服务名 |
| `/api/{service-name}/{controller}/{method}` | HTTP 200 | ✅ 正确路径 |

**如何确定 service-name**:
1. 查阅后端技术文档的「API 清单」表格，Gateway 路由列
2. 对目标环境发 curl 探测：先试 405 路径 → 补 `/api/` 前缀 → 补服务名
3. 常见服务名格式: `ims-{module}-core`（如 `ims-production-core`、`ims-auth`）

```bash
# 快速探测正确路径
curl -X POST "http://test.fj.dtsimple.pro/api/ims-production-core/production/order/syncTechnologyRichText" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"productionOrderCode":"TEST"}'
```

> **教训**: REQ-4227 中所有 20 个测试用例初始使用 `/production/order/...` 路径全部返回 JSONDecodeError，
> 经三轮探测（405 → 404 → 200）才确认正确前缀为 `/api/ims-production-core/`。

---

### 9.2 参数类型约束（Long vs String）

IMS 后端使用 Jackson 反序列化 JSON 请求体，**参数类型必须与后端 Java 类型严格匹配**：

| Java 类型 | JSON 正确写法 | JSON 错误写法 | 错误现象 |
|-----------|-------------|-------------|---------|
| `Long` / `long` | `"productionOrderId": 10001` | `"productionOrderId": "CPO_DRAFT_S001"` | HTTP 400 + `"系统忙, 请稍后再试"` |
| `String` | `"productionOrderCode": "CPO_DRAFT"` | 任意字符串均可 | — |
| `Integer` / `int` | `"status": 0` | `"status": "0"` | 可能触发类型转换错误 |

**关键坑点**: Jackson 类型错误的 HTTP 响应是 `code=400, message="系统忙, 请稍后再试"`，**错误消息不透露真正原因**。真正的 Jackson 异常信息藏在响应体的 `error` 字段中：

```json
{
  "code": 400,
  "message": "系统忙, 请稍后再试",
  "error": "com.fasterxml.jackson.databind.exc.InvalidFormatException: 
            Cannot deserialize value of type `java.lang.Long` from String \"CPO_DRAFT_S001\": 
            not a valid `java.lang.Long` value"
}
```

> **教训**: REQ-4227 中因测试数据使用字符串编码（如 `"CPO_DRAFT_S001"`）作为 `productionOrderId` 参数值，
> 导致 14 个用例全部返回 HTTP 400。**响应体中的 `error` 字段是关键诊断线索**。

**排查步骤**:
1. 检查测试数据中传给 `productionOrderId` 的值是数字还是字符串
2. 用 curl 发一个简单请求，检查响应体 `error` 字段
3. 对照技术文档确认参数类型（Long/String）

---

### 9.3 同一概念字段的参数名差异

不同接口对"订单标识"使用**不同的参数名和类型组合**，**不能假设所有接口参数一致**：

| 接口 | 订单ID参数 | 订单编码参数 | 类型约束 |
|------|-----------|------------|---------|
| `syncTechnologyRichText` | `productionOrderId` (Long) | `productionOrderCode` (String) | **二选一** |
| `getTechnologyRichText` | `id` (Long) | `productionOrderCode` (String) | **二选一** |
| `saveTechnologyRichText` | `productionOrderId` (Long) | ❌ 不支持 | **仅 Long** |
| `syncTechnology` | `productionOrderId` (Long) | `productionOrderCode` (String) | **二选一** |

> **教训**: REQ-4227 中 `saveTechnologyRichText` 接口的 `productionOrderCode` 参数试了多次才确认不支持。
> **每个接口的参数支持情况必须对照技术文档确认，不可类推。**

**自查清单**（编写测试前逐项确认）:
- [ ] 接口接受 `productionOrderId` (Long) 还是 `productionOrderCode` (String)？还是两者都支持？
- [ ] 如果接受 ID，是叫 `productionOrderId`、`id` 还是其他名字？
- [ ] 如果接受编码，是叫 `productionOrderCode`、`code` 还是其他名字？
- [ ] 还有哪些参数是 Long 类型？（如 `productionOrderStyleId`）

---

### 9.4 测试数据设计规范

基于上述参数约束，测试数据文件必须**区分数字 ID 和字符串编码**：

```json
// ✅ 正确：分离 id 和 code 字段
{
  "orders": [
    {
      "id": 10001,                       // 数字 ID → 用于 productionOrderId
      "code": "CPO20260805001",          // 订单编码 → 用于 productionOrderCode
      "status": 0,
      "style_id": 20001,                 // 款号数字 ID
      "style_code": "S001"              // 款号编码
    }
  ]
}

// ❌ 错误：把编码当作 ID
{
  "orders": [
    {
      "id": "CPO_DRAFT_S001",           // 字符串不能当 productionOrderId！
      "status": 0
    }
  ]
}
```

**测试数据文件的最小字段集**:

| 字段 | 类型 | 用途 |
|------|------|------|
| `id` | int | `productionOrderId` 参数（支持 Long 的接口） |
| `code` | string | `productionOrderCode` 参数（支持 String 的接口） |
| `status` | int | 订单状态，用于白名单/非法状态参数化 |
| `mode` | string | CPO/PLAN 模式，用于筛选 |
| `style_id` | int | 关联款号数字 ID（Long） |
| `style_code` | string | 关联款号编码 |

> **教训**: REQ-4227 初始测试数据将编码字符串填入 `id` 字段（`"id": "CPO_DRAFT_S001"`），
> 导致 `saveTechnologyRichText`（仅接受 Long）全部失败，`syncTechnologyRichText` 需改用 `productionOrderCode`。

---

### 9.5 模拟数据 vs 真实数据策略

测试数据分为两类，需在测试代码中处理两种场景：

| 数据来源 | 适用场景 | 限制 |
|---------|---------|------|
| **模拟数据**（自编编码） | 错误码验证、参数校验、安全测试 | 无法验证正向流程（订单不存在 → 10250068 短路） |
| **真实数据**（SIT 环境） | 正向同步/保存、数据一致性验证 | 需要数字 ID + 真实订单编码 |

**测试代码中的推荐处理模式**:

```python
def test_sync_success(self, api_client, test_orders):
    order = test_orders[0]
    response = api_client.post(
        "/api/ims-production-core/production/order/syncTechnologyRichText",
        json_data={"productionOrderCode": order["code"]}
    )
    data = response.json()
    code = data.get("code", -1)
    
    # 模拟编码 → 返回 10250068（订单不存在），跳过而非失败
    if code == 10250068:
        pytest.skip(f"订单编码在 SIT 不存在，跳过正向用例")
    
    assert code == 0, f"同步失败: code={code}"
```

> **原则**: 使用模拟数据时，对于需要真实数据的正向用例，**跳过而非失败**（`pytest.skip`），
> 并在跳过消息中说明所需的数据格式。避免误报失败影响通过率统计。

---

### 9.6 调试流程速查

当 API 测试遇到非预期响应时，按以下流程排查：

```
API 返回非预期响应
│
├─ HTTP 405/404 → 路径错误
│   └─ 检查 Gateway 路由前缀: /api/{service-name}/...
│
├─ HTTP 400 + "系统忙" → 参数类型错误
│   └─ 检查响应体 error 字段 → Jackson 异常
│   └─ 对照技术文档确认每个参数类型（Long/String）
│
├─ HTTP 200 + code=10250068 → 订单不存在
│   └─ 检查是用了模拟编码还是真实编码
│   └─ 如果是模拟数据 → skip 或用 productionOrderCode 参数
│
├─ HTTP 200 + code=0 + data=null → 正常但无数据
│   └─ getTechnologyRichText: 正常（该订单无富文本记录）
│   └─ 其他接口: 确认预期返回结构
│
└─ HTTP 503 → 服务不可用或 Token 过期
    └─ 重新提取 Token: python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env
```

---

### 9.7 测试文件路径变更检查清单

当从测试设计阶段进入实际执行阶段，检查以下项：

- [ ] 所有 `api_client.post()` 路径包含 `/api/{service-name}/` 前缀
- [ ] 安全测试中 `requests.post(f"{base_url}/...")` 的裸调用也包含 Gateway 前缀
- [ ] `productionOrderId` 参数传入的是数字（int），不是字符串
- [ ] 测试数据 JSON 中 `id`/`code` 字段语义分离
- [ ] 确认 `saveTechnologyRichText` 只传 `productionOrderId`（数字），不传 `productionOrderCode`
- [ ] 模拟数据场景下的正向用例有 `pytest.skip` 兜底

---

## 10. API 参数校验矩阵模式

> 📌 基于 REQ-4216 v3.0 参数校验测试实战经验。对每个接受必填参数的 API 端点，使用标准化的校验矩阵进行全覆盖测试。

### 10.1 五维参数校验矩阵

对 API 端点的每个必填参数（通常是 `id`），按以下矩阵逐项测试：

| 维度 | 输入 | 预期行为 | HTTP | 业务 code |
|------|------|---------|:---:|:---:|
| 缺失 | `{}` (空请求体) | 参数校验失败 | 200 | ≠ 0 |
| null | `{"id": null}` | 参数校验失败 | 200 | ≠ 0 |
| 负数 | `{"id": -1}` | 参数校验失败或不存在 | 200 | ≠ 0 |
| 零值 | `{"id": 0}` | 参数校验失败或不存在 | 200 | ≠ 0 |
| 不存在 | `{"id": 9999999999999999999}` | 数据不存在 | 200 | ≠ 0 |

> ⚠️ **断言策略**: 使用 `code != 0` 而非 `code == 具体值`。不同 API 对"无效参数"返回的错误码可能不同（有的是 10000003 参数校验，有的是 10250057 数据不存在），但只要 `code != 0` 即表示 API 正确处理了无效输入。

### 10.2 测试模板

```python
import pytest
import requests

class TestMissingParameters:
    """参数校验矩阵 — 标准化模板"""

    def test_missing_required_param(self, api_url, headers):
        """空请求体 → 参数校验失败"""
        resp = requests.post(api_url, headers=headers, json={}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, f"空参数应返回错误，实际 code={body['code']}"

    def test_null_param(self, api_url, headers):
        """null 参数 → 参数校验失败"""
        resp = requests.post(api_url, headers=headers,
                            json={"id": None}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, f"null 参数应返回错误，实际 code={body['code']}"

    def test_negative_param(self, api_url, headers):
        """负数 ID → 参数校验失败或不存在"""
        resp = requests.post(api_url, headers=headers,
                            json={"id": -1}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, f"负数 id 应返回错误，实际 code={body['code']}"

    def test_zero_param(self, api_url, headers):
        """id=0 → 参数校验失败或不存在"""
        resp = requests.post(api_url, headers=headers,
                            json={"id": 0}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, f"id=0 应返回错误，实际 code={body['code']}"

    def test_non_existent_id(self, api_url, headers):
        """不存在的 ID → 数据不存在"""
        resp = requests.post(api_url, headers=headers,
                            json={"id": 9999999999999999999}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, f"不存在的 id 应返回错误，实际 code={body['code']}"
```

### 10.3 执行效率

参数校验测试**不需要真实 SIT 数据**，所有场景均快速返回（< 200ms），无需依赖测试数据准备。建议放在测试套件的最前面作为冒烟检查。

---

## 11. 权限认证测试模式

> 📌 基于 REQ-4216 v3.0 权限测试实战经验。对每个需要认证的 API 端点，验证认证层和业务层双重拦截。

### 11.1 双 Token 测试矩阵

| 维度 | Token 值 | 预期 HTTP | 预期业务 code |
|------|---------|:---:|:---:|
| 无 Token | Header 不含 Authorization | 200 | ≠ 0（业务层拒绝） |
| 无效 Token | `Bearer invalid_token_12345` | 200 | ≠ 0（业务层拒绝） |

> 📌 **IMS 特有行为**: IMS 即使在无 Token / 无效 Token 时也返回 HTTP 200，**通过业务 code ≠ 0 来表示认证/授权失败**。不要在断言中使用 `resp.status_code == 401`，而应检查 `body["code"] != 0`。

### 11.2 测试模板

```python
class TestPermissionDenied:
    """权限认证测试 — 标准化模板"""

    def test_without_token(self, api_url, tenant_id, user_id):
        """无 Authorization header → 被拒绝"""
        headers_no_auth = {
            "fuly-tenant-id": tenant_id,
            "fuly-user-id": user_id,
            "Content-Type": "application/json",
        }
        resp = requests.post(api_url, headers=headers_no_auth,
                            json={"id": 1}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, (
            f"无 Token 不应返回成功，实际 code={body['code']}"
        )

    def test_with_invalid_token(self, api_url, tenant_id, user_id):
        """无效 Token → 被拒绝"""
        headers_bad = {
            "Authorization": "Bearer invalid_token_12345",
            "fuly-tenant-id": tenant_id,
            "fuly-user-id": user_id,
            "Content-Type": "application/json",
        }
        resp = requests.post(api_url, headers=headers_bad,
                            json={"id": 1}, timeout=15)
        body = resp.json()
        assert body["code"] != 0, (
            f"无效 Token 不应返回成功，实际 code={body['code']}"
        )
```

### 11.3 权限测试注意事项

- **不要用真实的无权限账号**——直接构造无效 Token 即可验证认证层
- 无 Token 和无效 Token 是两个不同路径，必须分别测试
- API 权限测试无法替代 UI 权限测试（前端按钮显隐），UI 权限测试需在 Step 7 手工测试中覆盖
- 如果服务端有基于角色的权限控制（如 U-03 无同步权限但 Token 有效），需要单独准备测试账号

---

## 12. API 全量提交模式与字段保护验证

> 📌 基于 REQ-4216 Bug #15284 回归验证实战经验。IMS 的 saveOrUpdate 类接口采用**全量提交模式**，测试时必须了解其字段校验逻辑。

### 12.1 全量提交模式说明

IMS 的 saveOrUpdate（保存/更新）接口要求请求体包含完整的字段集合。对于"生效中"（status=20）状态的订单：

| 字段分类 | 字段示例 | 修改行为 |
|---------|---------|---------|
| **不可变字段** | salesOrderCode, orderNumber, amount | 必须传原值，修改 → code=10060050 拒绝 |
| **可变更字段** | customerOrderCode | 必须携带不可变字段原值一起提交，单独传 → code=10060050 拒绝 |

### 12.2 测试关键教训

**错误测试方式**（仅传可变字段）：
```json
// ❌ 缺少不可变字段原值 → code=10060050
{"id": 8152184550488301568, "customerOrderCode": "NEW-VALUE"}
```

**正确测试方式**（携带不可变字段原值）：
```json
// ✅ 携带不可变字段原值 → code=0
{
  "id": 8152184550488301568,
  "salesOrderCode": "DJF25/0013",
  "orderNumber": 2255,
  "amount": 124025.00,
  "customerOrderCode": "NEW-VALUE"
}
```

### 12.3 验证不可变字段保护的测试方法

```python
def test_immutable_field_protection(self, api_client, order):
    """验证不可变字段被后端保护"""
    original_sc = order["salesOrderCode"]
    
    # 尝试篡改不可变字段
    resp = api_client.post("/api/ims-sales/sales/order/info/saveOrUpdate", json={
        "id": order["id"],
        "salesOrderCode": "QA-HACKED"  # 尝试篡改
    })
    body = resp.json()
    assert body["code"] != 0, f"不可变字段应被拒绝, 实际 code={body['code']}"
    
    # 验证数据未被篡改
    resp = api_client.post("/api/ims-sales/sales/order/info", json={"id": order["id"]})
    assert resp.json()["data"]["salesOrderCode"] == original_sc
```

### 12.4 验证可变更字段的测试方法

```python
def test_mutable_field_change(self, api_client, order):
    """验证可变更字段修改成功（需携带不可变字段原值）"""
    new_value = "QA-UPDATE-TEST"
    
    # 必须携带不可变字段原值
    resp = api_client.post("/api/ims-sales/sales/order/info/saveOrUpdate", json={
        "id": order["id"],
        "salesOrderCode": order["salesOrderCode"],    # 原值
        "orderNumber": order["orderNumber"],           # 原值
        "amount": order["amount"],                     # 原值
        "customerOrderCode": new_value                 # 新值
    })
    body = resp.json()
    assert body["code"] == 0, f"可变更字段修改失败: {body.get('message')}"
    
    # 验证修改生效
    resp = api_client.post("/api/ims-sales/sales/order/info", json={"id": order["id"]})
    assert resp.json()["data"]["customerOrderCode"] == new_value
    
    # 恢复原值（cleanup）
    api_client.post("/api/ims-sales/sales/order/info/saveOrUpdate", json={
        "id": order["id"],
        "salesOrderCode": order["salesOrderCode"],
        "orderNumber": order["orderNumber"],
        "amount": order["amount"],
        "customerOrderCode": order["customerOrderCode"]  # 恢复
    })
```

### 12.5 排查指南

当 saveOrUpdate 返回 code=10060050 但你认为只修改了可变更字段时：
1. **检查请求体是否包含所有不可变字段原值** — 最常见原因
2. 即使不修改它们，也必须传原值
3. 如果 orderNumber/amount 在数据库中为 null，可以不传这些字段
4. 不要轻易判断为"过度拦截"bug — 先确认 API 的全量提交契约

> **教训**: REQ-4216 Bug #15284 回归验证时，初轮测试仅传 `customerOrderCode` 被拒（code=10060050），误判为"过度拦截回归"。用户指出后补充不可变字段原值，修改成功（code=0）。**测试前先理解 API 的提交模式（全量 vs 增量），避免误报。**
