# IMS SIT 环境测试数据定位技能

> **适用场景**: API 测试需要真实 SIT 生产数据（如订单 ID、客户 ID 等）但不知道具体的列表/查询 API 端点时，通过 Swagger 文档发现可用端点并定位目标数据。
>
> **前置条件**: `.env` 中已配置 `SIT_TOKEN` / `SIT_TENANT_ID` / `SIT_USER_ID`（通过 Token 提取技能获取）。

---

## 1. 概述

IMS 微服务使用 Spring Boot + Spring Cloud Gateway 架构，API 路径格式为：

```
/api/{service-name}/{controller-path}/{method}
```

每个后端服务（如 `ims-production-core`）部署了 Swagger `/v2/api-docs` 文档，可从中发现所有可用 API 端点。

当测试需要真实 SIT 数据（如"找一个草稿状态的生产订单"），但没有现成文档说明列表查询 API 时，使用本技能定位数据。

---

## 2. 四步定位法

### Step 1: 获取 Swagger API 文档

```python
import requests

# 目标服务的 Swagger 文档（v2 兼容性最好）
url = "http://test.fj.dtsimple.pro/api/{service-name}/v2/api-docs"
resp = requests.get(url, headers=auth_headers)
api_docs = resp.json()

# 提取所有路径
paths = list(api_docs.get("paths", {}).keys())
print(f"共 {len(paths)} 个 API 端点")
```

**已知服务列表**:

| 服务名 | Swagger URL | 端口 |
|--------|-----------|------|
| `ims-production-core` | `/api/ims-production-core/v2/api-docs` | 生产订单/排程/办单 |
| `ims-sales` | `/api/ims-sales/v2/api-docs` | 销售订单 |
| `ims-pc` | `/api/ims-pc/v2/api-docs` | PC 端业务 |

### Step 2: 筛选目标端点

```python
# 按关键词过滤
keywords = ["order", "production", "list", "page"]
for path in sorted(paths):
    if any(kw in path.lower() for kw in keywords):
        for method, spec in api_docs["paths"][path].items():
            summary = spec.get("summary", "")
            tags = spec.get("tags", [])
            print(f"  {method.upper():6s} {path}")
            print(f"         summary: {summary}")
```

**端点选择优先级**:
1. `page` — 分页查询（推荐，可控数据量）
2. `list` — 全量查询（慎用，数据量大时耗时）
3. `selectList` — 下拉选择查询（通常返回值/标签对）

### Step 3: 调用端点获取全量数据

```python
# 如果 page 端点被限，使用 list 获取全量（SIT 数据量通常可控）
data = requests.post(
    f"{BASE_URL}/api/ims-production-core/production/list",
    headers=auth_headers,
    json={},
    timeout=30
).json()

all_records = data.get("data", [])
print(f"总记录数: {len(all_records)}")
```

### Step 4: 按业务条件筛选

根据测试数据清单中的逻辑条件（状态、关联关系等）筛选：

```python
# 示例: 找草稿状态 + 有关联销售订单的生产订单
target = [o for o in all_records
          if o.get("status") == 0 and o.get("salesOrderCode")]

print(f"匹配: {len(target)} 条")
for o in target[:3]:
    print(f"  id={o['id']}, code={o.get('productionOrderCode')}, "
          f"salesOrder={o.get('salesOrderCode')}")
```

---

## 3. 实战案例: REQ-4216 生产订单数据定位

### 3.1 背景

- 需求: 老生产订单同步关联销售订单（5 字段覆盖）
- 测试需要 3 类生产订单:
  - **PO_VALID_DRAFT**: 草稿状态 + 已关联销售订单
  - **PO_COMPLETED**: 完成状态（40+）
  - **PO_NO_SALES_ORDER**: 草稿状态 + 无关联销售订单

### 3.2 发现过程

#### 阶段 1: 直接端点探测（全部 404）

```
POST /api/ims-production-core/production/order/list    → 404
POST /api/ims-production-core/production/order/page    → 404
POST /api/ims-production-core/production/plan/list     → 404
...
```

> 📌 **教训**: IMS 的 controller 路径命名不遵循 RESTful 惯例，不能通过猜测路径发现端点。

#### 阶段 2: Swagger 文档发现

```
GET /api/ims-production-core/v2/api-docs → HTTP 200
共 313 个 API 端点
```

关键发现:
```
POST /production/list          → 列表查询（慎用）
POST /production/page          → 分页
POST /production/selectList    → 通用选择查询
POST /production/sync/salesOrder → 同步 API（目标测试接口）
```

#### 阶段 3: 全量数据获取

```python
# /production/list 返回全量 1114 条生产订单
data = requests.post(
    "http://test.fj.dtsimple.pro/api/ims-production-core/production/list",
    headers=auth_headers,
    json={}
).json()
all_orders = data["data"]  # 1114 records
```

返回字段:
```
id, productionOrderCode, salesOrderCode, styleId, styleCode,
customerId, customerName, intoWarehouseDate, picturePath, status,
createBy, createTime, updateTime, sourceBizType, productionOrderDetailList
```

#### 阶段 4: 状态分布与筛选

```
status=0:  525 条 (草稿)
status=10:  47 条 (审核中)
status=20:  92 条 (生效)
status=30: 325 条 (已发布)
status=36: 117 条 (生产中)
status=40:   8 条 (完成)
```

筛选结果:
```
PO_VALID_DRAFT:     440 条 → id=8151414360528228352 (xinji_test_001~1)
PO_COMPLETED:         8 条 → id=8139860322908999680 (DSC24/0002)
PO_NO_SALES_ORDER:   85 条 → id=8140538464392810496 (MO2607050001)
```

### 3.3 写入 .env

```bash
REQ4216_PO_VALID_DRAFT=8151414360528228352
REQ4216_PO_COMPLETED=8139860322908999680
REQ4216_PO_NO_SALES_ORDER=8140538464392810496
```

### 3.4 通用化脚本模板

```python
# scripts/discover_and_locate.py
"""通用的 IMS 数据定位脚本模板"""

import os, json, requests
from pathlib import Path

# === 配置区 ===
SERVICE_NAME = "ims-production-core"    # 目标服务
LIST_ENDPOINT = "/production/list"      # 发现的全量查询端点
FILTER_CONDITIONS = {
    "PO_VALID_DRAFT": lambda o: o.get("status") == 0 and o.get("salesOrderCode"),
    "PO_COMPLETED": lambda o: o.get("status", 0) >= 40,
    "PO_NO_SALES_ORDER": lambda o: o.get("status") == 0 and not o.get("salesOrderCode"),
}
BASE_URL = "http://test.fj.dtsimple.pro"

# === 加载凭证 ===
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ[k] = v.strip()

HEADERS = {
    "Authorization": os.environ.get("SIT_TOKEN", ""),
    "fuly-tenant-id": os.environ.get("SIT_TENANT_ID", ""),
    "fuly-user-id": os.environ.get("SIT_USER_ID", ""),
    "Content-Type": "application/json",
}

# === 获取数据 ===
url = f"{BASE_URL}/api/{SERVICE_NAME}{LIST_ENDPOINT}"
resp = requests.post(url, headers=HEADERS, json={}, timeout=30)
all_records = resp.json().get("data", [])

# === 状态分布统计 ===
from collections import Counter
status_dist = Counter(o.get("status") for o in all_records)
print("=== Status Distribution ===")
for s, c in sorted(status_dist.items()):
    print(f"  status={s}: {c}")

# === 筛选目标数据 ===
print("\n=== Target Data ===")
for label, condition in FILTER_CONDITIONS.items():
    matches = [o for o in all_records if condition(o)]
    print(f"\n{label}: {len(matches)} found")
    if matches:
        o = matches[0]
        print(f"  id={o['id']}, code={o.get('productionOrderCode')}, "
              f"status={o.get('status')}")
```

---

## 4. Swagger 端点命名规律

### 4.1 Controller 路径模式

| 模式 | 示例 | 说明 |
|------|------|------|
| 业务名小写 | `/production/page` | 最常见，controller 名小写 |
| 业务名驼峰 | `/productionOrder/listMarker` | V2 兼容接口 |
| 业务名+子模块 | `/production/order/detail/orderDetailPage` | 多级嵌套 |
| 外部接口 | `/external/cpo/syncToStyle` | 外部系统对接 |

### 4.2 常用查询端点关键词

| 关键词 | 含义 | 返回格式 |
|--------|------|---------|
| `page` | 分页查询 | `{records: [...], total: N}` |
| `list` | 全量列表 | `[{...}, ...]` (慎用) |
| `selectList` | 下拉选择 | `[{value: "x", label: "x"}, ...]` |
| `detail/{id}` | 单条详情 | `{...}` |
| `basicInfo/{id}` | 基本信息 | `{...}` |

### 4.3 权限注意事项

- Swagger docs 不需要特殊权限即可访问
- list/page 端点需要 Bearer Token + fuly-tenant-id + fuly-user-id
- 部分端点有角色权限限制（返回 401 unauthorized）

---

## 5. 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| `/v2/api-docs` 返回 404 | 服务名拼写错误或未部署 | 检查 Gateway 日志确认服务名 |
| page 端点返回 records=[] 但 total>0 | 查询参数格式不对 | 检查 Swagger 中 parameters 定义 |
| list 端点超时 | 数据量过大 | 改用 page 端点分页 |
| 筛选结果为空 | 该 SIT 企业不存在对应状态的数据 | 放宽筛选条件或换企业 |
| 401 unauthorized | Token 过期 | 重新运行 Token 提取脚本 |
| 返回 JSON 字段名未知 | 不同服务字段名不一致 | 打印第一条记录的所有 key |

---

## 6. 与 API 测试的集成

定位到的数据 ID 写入 `.env` 后，API 测试 conftest.py 通过 `os.environ.get()` 读取：

```python
# conftest.py
@pytest.fixture(scope="session")
def po_ids():
    return {
        "PO_VALID_DRAFT": os.environ.get("REQ4216_PO_VALID_DRAFT"),
        "PO_COMPLETED": os.environ.get("REQ4216_PO_COMPLETED"),
        "PO_NO_SALES_ORDER": os.environ.get("REQ4216_PO_NO_SALES_ORDER"),
    }
```

测试用例使用:
```python
def test_forward_sync_success(self, po_ids):
    po_id = po_ids.get("PO_VALID_DRAFT")
    if not po_id:
        pytest.skip("PO_VALID_DRAFT ID not configured")
    # ... execute test
```

---

## 7. 适用边界

| 适用 | 不适用 |
|------|--------|
| SIT 环境，数据量可控 | 生产环境（全量查询不可行） |
| 服务有 Swagger 文档 | 无 Swagger 的服务（需联系开发获取端点） |
| 通过 Token 可访问 API | 需要特殊权限的端点 |
| 目标数据在 SIT 中存在 | SIT 中不存在对应状态的数据 |

---

## 8. 多款号/多明细数据发现模式

> 📌 基于 REQ-4216 v3.0 多款号同步测试实战经验。当 IMS 列表 API 返回**扁平结构**（一行对应一条明细而非一个主实体）时，使用分组策略发现"一对多"关系数据。

### 8.1 问题背景

部分 IMS 列表 API（如 `/api/ims-production-core/production/list`）返回的每行记录实际是**主实体+明细的 JOIN 结果**——一行对应一个款号明细（style detail），而非一个生产订单。同一生产订单的不同款号会以多行形式返回。

```json
// 同一生产订单 "LMF24/0001-5" 的 2 条款号各返回一行
{"id": "5233878127846985728", "productionOrderCode": "LMF24/0001-5", "styleCode": "KH031301", "salesOrderCode": "LMF24/0001-1"}
{"id": "5212190257499443200", "productionOrderCode": "LMF24/0001-5", "styleCode": "KH031302", "salesOrderCode": "LMF24/0001"}
```

> ⚠️ **关键认知**: `productionOrderDetailList` 字段虽然存在但始终为 `"[]"`（空 JSON 字符串），不能用于判断多款号。唯一可靠的判断方式是按 `productionOrderCode` 分组。

### 8.2 分组发现脚本

```python
from collections import defaultdict

# 获取全量数据
resp = requests.post(f"{BASE}/api/ims-production-core/production/list",
                     headers=headers, json={"pageSize": 500}, timeout=30)
orders = resp.json().get("data", [])

# 按 productionOrderCode 分组 — 出现次数 > 1 = 多款号
code_map = defaultdict(list)
for o in orders:
    code_map[o["productionOrderCode"]].append(o)

multi_style = {k: v for k, v in code_map.items() if len(v) >= 2}
print(f"多款号生产订单: {len(multi_style)}")
```

### 8.3 筛选"关联不同销售订单"的订单

对于多款号同步测试（TC-PROD-SYNC-014），需要找到**不同款号关联不同 SO** 的订单：

```python
# 筛选: 草稿状态 + 2+款号 + 不同SO
for code, styles in multi_style.items():
    draft_styles = [s for s in styles if s.get("status") == 0]
    if len(draft_styles) < 2:
        continue
    so_codes = set(s.get("salesOrderCode") for s in draft_styles)
    if len(so_codes) >= 2:  # 款号关联不同的销售订单
        print(f"✅ {code}: {len(draft_styles)} 款号 → SO: {so_codes}")
        for s in draft_styles:
            print(f"     id={s['id']} style={s['styleCode']} → SO={s['salesOrderCode']}")
```

### 8.4 数据写入 .env

发现的每条款号明细各自有独立的 `id`，需分别写入：

```bash
# LMF24/0001-5: 2 款号关联不同 SO
REQ4216_PO_MULTI_STYLE_1=5233878127846985728   # KH031301 → SO=LMF24/0001-1
REQ4216_PO_MULTI_STYLE_2=5212190257499443200   # KH031302 → SO=LMF24/0001
```

### 8.5 测试策略

对于"多对多"扁平数据，测试策略有两种：

| 策略 | 适用场景 | 示例 |
|------|---------|------|
| **逐 ID 独立调用** | API 按明细 ID 操作 | 分别 sync style1 和 style2，验证各自响应 |
| **独立页面验证** | UI 每个明细有独立详情页 | 分别导航到 style1 和 style2 详情页，验证同步按钮 |

> 📌 **REQ-4216 实践**: 生产订单详情页 URL `/pc/#/production/plan/order/detail?id={id}` 中的 `id` 是款号明细 ID，每条款号独立一个页面。连续同步两款号，验证互不干扰。

---

## 9. KOALA 网关隔离检测

> 📌 基于 REQ-4216 v3.0 ims-sales 模块发现实战经验。当目标模块的 UI 和 API 均不可达时，快速判断是否为 KOALA 网关隔离并决策测试策略。

### 9.1 问题背景

尝试访问 ims-sales 模块时：
- 所有 UI 路由探测返回 404（`/pc/#/trade/sales/order`、`/pc/#/sales/order/detail` 等）
- POST API 返回 405 Method Not Allowed
- GET API 返回 200 但内容是 HTML（SPA 入口页），不是 JSON
- 仪表盘快捷入口不包含"销售订单"模块

### 9.2 探测脚本

```python
import requests

BASE = "http://test.fj.dtsimple.pro"
headers = {"Authorization": token, ...}

koala_probes = [
    ("GET",  "/koala/api/ims-sales/salesOrder/list"),
    ("POST", "/koala/api/ims-sales/salesOrder/list"),
    ("GET",  "/koala/api/ims-sales/salesOrder/page"),
    ("POST", "/koala/api/ims-sales/salesOrder/page"),
]

for method, path in koala_probes:
    resp = requests.request(method, f"{BASE}{path}", headers=headers, timeout=10)
    status = resp.status_code
    is_html = resp.text.strip().startswith("<!doctype") or resp.text.strip().startswith("<html")
    print(f"{method} {path} → {status} {'(HTML)' if is_html else '(JSON)'}")
```

### 9.3 判断标准

| 现象 | 含义 | 策略 |
|------|------|------|
| POST → 405 + GET → 200(HTML) | **KOALA 网关隔离** — API 仅通过网关内部调用 | UI 不可达，Pivot 到 API 级测试 |
| 所有 UI 路由 → 404 | 模块的 SPA 路由未在 PC 端注册 | 通过仪表盘或低代码配置确认正确路由 |
| 仪表盘无入口 | 当前租户/用户无该模块权限 | 确认是否需要切换企业或申请权限 |

### 9.4 Pivot 策略

当确认模块为 KOALA 网关隔离后：

1. **放弃 E2E UI 测试** — 目标页面无法通过浏览器访问
2. **API 级测试补充** — 通过该模块暴露给其他服务的 API 间接验证
3. **记录阻断原因** — 在自动化测试报告中标注 "ims-sales UI 不可达（KOALA 网关隔离）"
4. **转手工测试** — 在 Step 7 手工测试中覆盖 UI 交互场景

> 📌 **REQ-4216 实践**: 销售订单编辑测试（TC-SO-EDIT-001~009）和附件测试（TC-SO-ATT-001~004）因 ims-sales UI 不可达转为 Step 7 手工测试。自动化测试通过 API 参数校验、权限、错误码等维度补充覆盖。

### 9.5 API 路径格式纠正 ⚠️

> 📌 基于 REQ-4216 Step 7 突破性发现。KOALA 网关隔离导致 UI 不可达，但 **API 仍可通过正确路径访问**。

之前的探测使用了错误的路径格式 `/salesOrder/...`（驼峰），实际 ims-sales 的 controller 路径为 `/sales/order/...`（点号分隔）。**Swagger `/v2/api-docs` 是关键**——通过 Swagger 文档发现真实路径后，API 测试即可正常进行。

| 之前错误路径（404） | Swagger 发现的正确路径 | 实际响应 |
|------|------|:---:|
| `/api/ims-sales/salesOrder/list` | `/api/ims-sales/sales/order/page` | code=0, total=1152 |
| `/api/ims-sales/salesOrder/info` | `/api/ims-sales/sales/order/info` | code=0 |
| `/api/ims-sales/salesOrder/saveOrUpdate` | `/api/ims-sales/sales/order/info/saveOrUpdate` | code=0 |

**教训**: 当 API 路径返回 404 时：
1. 先访问 `/api/{service-name}/v2/api-docs` 获取 Swagger 文档
2. 在 Swagger 中搜索关键词（如 "order"）找到真实路径
3. **不要假设路径格式**（如 `/salesOrder/` vs `/sales/order/`）

> 📌 **REQ-4216 Step 7 实践**: 通过 Swagger 发现正确路径后，成功直接调用 ims-sales API 验证不可变更字段保护，发现 Bug #15284（saveOrUpdate 未保护 salesOrderCode/orderNumber/amount）。
