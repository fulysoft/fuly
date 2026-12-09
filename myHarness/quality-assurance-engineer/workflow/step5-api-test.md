# Step 5: API 测试

> 📋 返回导航: [工作流总览](../references/README.md)
> 前置: [Step 4: 测试准备](step4-test-preparation.md) 完成
> 📋 测试角色: 质量保证工程师
> 📚 相关规范: [API 测试规范](../skills/api-test-spec.md)
> 🔧 辅助工具: [IMS Token 提取](../skills/ims-token-extraction.md)

---

## 上下文交接

### 本阶段输入

> ⚠️ 以下均为**强制依赖**，缺一不可，否则不得进入 API 测试。

| 来源 | 内容 | 获取方式 |
|------|------|----------|
| **Step 1 产出（强制）** | 测试需求分析文档 | `workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md` |
| **Step 2 产出（强制）** | 测试用例文档（接口部分） | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` |
| **Step 4 产出（强制）** | 测试环境配置 | `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml` |
| **Step 4 产出（强制）** | 环境健康检查报告 | `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md` |
| **Step 4 产出（强制）** | 测试数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` |
| QA SKILL | API 测试规范 | [API 测试规范](../skills/api-test-spec.md) |
| 知识库 MCP | API 接口文档 | `knowledge_get_doc`，后端技术文档中的接口定义 |

### 本阶段产出

| 产物 | 路径 | 用途 |
|------|------|------|
| API 测试脚本 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-api-tests/` | 可重复执行的接口测试代码 |
| API 测试报告 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-api-test-report.md` | 测试结果报告 |
| API 测试 Bug 汇总表 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-api-bug-summary.md` | API 测试阶段发现的 Bug 跟踪汇总（含禅道 Bug ID） |

### 传递给下一阶段的关键信息

- API 测试覆盖率
- 接口缺陷清单（含禅道 Bug ID）
- 测试脚本可复用性
- API 测试 Bug 汇总表（供 Step 7 统一管理）

### 📌 上下文清理

进入 Step 6 时，可释放：
- 具体的接口测试代码（保留测试报告）
- 详细的请求/响应数据（保留缺陷清单和 Bug 汇总表）

---

## 目标

按照 API 测试规范，对系统 API 接口进行全面测试，验证接口的正确性、健壮性和性能。

---

## 输入

> ⚠️ 以下均为**强制依赖**，缺一不可。

1. **测试需求分析文档**（`workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md`）
2. **测试用例文档**（`workflow/{REQ-ID}/{REQ-ID}-test-cases.md`，接口测试部分）
3. **测试数据**（`workflow/{REQ-ID}/{REQ-ID}-test-data/`）
4. **API 测试规范**（参见 [API 测试规范](../skills/api-test-spec.md)）
5. **API 接口文档**（后端技术文档中的接口定义）

---

## ⛓️ 前置步骤完成确认（强制）

> ⚠️ **阻断规则**：本步骤开始执行前，必须先确认 Step 1、Step 2 和 Step 4 已全部完成。任一条件不满足则**阻断**，必须先完成前置步骤。

### 前置步骤产出物检查

| 前置步骤 | 必检产出物 | 检查方式 | 状态 |
|---------|-----------|---------|:----:|
| Step 1 | 测试需求分析文档 | `workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md` **文件存在** | ⬜ |
| Step 2 | 测试用例文档（接口部分） | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` **文件存在**，且含 A- 前缀用例 | ⬜ |
| Step 4 | 测试环境配置 | `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml` **文件存在** | ⬜ |
| Step 4 | 环境健康检查报告 | `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md`，所有阻塞检查通过 | ⬜ |
| Step 4 | 测试数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` 目录存在，数据文件齐全 | ⬜ |

### 通过标准

- [ ] Step 1 测试需求分析文档存在（API 测试范围来源）
- [ ] Step 2 测试用例文档存在且包含接口测试用例
- [ ] Step 4 测试环境已配置且健康检查通过
- [ ] Step 4 测试数据已准备完毕

### 阻断处理

如果上述检查未通过：
1. **立即停止**本步骤执行
2. 输出缺失的产出物清单及对应的前置步骤
3. 给出明确的返回指引：
   - Step 1 未完成 → 返回 [Step 1: 需求分析](step1-requirement-analysis.md)
   - Step 2 未完成 → 返回 [Step 2: 测试用例设计](step2-test-case-design.md)
   - Step 4 未完成 → 返回 [Step 4: 测试准备](step4-test-preparation.md)
4. 所有前置步骤完成后，重新执行本检查

### 🔐 人工确认门禁（强制）

> ⚠️ **必须人工确认，不得自动跳过。** 用户未明确确认前，不得执行本步骤的任何操作。

在执行本步骤之前，必须向用户提交确认请求：

```
═══════════════════════════════════════════════════════
  Step 5: API 测试 — 执行确认
═══════════════════════════════════════════════════════

前置步骤完成情况：
  ✅ / ❌ Step 1: 测试需求分析文档 — 已就绪
  ✅ / ❌ Step 2: 测试用例文档（含接口部分） — 已就绪
  ✅ / ❌ Step 4: 环境健康检查 — 全部通过，测试数据已准备完毕

本步骤将执行：
  • 读取 API 测试规范
  • 梳理接口清单（按类别分组）
  • 设计接口测试用例（正向 + 反向 + 边界 + 性能）
  • IMS REST/MCP 混合测试
  • 准备接口测试数据
  • 编写 pytest API 测试脚本
  • 执行测试 → 收集结果
  • 编写 API 测试报告
  • 人工审核通过

请确认是否开始执行 Step 5：
  1. ✅ 确认开始 → 进入 API 测试
  2. ❌ 暂不执行 → 保留当前状态
  3. ↩️ 返回 Step 4 → 完善测试准备
```

**确认规则**：
- 用户未明确回复"确认"/"开始"/"✅"/"yes"/"y"前，**不得执行本步骤的任何操作**
- 用户选择"暂不执行"时，保留所有产出物，等待用户后续指令
- 用户选择"返回 Step 4"时，跳转到 [Step 4: 测试准备](step4-test-preparation.md)

---

## 执行步骤

### Step 5.0: 环境与数据前置校验（Preflight）⭐ 新增

> ⚠️ **设计原则**：每个测试执行步骤必须独立验证自己的环境和数据，不依赖"Step 4/4.5 已经跑过了"这一假设。
> 本 Preflight 适用于**首次执行**和**重跑**两种场景，确保每次 Step 5 启动时，环境和数据状态都是确定且可验证的。

#### 5.0.1 环境确认

##### 1. 读取环境信息

从以下两个来源交叉验证当前测试环境：

| 来源 | 文件/字段 | 内容 |
|------|----------|------|
| 环境标记文件 | `workflow/{REQ-ID}/.current_env` | `env`、`url`、`enterprise` |
| 运行状态文件 | `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml` → `environment.selected` | 当前环境 key |

**校验规则**：
- 两个来源的 `env` 必须一致
- 若任一来源缺失，阻断并引导用户执行环境确认
- 若两者不一致，以 `.current_env` 为准，更新 `run-state.yaml`

##### 2. 输出环境确认摘要

```
═══════════════════════════════════════════════════════
  Step 5 API 测试 — 环境确认
═══════════════════════════════════════════════════════

当前测试环境: {env_key} ({env_url})
目标企业:     {enterprise_name} / 无需选择
API Base URL: {base_url}/api/
执行模式:     {mode} (第 {run_number} 次执行)
配置来源:     workflow/{REQ-ID}/{REQ-ID}-test-config.yaml

✅ 环境信息一致，继续执行
如需切换环境，请返回 master.md 重新路由
```

##### 3. 异常处理

| 异常场景 | 处理方式 |
|----------|---------|
| `.current_env` 不存在 | 阻断，引导返回 [Step 4: 测试准备](step4-test-preparation.md) 执行环境选择 |
| `run-state.yaml` 缺失 | 阻断，引导返回 [Step 1: 需求分析](step1-requirement-analysis.md) 初始化运行状态 |
| 两者 `env` 不一致 | 输出差异对比，询问用户以哪个为准 |

#### 5.0.2 测试数据就绪检查

##### 1. 数据目录完整性

检查 `workflow/{REQ-ID}/{REQ-ID}-test-data/` 目录结构：

| 检查项 | 路径 | 通过标准 |
|--------|------|---------|
| 数据目录存在 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` | 目录存在 |
| 基础数据 | `test-data/base/` | 至少 1 个 JSON 文件 |
| 参数化数据 | `test-data/params/` | 至少 1 个数据文件（CSV/JSON） |
| 配置数据 | `test-data/config/` | `test_config.yaml` 存在 |
| 数据工厂 | `test-data/factory/` | `base_factory.py` 存在 |

##### 2. API 测试数据对照

根据测试用例文档中 A- 前缀用例的数据需求，逐项对照：

```markdown
### API 测试数据就绪检查

| 用例 ID | 接口 | 所需数据文件 | 状态 | 备注 |
|---------|------|------------|:---:|------|
| TC-API-001 | POST /api/v1/auth/login | test-data/base/users.json | ✅ | — |
| TC-API-002 | GET /api/v1/users | test-data/params/search_params.csv | ✅ | — |
| TC-API-003 | POST /api/v1/orders | test-data/base/orders.json | ❌ | 文件缺失 |
```

##### 3. 数据格式校验

对检查到的数据文件进行基本格式校验（JSON/CSV/YAML 可解析）。

##### 4. 校验结果处理

```
测试数据就绪检查结果：
  ✅ 数据目录完整 (5/5 子目录)
  ✅ API 测试数据覆盖: {n}/{m} 个用例
  ❌ 缺失数据: {列出缺失文件}

若存在缺失：
  1. ↩️ 返回 Step 4 → 补充测试数据
  2. ⚡ 跳过缺失用例 → 仅执行数据齐全的测试，缺失用例标记为"阻塞"
  3. 📥 从知识库恢复 → 如上次已上传数据备份
```

#### 5.0.3 API 连通性快速验证

##### 1. 认证探测

调用认证探测脚本验证目标环境可达：

```bash
python scripts/auth_probe.py --env {selected_env} --terminal {account_type}
```

##### 2. Token 获取验证

尝试获取 API Token，确认凭证有效：

```python
from claude_tests import auth_manager
token = auth_manager.get_token("{account_type}", env="{selected_env}")
assert token is not None, "Token 获取失败 — 请检查凭证"
```

##### 3. 验证结果

| 检查项 | 状态 | 耗时 | 备注 |
|--------|:---:|:---:|------|
| 认证端点可达 | ✅/❌ | __ms | |
| Token 获取 | ✅/❌ | __ms | |
| API 响应正常 | ✅/❌ | __ms | |

> ⚠️ 任一检查失败 → 查阅 [debug-playbook.yaml](../../config/debug-playbook.yaml) → 修复后重新执行 Preflight → 全部通过后才进入 Step 5.1。

#### 5.0.4 Preflight 通过确认

所有检查通过后，输出汇总并更新运行状态：

```
═══════════════════════════════════════════════════════
  Step 5 API 测试 — Preflight 通过 ✅
═══════════════════════════════════════════════════════

环境确认:   ✅ sit (http://test.fj.dtsimple.pro)
数据就绪:   ✅ {n}/{n} 数据文件完整
API 连通:   ✅ 认证端点可达，Token 获取正常

→ 进入 Step 5.1: 读取 API 测试规范
```

**更新 run-state.yaml**：

```yaml
environment:
  confirmed_by_preflight:
    step5:
      checked_at: "{当前时间}"
      status: "passed"
test_data:
  last_validated_at: "{当前时间}"
  integrity_check: "passed"
```

---

### Step 5.1: 读取 API 测试规范

#### 1. 检查规范文件

参见 [API 测试规范](../skills/api-test-spec.md) 了解完整的请求/响应格式、状态码、认证方式和性能基线。

**规范核心内容**：
- 请求/响应格式规范
- 状态码与认证方式
- 性能基线指标
- IMS REST/MCP 混合测试规则
- **IMS 全量提交模式与字段保护**（saveOrUpdate 等接口的不可变字段校验、code=10060050 排查，见 [§12](../skills/api-test-spec.md)）

#### 2. 规范不可用时的处理

如果规范文件不完整，使用 [API 测试规范](../skills/api-test-spec.md) 中内置的默认规范。

**默认规范要点**（当规范文件不完整时使用）：

| 维度 | 默认规范 |
|------|---------|
| 请求格式 | JSON，Content-Type: application/json |
| 响应格式 | JSON，包含 code/message/data 字段 |
| 状态码 | 200 成功，4xx 客户端错误，5xx 服务端错误 |
| 认证方式 | Bearer Token（JWT） |
| 超时设置 | 请求超时 30 秒 |

---

### Step 5.2: 梳理接口清单

#### 1. 从开发方案提取接口

从后端技术文档中提取所有需要测试的 API 接口：

```markdown
### 接口清单

| 接口名称 | 请求方法 | 接口路径 | 优先级 | 测试状态 |
|----------|---------|---------|--------|---------|
| 用户登录 | POST | /api/v1/auth/login | P0 | 待测试 |
| 获取用户列表 | GET | /api/v1/users | P1 | 待测试 |
| 创建订单 | POST | /api/v1/orders | P0 | 待测试 |
| 获取订单详情 | GET | /api/v1/orders/{id} | P1 | 待测试 |
```

#### 2. 接口分类

| 类别 | 接口数量 | 说明 |
|------|---------|------|
| 认证接口 | {数量} | 登录、登出、Token 刷新 |
| 用户接口 | {数量} | 用户 CRUD |
| 业务接口 | {数量} | 核心业务功能 |
| 查询接口 | {数量} | 列表查询、详情查询 |

---

### Step 5.3: 设计接口测试用例

基于测试用例文档中的接口测试部分，细化每个接口的测试场景：

#### 1. 正向测试

验证接口在正常输入下的正确行为：

```markdown
#### TC-API-001: 用户登录 - 正向测试

- **接口**: POST /api/v1/auth/login
- **请求参数**:
  ```json
  {
    "username": "admin_test",
    "password": "Admin@12345"
  }
  ```
- **预期结果**:
  - 状态码: 200
  - 响应体:
    ```json
    {
      "code": 0,
      "message": "success",
      "data": {
        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "expires_in": 7200
      }
    }
    ```
- **验证点**:
  - Token 不为空
  - Token 格式正确（JWT）
  - expires_in > 0
```

#### 2. 反向测试

验证接口在异常输入下的错误处理：

```markdown
#### TC-API-002: 用户登录 - 密码错误

- **接口**: POST /api/v1/auth/login
- **请求参数**:
  ```json
  {
    "username": "admin_test",
    "password": "wrong_password"
  }
  ```
- **预期结果**:
  - 状态码: 401
  - 响应体:
    ```json
    {
      "code": 401001,
      "message": "密码错误",
      "data": null
    }
    ```
- **验证点**:
  - 状态码为 401
  - code 为 401001
  - message 包含"密码错误"
```

#### 3. 边界测试

验证接口在边界值下的行为：

```markdown
#### TC-API-003: 用户名长度边界

- **接口**: POST /api/v1/auth/login
- **测试场景**:
  - 用户名长度为 6（最小值）
  - 用户名长度为 20（最大值）
  - 用户名长度为 5（低于最小值）
  - 用户名长度为 21（超过最大值）
```

#### 4. 性能测试

验证接口的响应时间：

```markdown
#### TC-API-PERF-001: 用户登录性能

- **接口**: POST /api/v1/auth/login
- **性能基线**:
  - 平均响应时间: ≤ 500ms
  - P95 响应时间: ≤ 1000ms
  - P99 响应时间: ≤ 2000ms
- **测试方法**:
  - 并发请求数: 10
  - 请求次数: 100
```

---

### Step 5.3.1: IMS REST/MCP 混合测试

#### 1. 测试流水线

当涉及 API 契约、MCP 工具或数据驱动接口回归时，执行以下流水线：

```
contract lint → preflight → setup → REST/MCP/hybrid tests → always cleanup → report/traceability
```

#### 2. 核心规则

| 规则 | 说明 |
|------|------|
| MCP tool 不得绕过 API contract | 租户/scope 校验和 side-effect gate 必须执行 |
| 参数先 validate 后 autofill | 不得静默补业务必填字段 |
| 凭据仅来自 secret reference | 日志只记录脱敏 hash；生产地址默认 deny |
| 写操作需要 owner tag | 幂等键；失败仍执行逆序清理 |

#### 3. API 测试报告区分

| 类别 | 说明 |
|------|------|
| 测试框架缺陷 | 测试代码问题，非产品缺陷 |
| 服务端观察行为 | 服务端返回异常，需确认是否为缺陷 |
| 契约漂移 | API 与文档不一致，需更新文档或修复代码 |
| 产品缺陷 | 功能逻辑错误，需修复 |

知识库仅在人工确认后回写。

---

### Step 5.4: 准备接口测试数据

从 Step 4 的测试数据中加载接口测试所需的数据，使用项目共享模块 `claude_tests` 统一管理配置和 API 调用：

> 📌 **共享模块说明**: `.claude/config/` 下的 YAML 文件 + `.claude/claude_tests/` 下的 Python 模块提供了统一的配置加载、API 客户端基类和认证管理。详见 [配置抽离方案](../references/config-extraction-plan.md)。

```python
# workflow/{REQ-ID}/{REQ-ID}-api-tests/conftest.py
"""API 测试配置 — 使用 claude_tests 共享模块"""

import sys
import json
from pathlib import Path
import pytest

# 将 .claude/ 加入 Python path，以便导入 claude_tests
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '.claude'))

from claude_tests import get_config, BaseAPIClient, auth_manager

# 加载需求级配置
CONFIG = get_config("workflow/{REQ-ID}/{REQ-ID}-test-config.yaml")


@pytest.fixture(scope="session")
def test_config():
    """测试配置（共享模块单例，此处返回供直接访问）"""
    return CONFIG


@pytest.fixture(scope="session")
def base_url():
    """获取 API 基础 URL — 从 environments/{env}.yaml 加载"""
    from claude_tests.config_loader import ConfigLoader
    # 环境 URL 从 environments/{env}.yaml 读取
    env_name = CONFIG.env_name
    env_file = Path(__file__).resolve().parent.parent / 'environments' / f'{env_name}.yaml'
    if env_file.exists():
        import yaml
        with open(env_file, 'r', encoding='utf-8') as f:
            env_data = yaml.safe_load(f)
        return env_data.get('url', '')
    # 回退：从需求配置中获取
    return CONFIG._req.get('environment', {}).get('url', '')


@pytest.fixture(scope="session")
def api_client(base_url):
    """
    API 客户端 fixture — 自动注入固定 Header、参数、超时。
    使用 AuthManager 缓存 Token，所有测试共享同一登录会话。
    """
    client = BaseAPIClient(base_url)

    # 通过 AuthManager 获取 Token（首次登录，后续命中缓存）
    account_type = CONFIG.get_requirement_overrides().get("account_type", "pc")
    auth_manager.get_token(account_type, api_client=client)

    yield client
    client.close()


@pytest.fixture(scope="session")
def test_users():
    """加载测试用户数据"""
    data_path = Path(__file__).resolve().parent.parent / 'test-data' / 'base' / 'users.json'
    with open(data_path, 'r', encoding='utf-8') as f:
        return json.load(f)['users']
```

---

### Step 5.5: 编写接口测试脚本

按照 API 测试规范编写自动化测试代码：

#### 1. 测试脚本结构

```
workflow/{REQ-ID}/{REQ-ID}-api-tests/
├── conftest.py              # 测试配置（引用 claude_tests 共享模块）
├── test_auth.py             # 认证接口测试
├── test_users.py            # 用户接口测试
├── test_orders.py           # 订单接口测试
├── utils/
│   ├── assertions.py        # 自定义断言
│   └── data_loader.py       # 数据加载工具
└── reports/                 # 测试报告目录
```

> 📌 **API 客户端**: 不再需要在 `utils/` 中自行封装 API 客户端。项目共享模块 `.claude/claude_tests/api_client.py` 提供了 `BaseAPIClient` 基类，已自动处理固定 Header 注入、Query 参数拼装、超时、重试和认证。测试脚本直接使用 conftest.py 中的 `api_client` fixture 即可。

#### 2. 测试脚本示例

```python
# workflow/{REQ-ID}/{REQ-ID}-api-tests/test_auth.py
"""认证接口测试 — 使用 BaseAPIClient 共享基类"""

import pytest


class TestAuth:
    """认证接口测试"""

    def test_login_success(self, api_client, test_users):
        """测试登录成功"""
        user = test_users[0]
        # api_client 已自动注入 Content-Type, X-Requested-With 等固定 Header
        response = api_client.post("/api/v1/auth/login", json_data={
            "username": user['username'],
            "password": user['password']
        })

        # 验证状态码
        assert response.status_code == 200

        # 验证响应体结构
        data = response.json()
        assert data['code'] == 0
        assert data['message'] == "success"
        assert 'token' in data['data']
        assert data['data']['expires_in'] > 0

    def test_login_wrong_password(self, api_client, test_users):
        """测试登录密码错误"""
        user = test_users[0]
        response = api_client.post("/api/v1/auth/login", json={
            "username": user['username'],
            "password": "wrong_password"
        })

        # 验证状态码
        assert response.status_code == 401

        # 验证错误码
        data = response.json()
        assert data['code'] == 401001
        assert "密码错误" in data['message']

    def test_login_user_not_found(self, api_client):
        """测试用户不存在"""
        response = api_client.post("/api/v1/auth/login", json={
            "username": "nonexistent_user",
            "password": "any_password"
        })

        assert response.status_code == 404
        data = response.json()
        assert data['code'] == 404001

    @pytest.mark.parametrize("username,password,expected_code", [
        ("", "password", 400),  # 用户名为空
        ("username", "", 400),  # 密码为空
        ("a" * 5, "password", 400),  # 用户名过短
        ("a" * 21, "password", 400),  # 用户名过长
    ])
    def test_login_validation(self, api_client, username, password, expected_code):
        """测试登录参数校验"""
        response = api_client.post("/api/v1/auth/login", json={
            "username": username,
            "password": password
        })

        assert response.status_code == expected_code
```

#### 4. 数据驱动测试

```python
# workflow/{REQ-ID}/{REQ-ID}-api-tests/test_search.py
"""搜索接口测试 - 数据驱动"""

import pytest
import csv
import json

def load_csv_params(filepath):
    """加载 CSV 参数"""
    params = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            params.append(row)
    return params

class TestSearch:
    """搜索接口测试"""

    @pytest.mark.parametrize("params", load_csv_params("../test-data/params/search_params.csv"))
    def test_search_with_params(self, api_client, auth_headers, params):
        """数据驱动搜索测试"""
        response = api_client.get(
            "/api/v1/search",
            params={
                "keyword": params['keyword'],
                "page": params['page'],
                "size": params['size']
            },
            headers=auth_headers
        )

        assert response.status_code == int(params['expected_code'])

        if params['expected_code'] == "200":
            data = response.json()
            assert data['code'] == 0
            assert len(data['data']['items']) > 0
```

---

### Step 5.6: 执行接口测试

#### 1. 运行测试

```bash
cd workflow/{REQ-ID}/{REQ-ID}-api-tests

# 运行所有测试
pytest -v

# 运行特定测试类
pytest test_auth.py -v

# 生成测试报告
pytest --html=reports/api-test-report.html --self-contained-html

# 生成覆盖率报告
pytest --cov=. --cov-report=html
```

#### 2. 收集测试结果

```markdown
### 测试结果汇总

| 测试类 | 用例数 | 通过 | 失败 | 跳过 | 通过率 |
|--------|--------|------|------|------|--------|
| TestAuth | 10 | 9 | 1 | 0 | 90% |
| TestUsers | 15 | 15 | 0 | 0 | 100% |
| TestOrders | 20 | 18 | 2 | 0 | 90% |
| **总计** | **45** | **42** | **3** | **0** | **93.3%** |
```

---

### Step 5.6.1: 失败用例自动提单到禅道

> ⚠️ **关键步骤**：API 测试执行完成后，立即将失败用例通过 MCP 工具自动提交到禅道系统，避免遗漏。

#### 1. 提单前置检查

在提单前，确认禅道连接正常：

```
zentao_ping()
```

**如果连接失败**：提示用户完成 [前置 P2: 禅道凭证配置](../../../init-workflow/phase2-zentao-setup.md)，**阻断提单流程**。

#### 2. 失败用例提取与分类

从测试执行结果中提取所有失败用例，并按严重程度分类：

| 失败类型 | 判定标准 | 严重程度映射 | 优先级映射 |
|----------|---------|:----------:|:---------:|
| 接口返回 500 | 服务端内部错误 | 致命 (1) | 紧急 (1) |
| 核心业务接口失败 | P0 用例失败 | 严重 (2) | 高 (2) |
| 参数校验缺失 | 非法输入未拦截 | 严重 (2) | 高 (2) |
| 非核心接口失败 | P1 用例失败 | 一般 (3) | 中 (3) |
| 响应格式不一致 | 字段缺失/类型错误 | 一般 (3) | 中 (3) |
| 边界值处理异常 | P2 用例失败 | 轻微 (4) | 低 (4) |

#### 3. 重复 Bug 检测（防重复提单）

> ⚠️ 提单前必须先检查是否已存在相同 Bug，避免重复提单。

```
# 拉取需求下已有 Bug 列表
zentao_list_bugs_by_story(story_id = {需求ID})
```

**去重策略**：
- 遍历已有 Bug 列表，按 `title` 与待提单的失败用例标题进行相似度比较
- 如果已存在相同标题（或标题相似度 > 80%）的 Bug，**跳过提单**，在汇总表中标注"已存在 Bug #{id}"
- 如果不存在，执行提单

#### 4. 逐个失败用例提单

对每个需要提单的失败用例，调用 `zentao_create_bug()`：

```
zentao_create_bug(
    story_id   = {从 Step 1 获取的禅道需求 ID},
    title      = "[API] {模块} - {接口路径} - {失败原因摘要}",
    severity   = {根据失败类型映射},
    pri        = {根据用例优先级映射},
    steps      = "{复现步骤 HTML}",
    assigned_to = "{开发负责人禅道账号（可选）}"
)
```

**title 命名规范**: `[API] {模块名} - {METHOD} {path} - {失败原因摘要}`

**steps 格式**（HTML）:

```html
<b>测试用例 ID:</b> {用例ID}<br>
<b>接口:</b> {METHOD} {path}<br>
<b>请求参数:</b><br>
<pre>{JSON请求体}</pre><br>
<b>预期结果:</b> {预期结果}<br>
<b>实际结果:</b> {实际结果}<br>
<b>错误信息:</b> {错误消息}<br>
<b>响应内容:</b><br>
<pre>{JSON响应体}</pre>
```

**调用示例**：

```
zentao_create_bug(
    story_id = 3968,
    title = "[API] 订单模块 - POST /api/v1/orders - 负数金额未拦截",
    severity = 2,
    pri = 1,
    steps = "<b>测试用例 ID:</b> TC-API-ORDER-005<br><b>接口:</b> POST /api/v1/orders<br><b>请求参数:</b><br><pre>{\"amount\": -100}</pre><br><b>预期结果:</b> 返回 400，提示\"金额必须大于0\"<br><b>实际结果:</b> 返回 200，订单创建成功<br><b>错误信息:</b> 金额校验缺失<br><b>响应内容:</b><br><pre>{\"code\":0,\"data\":{\"order_id\":12345}}</pre>"
)
```

**返回结果记录**：

```json
{
  "success": true,
  "bug_id": 12345,
  "story_id": 3968,
  "message": "成功创建 Bug #12345，已关联需求 #3968：[API] 订单模块 - POST /api/v1/orders - 负数金额未拦截"
}
```

#### 5. 提单异常处理

| 异常场景 | 处理方式 |
|----------|---------|
| `success: false` + 连接错误 | 在汇总表"备注"列标记"⚠️ 提单失败：连接异常"，保留失败信息，**继续下一个用例** |
| `success: false` + 缺少必填字段 | 检查 `product_id`/`project`/`execution` 是否缺失，提示从需求详情获取 |
| 已存在相同标题 Bug | 跳过提单，在汇总表标注"已存在 Bug #{id}" |
| 禅道服务不可达 | 标记所有失败用例为"⚠️ 待手动提单"，阻断后续提单，**不阻塞报告生成** |

#### 6. 提单结果记录

将每个失败用例的提单结果记录到汇总表：

```markdown
### API 测试 Bug 提单结果

| 序号 | 用例 ID | 接口 | 失败原因摘要 | 禅道 Bug ID | 严重程度 | 提单状态 | 备注 |
|------|---------|------|-------------|:----------:|:-------:|:------:|------|
| 1 | TC-API-010 | GET /api/v1/users | 分页超出范围返回500 | 12345 | 严重(2) | ✅ 已提单 | — |
| 2 | TC-API-020 | POST /api/v1/orders | 负数金额未校验 | 12346 | 严重(2) | ✅ 已提单 | — |
| 3 | TC-API-030 | GET /api/v1/search | 特殊字符未转义 | — | 一般(3) | ⚠️ 跳过 | 已存在 Bug #12000 |
| 4 | TC-API-040 | PUT /api/v1/users | 更新超时 | — | 一般(3) | ❌ 提单失败 | 连接超时，需手动提单 |
```

#### 7. 生成 API 测试 Bug 汇总表

写入文件 `{项目根}/workflow/{REQ-ID}/{REQ-ID}-api-bug-summary.md`：

```markdown
# {REQ-ID} API 测试 Bug 汇总表

> 数据来源: zentao_create_bug() 提单结果 + zentao_list_bugs_by_story() 验证
> 创建时间: YYYY-MM-DD HH:mm
> 禅道需求 ID: {story_id}

## 1. Bug 提单汇总

| 序号 | 禅道 Bug ID | 用例 ID | 接口 | Bug 标题 | 严重程度 | 优先级 | 提单状态 | 备注 |
|------|:----------:|---------|------|----------|:-------:|:-----:|:------:|------|
| 1 | 12345 | TC-API-010 | GET /api/v1/users | [API] 用户模块 - 分页超出范围返回500 | 严重(2) | 高(2) | ✅ | — |
| 2 | 12346 | TC-API-020 | POST /api/v1/orders | [API] 订单模块 - 负数金额未校验 | 严重(2) | 紧急(1) | ✅ | — |

## 2. 统计摘要

| 统计项 | 数值 |
|--------|------|
| 失败用例总数 | {n} |
| 成功提单 | {n} |
| 跳过（已存在） | {n} |
| 提单失败（需手动处理） | {n} |
| 提单成功率 | {pct}% |

## 3. 已存在 Bug（跳过提单）

| 用例 ID | 接口 | 关联已有 Bug ID | 说明 |
|---------|------|:-------------:|------|
| TC-API-030 | GET /api/v1/search | 12000 | 相同问题已由其他环节提单 |

## 4. 提单失败记录（需手动处理）

| 用例 ID | 接口 | 失败原因 | 建议操作 |
|---------|------|---------|---------|
| TC-API-040 | PUT /api/v1/users | 连接超时 | 检查禅道服务后手动提单 |

## 5. 交付给 Step 7 的关键信息

- 本阶段已提交 {n} 个 Bug 到禅道
- Bug ID 列表: {id_list}
- 可通过 `zentao_list_bugs_by_story(story_id={需求ID})` 拉取完整列表
- 待手动提单: {n} 个（详见第4节）
```

> 📌 **注意**：本汇总表为 API 测试阶段产出，Step 7 将拉取禅道最新状态，统一管理所有 Bug 的回归验证和关闭。

---

按 `templates/05-api-test-report.md` 模板编写，写入：

```
{项目根}/workflow/{REQ-ID}/{REQ-ID}-api-test-report.md
```

**文档结构**：

```markdown
# {REQ-ID} API 测试报告

## 1. 测试概览

| 统计项 | 数值 |
|--------|------|
| 接口总数 | {数量} |
| 测试用例数 | {数量} |
| 通过用例 | {数量} |
| 失败用例 | {数量} |
| 跳过用例 | {数量} |
| 通过率 | {百分比} |
| 执行时间 | {时间} |

## 2. 接口覆盖情况

| 接口名称 | 请求方法 | 接口路径 | 用例数 | 通过 | 失败 | 覆盖率 |
|----------|---------|---------|--------|------|------|--------|
| 用户登录 | POST | /api/v1/auth/login | 5 | 5 | 0 | 100% |
| 获取用户列表 | GET | /api/v1/users | 8 | 7 | 1 | 87.5% |

## 3. 接口调用详情

> ⚠️ **必填**：以下记录每个接口、每个测试用例的完整请求与响应详情。这是 API 测试报告的核心可追溯性证据。

### 3.1 {接口名称}

**基本信息**:
- **请求方法**: {METHOD}
- **接口路径**: {path}
- **完整 URL**: {base_url}{path}
- **Content-Type**: {application/json / multipart/form-data / ...}
- **认证方式**: {Bearer Token / 无认证 / API Key}

#### 用例 {TC-ID}: {用例标题}

| 维度 | 内容 |
|------|------|
| 用例 ID | {TC-ID} |
| 测试场景 | {正向/反向/边界/异常} — {场景描述} |
| 优先级 | P0 / P1 / P2 / P3 |
| 执行结果 | ✅ 通过 / ❌ 失败 / ⏭️ 跳过 |

**请求详情**:

```http
{METHOD} {path}{?query_params} HTTP/1.1
Host: {host}
Content-Type: {content_type}
Authorization: {auth_header_value}
{其他自定义 Header}

{请求体 — JSON 格式化展示 或 "（无请求体）"}
```

| 请求字段 | 字段含义 | 类型 | 必填 | 示例值 |
|---------|---------|------|:---:|------|
| {field1} | {含义} | {type} | ✅/❌ | {value} |
| {field2} | {含义} | {type} | ✅/❌ | {value} |

**响应详情**:

```http
HTTP/1.1 {status_code} {reason_phrase}
Content-Type: {content_type}
X-Request-Id: {request_id}

{响应体 — JSON 格式化展示}
```

| 响应字段 | 字段含义 | 类型 | 示例值 |
|---------|---------|------|------|
| {field1} | {含义} | {type} | {value} |
| {field2} | {含义} | {type} | {value} |

**执行指标**:

| 指标 | 值 | 基线 | 是否达标 |
|------|-----|------|:---:|
| 响应时间 | {n}ms | ≤ {baseline}ms | ✅/❌ |
| 响应体大小 | {n} bytes | — | — |
| HTTP 状态码 | {code} | {expected} | ✅/❌ |

**验证点**:

| # | 验证项 | 预期 | 实际 | 结果 |
|:---:|------|------|------|:---:|
| 1 | 状态码 | {expected} | {actual} | ✅/❌ |
| 2 | 业务码 code | {expected} | {actual} | ✅/❌ |
| 3 | {验证项描述} | {expected} | {actual} | ✅/❌ |

**失败原因分析**（仅失败用例填写）:
- **失败类型**: {参数校验缺失 / 服务端异常 / 响应格式不一致 / 契约漂移 / 其他}
- **根本原因**: {分析描述}
- **禅道 Bug ID**: {bug_id 或 "—"}
- **建议修复**: {修复建议}

---

### 3.2 {下一个接口}

> 按上述 3.1 格式逐接口、逐用例展开，确保所有接口用例（含通过和失败）均有完整记录。
> 接口按优先级排序：P0 接口 → P1 接口 → P2 接口 → P3 接口。

---

## 4. 失败用例分析

### 4.1 失败用例 1

- **用例 ID**: TC-API-010
- **接口**: GET /api/v1/users
- **测试场景**: 分页查询 - 页码超出范围
- **预期结果**: 返回空列表
- **实际结果**: 返回 500 错误
- **错误信息**: Internal Server Error
- **禅道 Bug ID**: 12345
- **严重程度**: 严重

### 4.2 失败用例 2

...

## 5. 性能测试结果

| 接口 | 平均响应时间 | P95 | P99 | 是否达标 |
|------|-------------|-----|-----|---------|
| 用户登录 | 320ms | 580ms | 890ms | ✅ |
| 获取用户列表 | 450ms | 820ms | 1200ms | ⚠️ P99 超标 |

## 6. 缺陷清单

| 禅道 Bug ID | 用例 ID | 接口 | 问题描述 | 严重程度 | 提单状态 |
|:----------:|---------|------|---------|---------|:------:|
| 12345 | TC-API-010 | GET /api/v1/users | 页码超出范围返回 500 | 严重 | ✅ 已提单 |
| 12346 | TC-API-020 | POST /api/v1/orders | 金额为负数时未校验 | 严重 | ✅ 已提单 |

> 📌 详细 Bug 汇总表见 `{REQ-ID}-api-bug-summary.md`

## 7. 测试结论

### 7.1 质量评估

- **接口通过率**: 93.3%（目标: ≥ 95%）
- **严重缺陷数**: 1（目标: 0）
- **性能达标率**: 90%（目标: 100%）

### 7.2 发布建议

- [ ] 可以发布（所有指标达标）
- [x] 有条件发布（需修复严重缺陷）
- [ ] 不建议发布（存在多个严重问题）

### 7.3 遗留问题

1. 禅道 Bug #12345: 页码超出范围返回 500，需修复后回归测试
2. 获取用户列表接口 P99 响应时间超标，需优化

## 8. 审核记录

| 字段 | 内容 |
|------|------|
| 产出物名称 | {REQ-ID}-api-test-report |
| 审核时间 | YYYY-MM-DD HH:mm |
| 审核轮次 | N |
| 主要修改 | {简要描述修改内容} |
| 审核结论 | ✅ 通过 |
```

---

### Step 5.8: 审核请求（强制）

> ⚠️ **必须人工审核，不可跳过**

> ⚠️ **提交前强制校验**：向用户提交审核前，必须执行[产出物规范校验方案](../references/output-compliance-checklist.md)的阶段 B 自检，尤其确认 G-2 数字交叉验证和 Step 5 专项校验项全部通过。任一检查项不通过，不得提交。

向用户提交审核：

```
API 测试报告已生成：workflow/{REQ-ID}/{REQ-ID}-api-test-report.md

测试统计：
  • 接口总数: {数量}
  • 测试用例: {数量}
  • 通过率: {百分比}
  • 失败用例: {数量}
  • 严重缺陷: {数量}

请审核：
  1. 通过 → 进入 Step 6: 自动化测试
  2. 需要修改 → 请说明修改意见
```

---

## 产出物

### API 测试报告

**输出路径**: `<project>/workflow/{REQ-ID}/{REQ-ID}-api-test-report.md`

> 📌 API 测试报告为本地产物，不上传知识库（KNOWLEDGE.md 未为质量工程师定义 API 测试报告的 doc_type）。

> 🔄 **重跑行为**: 同一需求同一环境重跑时（mode 为 `same_env_*`），API 测试报告和脚本为**原地覆盖更新**，不产生带版本号的新文件。完整规则参见 [archive-rules.yaml](../../config/archive-rules.yaml)。

使用模板: [模板文件映射](../references/template-mapping.md) 中的 `05-api-test-report` 模板

核心内容：

```markdown
## API 测试报告

### 1. 测试概览
| 统计项 | 数值 |
|--------|------|
| 接口总数 | {数量} |
| 测试用例数 | {数量} |
| 通过率 | {百分比} |

### 2. 接口覆盖情况
| 接口名称 | 请求方法 | 接口路径 | 用例数 | 通过 | 失败 | 覆盖率 |
|----------|---------|---------|--------|------|------|--------|

### 3. 接口调用详情
> 每个接口、每个用例的完整请求与响应详情（请求方法/URL/Header/Body → 响应状态码/Header/Body/响应时间/验证点）。
> 含请求字段说明表、响应字段说明表、执行指标表、验证点逐项对比表。失败用例含失败原因分析。

### 4. 失败用例分析
- 用例 ID / 接口 / 测试场景 / 预期结果 / 实际结果 / 禅道 Bug ID

### 5. 性能测试结果
| 接口 | 平均响应时间 | P95 | P99 | 是否达标 |
|------|-------------|-----|-----|---------|

### 6. 缺陷清单
| 禅道 Bug ID | 用例 ID | 接口 | 问题描述 | 严重程度 | 提单状态 |
|:----------:|---------|------|---------|---------|:------:|

> 📌 详细 Bug 汇总表见 `{REQ-ID}-api-bug-summary.md`

### 7. 测试结论
- 接口通过率 / 严重缺陷数 / 性能达标率 / 发布建议
```

### API 测试脚本

**输出路径**: `<project>/workflow/{REQ-ID}/{REQ-ID}-api-tests/`

可重复执行的接口测试代码，包含：
- `conftest.py` — 测试配置与 fixtures
- `test_*.py` — 各模块接口测试
- `utils/` — API 客户端封装与断言工具

> 📌 API 测试脚本为本地执行产物，不上传知识库。

### API 测试 Bug 汇总表

**输出路径**: `<project>/workflow/{REQ-ID}/{REQ-ID}-api-bug-summary.md`

API 测试阶段发现的 Bug 跟踪汇总，包含：
- 禅道 Bug ID 与本地用例 ID 的映射
- 提单状态（成功/跳过/失败）
- 统计摘要（失败用例总数、成功提单数、提单成功率）
- 已存在 Bug 记录（跳过提单原因）
- 提单失败记录（需手动处理事项）
- 交付给 Step 7 的关键信息

> 📌 Bug 汇总表为本地跟踪文件，禅道系统中的 Bug 为唯一真实数据源。Step 7 将通过 `zentao_list_bugs_by_story()` 拉取最新状态，统一管理回归验证与关闭。

---

## 完成标志

- [ ] API 测试规范已读取（或使用默认规范）
- [ ] 接口清单已梳理
- [ ] 接口测试用例已设计（正向 + 反向 + 边界）
- [ ] 测试数据已准备
- [ ] API 测试脚本已编写
- [ ] 测试已执行
- [ ] 失败用例已分析
- [ ] 失败用例已通过 `zentao_create_bug()` 提交禅道（含重复检测）
- [ ] API 测试 Bug 汇总表已生成（`{REQ-ID}-api-bug-summary.md`）
- [ ] API 测试报告已生成（缺陷清单引用禅道真实 Bug ID）
- [ ] 已执行审核请求，用户已明确确认"通过"

---

## 注意事项

1. **规范遵循**: 严格按照 API 测试规范编写测试脚本
2. **接口覆盖**: 每个接口至少 1 个正向 + 1 个反向用例
3. **数据隔离**: 测试数据必须与生产数据隔离
4. **错误处理**: 测试脚本必须处理网络异常、超时等情况
5. **可重复性**: 测试脚本必须支持重复执行

---

## 异常处理

### API 服务不可用

```
API 服务无法访问：{base_url}

请确认：
  1. API 服务是否启动
  2. 网络连接是否正常
  3. 防火墙是否阻止访问
```

### 认证失败

```
API 认证失败，无法获取 Token。

请确认：
  1. 测试账号是否正确
  2. 密码是否正确
  3. 账号是否被锁定
```

---

→ **Step 5 已完成** → 进入 [Step 6: 自动化测试](step6-automation-test.md)
