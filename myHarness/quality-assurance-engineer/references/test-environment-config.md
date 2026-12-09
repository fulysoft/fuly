# 测试环境配置规范

> 本模板定义 IMS 平台测试环境配置的标准规范。
> 每个环境的完整定义保存在独立的 `workflow/environments/{key}.yaml` 文件中，作为环境配置的**单一数据源**。
> 每个需求执行 Step 4 时，从 `workflow/environments/` 加载环境定义，生成 `workflow/{REQ-ID}-test-config.yaml`。

---

## 1. 环境分类

### 1.1 IMS 平台环境

| 环境 key | 类型 | PC URL | PAD URL | PDA URL | 企业选择器 | 配置文件 | 用途 |
|----------|------|--------|---------|---------|------------|----------|------|
| sit | 标准测试 | `http://test.fj.dtsimple.pro` | `http://test.fj.dtsimple.pro:81` | `http://test.fj.dtsimple.pro:84` | 有 (13个企业) | [environments/sit.yaml](../environments/sit.yaml) | 功能验证和回归 |
| uat | 验收环境 | `http://uat.fj.dtsimple.pro` | `http://uat.fj.dtsimple.pro:81` | `http://uat.fj.dtsimple.pro:84` | 有 (6个企业) | [environments/uat.yaml](../environments/uat.yaml) | 客户验收 |
| xinji | 客户模拟生产 | `http://bak.xinji.dtsimple.pro` | `http://bak.xinji.dtsimple.pro:8181` | `http://bak.xinji.dtsimple.pro:84` | 无 | [environments/xinji.yaml](../environments/xinji.yaml) | 新基服饰 |
| jingmen | 客户模拟生产 | `http://bak.jmym.dtsimple.pro` | `http://bak.ymjm.dtsimple.pro:8181` | `http://bak.ymjm.dtsimple.pro:84` | 无 | [environments/jingmen.yaml](../environments/jingmen.yaml) | 荆门-鹰美服饰 |
| ajn | 客户模拟生产 | `http://bak.ajn.dtsimple.pro` | `http://bak.ajn.dtsimple.pro:8181` | `http://bak.ajn.dtsimple.pro:84` | 无 | [environments/ajn.yaml](../environments/ajn.yaml) | 安吉纳服饰 |
| kan | 客户模拟生产 | `http://bak.kan.dtsimple.pro` | `http://bak.kan.dtsimple.pro:8181` | `http://bak.kan.dtsimple.pro:84` | 无 | [environments/kan.yaml](../environments/kan.yaml) | 凯奥尼 |
| hetai | 客户模拟生产 | `http://bak.hetai.dtsimple.pro` | `http://bak.hetai.dtsimple.pro:8181` | `http://bak.hetai.dtsimple.pro:84` | 无 | [environments/hetai.yaml](../environments/hetai.yaml) | 合泰 |

> 📌 jingmen 环境的 PAD/PDA 域名为 `bak.ymjm` (非 `bak.jmym`)。
> 📌 hetai 环境 PC 登录路径为 `/#/login`。
> **新增客户环境**: 在 `environments/` 下新建 `{key}.yaml` 文件（参考 `sit.yaml`），然后在上表追加一行。
> **更新已有环境**: 直接编辑 `environments/{key}.yaml`，无需修改本文档。

### 1.2 通用环境分类

| 环境 | 用途 | 地址 | 数据 |
|------|------|------|------|
| 开发环境 | 本地开发 | http://localhost:3000 | 本地数据库 |
| 测试环境 | 功能测试 | http://test.example.com | 测试数据库 |
| 预发环境 | 验收测试 | http://staging.example.com | 生产数据子集 |
| 生产环境 | 正式运行 | http://prod.example.com | 生产数据 |

---

## 2. 环境变量管理

### 2.1 环境变量命名规范

```
{SERVICE}_{ENV}_{KEY}
示例：
API_TEST_BASE_URL
DB_TEST_HOST
REDIS_TEST_PORT
```

### 2.2 环境配置文件

```
.env.test      # 测试环境
.env.staging   # 预发环境
.env.prod      # 生产环境
```

---

## 3. Docker 测试环境

### 3.1 docker-compose.test.yml

```yaml
version: '3.8'
services:
  api:
    build: .
    environment:
      - DATABASE_URL=postgresql://test:test@db:5432/test_db
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: test_db
      POSTGRES_USER: test
      POSTGRES_PASSWORD: test
  
  redis:
    image: redis:7-alpine
```

### 3.2 TestContainers 配置（Python）

```python
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer

postgres = PostgresContainer("postgres:14")
redis = RedisContainer("redis:7-alpine")

postgres.start()
redis.start()
```

---

## 4. Mock 服务配置

### 4.1 Mock 服务器选型

- WireMock（Java）
- MockServer（Java/Python）
- MSW（Mock Service Worker，前端）

### 4.2 Mock 数据管理

```
mocks/
├── fixtures/          # 静态 Mock 数据
├── contracts/         # API 契约（OpenAPI）
└── handlers/          # 动态 Mock 逻辑
```

---

## 5. 环境健康检查

### 5.1 检查脚本

```python
import requests
import psycopg2
import redis

def check_api_health(base_url):
    response = requests.get(f"{base_url}/health")
    return response.status_code == 200

def check_db_connection(host, port, db, user, password):
    conn = psycopg2.connect(
        host=host, port=port, dbname=db,
        user=user, password=password
    )
    return conn is not None

def check_redis_connection(host, port):
    r = redis.Redis(host=host, port=port)
    return r.ping()
```

### 5.2 检查清单

- [ ] API 服务响应 200
- [ ] 数据库连接成功
- [ ] Redis 连接成功
- [ ] 第三方服务连通
- [ ] Mock 服务就绪（如使用）

---

## 6. 环境配置模板

### 6.1 单个环境 YAML 结构（独立文件：`workflow/environments/{key}.yaml`）

每个环境一个独立文件，参考 `workflow/environments/sit.yaml` 作为完整模板。

```yaml
# {客户名称} — {环境类型: sit/customer/production}
# 维护者: QA团队
# 最后更新: YYYY-MM-DD
# 用途: {简要说明}

key: {env_key}                     # 唯一标识，与文件名一致
description: "{环境描述}"
type: sit | uat | customer         # 环境类型
customer: "{客户名}"               # type=customer 时必填
url: "http://..."
credentials:
  username_env: XXX_USERNAME       # 环境变量名，非实际值
  password_env: XXX_PASSWORD
ui:
  login:
    username_selector: "#form_item_username"
    password_selector: "#form_item_password"
    submit_selector: ".ant-btn-primary"
    has_enterprise_selector: true | false
    enterprise_selector: ".ant-select"           # has_enterprise_selector=true 时必填
    enterprise_option_selector: ".ant-select-item-option-content"
    enterprise_default: ""                       # 默认选中的企业
    enterprise_options: []                       # 可选企业列表
    flow: "username → password → [select enterprise →] click login"
  sidebar:
    module_selector: ".mts-layout-mix-sider-module__item"
    module_names: {}                             # 模块中文名 → 实际元素文本
    expand_trigger: ".menu-trigger"
    submenu_selector: null                       # null 表示无第三级菜单
  page_title_format: ""                          # 登录后页面标题格式
url_patterns: {}                                 # 业务页面中文名 → URL hash
features:
  has_third_menu: true | false
  has_dashboard_cards: true | false
  module_name_format: "gm.{name}#{N}" | "{name}" | ""
differences_from_sit: []                         # 与 SIT 环境的差异列表
```

### 6.2 需求聚合配置 YAML（Step 4 产出）

```yaml
# workflow/{REQ-ID}-test-config.yaml
environment_selection:
  default: sit
  selected: sit
  available: [sit, uat, xinji, jingmen, ajn]

# 环境详情从独立文件加载（数据源: workflow/environments/{key}.yaml）
environments:
  sit:    !include environments/sit.yaml
  uat:    !include environments/uat.yaml
  xinji:  !include environments/xinji.yaml
  jingmen: !include environments/jingmen.yaml
  ajn:    !include environments/ajn.yaml

requirement_context:
  requirement_id: "{REQ-ID}"
  target_enterprise: "{目标企业}"

services:
  pms_mock:
    base_url: "{待确认:PMS_MOCK_URL}"
  log_query:
    url: "{待确认:LOG_QUERY_URL}"
```

### 6.3 环境文件目录结构

```
workflow/
└── environments/          # 环境注册表（数据源）
    ├── sit.yaml           # SIT 标准测试环境（完整模板参考）
    ├── uat.yaml           # UAT 验收环境
    ├── xinji.yaml         # 新基(柬埔寨)客户环境
    ├── jingmen.yaml       # 荆门鹰美客户环境
    └── ajn.yaml           # 安吉纳客户环境
```

**管理原则：**
- `workflow/environments/` 是环境配置的**唯一数据源**
- 新增环境 = 新建一个 `{key}.yaml` 文件
- 更新环境 = 编辑对应的 `{key}.yaml` 文件
- 删除环境 = 删除对应的 `{key}.yaml` 文件
- 每个文件自描述（包含维护者、更新日期、用途注释）

---

## 7. 环境切换

### 7.1 通过 --env 参数切换（推荐）

```bash
# 健康检查指定环境
python workflow/{REQ-ID}-env-check/health_check.py --env sit
python workflow/{REQ-ID}-env-check/health_check.py --env uat
python workflow/{REQ-ID}-env-check/health_check.py --env xinji
```

### 7.2 环境变量切换

```bash
# 切换到测试环境
export ENV=test
source .env.test

# 切换到预发环境
export ENV=staging
source .env.staging
```

### 7.3 配置文件切换

```python
import yaml

def load_config(env="test"):
    with open(f"config_{env}.yaml", 'r') as f:
        return yaml.safe_load(f)
```

---

## 8. 环境隔离原则

- 测试环境与生产环境严格隔离
- 测试数据不得写入生产数据库
- 环境变量不得硬编码在代码中
- 敏感信息（密码、密钥）使用环境变量或密钥管理服务
