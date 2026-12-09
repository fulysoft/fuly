# 环境配置规范

> 适用步骤: Step 4 - 环境配置
> 本规范定义多测试环境的选择策略、配置管理、健康检查和 Mock 服务配置方法。

---

## 1. 环境选择决策矩阵

### 按测试阶段选择

| 测试阶段 | 推荐环境 | 选择原因 |
|----------|---------|---------|
| 单元测试 / 本地调试 | `sit` | 标准测试环境，数据可自由重置 |
| 接口测试 / 功能测试 | `sit` | 完整功能集，企业选择器可用 |
| 集成测试 / 回归测试 | `sit` → `uat` | 先在 sit 稳定，再扩展到 uat |
| 端到端测试 | `uat` | 验收环境，接近生产配置 |
| 客户差异化验证 | 按目标客户选择 | `xinji` / `jingmen` / `ajn` / `kan` / `hetai` |
| 性能测试 / 预发布验证 | `uat` | 更接近生产的资源配置 |
| 生产冒烟测试 | ❌ 不支持 | 工作流不覆盖生产环境 |

### 环境对比维度

| 维度 | sit | uat | 客户环境 (xinji/jingmen/ajn/kan/hetai) |
|------|-----|-----|--------------------------------------|
| **类型** | 标准测试 | 验收环境 | 客户模拟生产 |
| **企业选择器** | ✅ 有 | ✅ 有 | ❌ 无（直接登录） |
| **数据重置** | ✅ 可自由重置 | ⚠️ 需协调 | ❌ 不可重置 |
| **配置完整度** | ✅ 完整 | ✅ 完整 | ⚠️ 部分待采集 |
| **适用场景** | 日常开发和测试 | 上线前验证 | 特定客户功能验证 |

---

## 2. 环境配置架构

### 配置继承机制

```
项目级共享配置（.claude/config/）
  ├── accounts.yaml       ← 全局账号凭证（按环境+账号类型）
  ├── api-conventions.yaml ← API 固定约定（Header、超时、认证方式）
  └── global-config.yaml  ← 全局开关（headless、viewport、重试）
          │
          │ extends (需求级配置引用共享配置，仅包含需求差异化部分)
          ▼
需求级配置（workflow/{REQ-ID}/{REQ-ID}-test-config.yaml）
  ├── environment.selected   ← 当前选中的环境 key
  ├── overrides              ← 本需求的特殊覆盖配置
  ├── services               ← 服务依赖声明（含 required 标记）
  └── preflight_gates        ← 前置检查门禁定义
          │
          │ 动态加载 (运行时从 environments/{key}.yaml 读取)
          ▼
环境定义（environments/{key}.yaml）
  ├── url / terminals        ← 各终端 URL
  ├── ui_selectors           ← UI 选择器配置（企业选择器等）
  ├── module_names           ← 模块名称映射
  └── features               ← 环境特性标记
```

### 需求级配置结构

```yaml
# workflow/{REQ-ID}/{REQ-ID}-test-config.yaml

extends:
  accounts: ".claude/config/accounts.yaml"
  api: ".claude/config/api-conventions.yaml"
  global: ".claude/config/global-config.yaml"

environment:
  selected: sit                  # 可通过 TEST_ENV 环境变量覆盖
  available: [sit, uat, xinji, jingmen, ajn, kan, hetai]

requirement:
  id: "{REQ-ID}"
  title: "{需求标题}"
  target_enterprise: "{目标企业}"
  target_modules: [{模块列表}]

overrides:
  account_type: pc               # 账号终端类型
  timeout_ms: 60000              # 如需放宽超时

services:
  pms_mock:
    base_url: "{URL}"
    required: true
    behaviors: [success, timeout, network_error, business_fail]
  log_query:
    url: "{URL}"
    required: true

data:
  data_root: workflow/{REQ-ID}/{REQ-ID}-test-data
  cleanup_key: "QA{REQ-ID}"

preflight_gates:
  - id: ENV-001
    name: 目标环境 Web 可访问
    blocking: true
  - id: ENV-002
    name: 测试账号可登录
    blocking: true
```

---

## 3. 环境选择流程

### 交互式选择

```
读取 run-state.yaml meta.mode
      │
      ├── first_time → 正常选择环境
      ├── same_env_full_rerun / same_env_test_only
      │    → 沿用 environment.selected，跳过选择
      └── different_env
           → 显示上次环境提示，重新选择
```

### 非交互模式（CI/CD）

```bash
# 环境变量指定（优先级最高）
export TEST_ENV=sit

# 命令行参数指定
python scripts/env_selector.py --env uat

# 列出可用环境
python scripts/env_selector.py --list
```

### 环境选择对下游的影响

| 下游步骤 | 影响内容 |
|----------|---------|
| 健康检查 | `health_check.py --env {selected}` |
| 测试数据 | 基础数据初始化目标库 |
| API 测试 | API base_url 指向选中环境 |
| 自动化测试 | Playwright 浏览器访问选中环境 URL |

---

## 4. 健康检查规范

### 检查项分类

| 检查类型 | 说明 | 阻塞性 |
|---------|------|:---:|
| Web 可访问性 | HTTP GET 目标环境 URL | ✅ 阻塞 |
| 登录凭证 | 环境变量配置检查 | ✅ 阻塞 |
| 必要服务 | services.*.required=true 的服务 | ✅ 阻塞 |
| 可选服务 | services.*.required=false 的服务 | ⚠️ 非阻塞 |
| 目标企业 | 企业选择器中有目标企业 | ⚠️ 非阻塞 |

### 前置检查门禁

| 门禁 ID | 检查项 | 阻塞 |
|:---:|------|:---:|
| ENV-001 | 目标环境 Web 可访问 | ✅ |
| ENV-002 | 测试账号可登录 | ✅ |
| ENV-003 | PMS Mock/测试替身可配置 | ✅ |
| ENV-004 | 日志查询入口可按时间和节点过滤 | ✅ |
| ENV-005 | 需求版本已部署 | ✅ |

### 健康检查命令

```bash
# 默认环境（从配置读取）
python scripts/health_check.py

# 指定环境（key 来自 environments/ 目录）
python scripts/health_check.py --env sit
python scripts/health_check.py --env uat

# 列出所有可用环境
ls environments/*.yaml
```

### 健康检查报告模板

```markdown
# {REQ-ID} 环境健康检查报告

## 可选执行环境

| 环境 | URL | 类型 | 企业选择器 | 配置文件 | 执行命令 |
|------|-----|------|------------|----------|----------|
| sit | http://test.fj.dtsimple.pro | 标准测试 | 有 | environments/sit.yaml | `--env sit` |

## 检查结果 ({env_name})

| 检查项 | 地址/配置 | 状态 | 说明 |
|--------|-----------|:---:|------|
| IMS Web | {url} | ✅/❌ | HTTP {status} |
| 登录凭证 | {env_var} | ✅/❌ | 已配置/未配置 |

## 阻塞项

| 编号 | 阻塞项 | 需要补充 | 负责人 |
|------|--------|----------|--------|

## 结论

- [ ] 所有阻塞检查通过，进入下一步
- [ ] 存在阻塞项，补齐后重试
```

---

## 5. 环境注册表管理

### 环境配置文件规范

每个环境独立一个 YAML 文件：`environments/{key}.yaml`

```yaml
# environments/sit.yaml
key: sit
name: SIT 测试环境
type: test
url: http://test.fj.dtsimple.pro
has_enterprise_selector: true
enterprises:
  - name: "菲律宾飞雁_测试"
    id: "feiyan_test"

ui_selectors:
  enterprise_selector: "#enterprise-select"
  login_button: "button[type='submit']"

module_names:
  销售: "sales"
  采购: "purchase"

terminals:
  pc: { url: "http://test.fj.dtsimple.pro" }
  pad: { url: "http://test.fj.dtsimple.pro/pad" }

features:
  mock_support: true
  log_query: true

credentials:
  username_env: "SIT_USERNAME"
  password_env: "SIT_PASSWORD"
```

### 新增/更新环境

| 操作 | 方法 | 影响范围 |
|------|------|---------|
| **新增环境** | 在 `environments/` 下新建 `{key}.yaml`，参考 `sit.yaml` 模板 | 自动出现在 `available` 列表中 |
| **更新环境** | 直接编辑对应 `environments/{key}.yaml` | 无需修改工作流文档 |
| **删除环境** | 删除对应 `environments/{key}.yaml`，从需求配置移除引用 | 仅影响使用该环境的历史需求 |

---

## 6. 容器化环境（可选）

### Docker 环境启动

```bash
docker-compose -f docker-compose.test.yml up -d
sleep 10
docker-compose ps
```

### TestContainers 配置（Python）

```python
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer

def start_test_environment():
    postgres = PostgresContainer("postgres:14")
    postgres.start()
    redis = RedisContainer("redis:7-alpine")
    redis.start()
    return postgres, redis
```

---

## 7. Mock 服务配置（可选）

### 使用场景

| 场景 | Mock 方式 |
|------|---------|
| 外部 API 不可用 | HTTP Mock（responses / wiremock） |
| 异步回调未实现 | 回调模拟器 |
| 第三方服务限流 | 速率限制 Mock |

### Mock 配置示例

```python
@responses.activate
def setup_mocks():
    responses.add(
        responses.GET,
        'https://api.thirdparty.com/data',
        json={'status': 'success', 'data': []},
        status=200
    )
```

---

## 8. 环境切换策略

### 各步骤默认环境

| 步骤 | 默认环境 | 原因 |
|------|----------|------|
| Step 4 环境检查 | sit | 标准测试环境 |
| Step 4 测试数据 | sit | 使用已验证的环境 |
| Step 5 API 测试 | sit | 避免影响客户环境 |
| Step 6 自动化测试 | sit 优先，必要时扩展到 uat | 先稳定，再扩展 |
| 客户差异验证 | 按需求目标客户选择 | uat / xinji / jingmen / ajn |

### 选择原则

1. 默认使用 sit，除非需求明确要求其他环境
2. 涉及特定客户的差异化功能时，选择对应客户环境
3. 客户环境无企业选择器，直接登录
4. sit 和 uat 有企业选择器，需按目标企业选择

---

## 9. 规范不可用时的默认规则

当本规范文件不完整时，使用以下默认规范：

| 维度 | 默认规范 |
|------|---------|
| 默认环境 | sit（标准测试环境） |
| 环境选择策略 | 功能测试→sit，验收测试→uat，客户验证→对应客户环境 |
| 配置架构 | 项目共享配置 + 需求差异化覆盖，环境定义独立文件 |
| 健康检查 | 至少检查：Web可访问、登录凭证、必要Mock服务、需求版本部署 |
| 阻塞项定义 | Web不可访问、凭证缺失、Mock不可用 = 阻塞，其余 = 非阻塞 |
| 环境切换 | sit→uat→客户环境（按测试阶段递进），不可跨环境混合执行 |
| 登录方式 | 有企业选择器→选择企业后登录，无企业选择器→直接登录 |
| 新环境接入 | 新建 environments/{key}.yaml，从现有配置复制字段结构 |
