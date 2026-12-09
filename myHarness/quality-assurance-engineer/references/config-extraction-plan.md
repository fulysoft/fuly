# 通用配置统一抽离 — 执行方案

> 创建日期: 2026-07-28
> 适用范围: fuly-harness 质量保证工程师（及可扩展到全体岗位）
> 目标: 将环境、账号密码、API 调用规约、HTTP 固定参数等通用配置抽离为统一模块

---

## 一、问题诊断

### 1.1 当前痛点

| 痛点 | 现状 | 影响 |
|------|------|------|
| **账号体系缺失** | PAC/PC/PDA 等系统角色账号未定义，仅靠环境变量引用 | 每次写测试都要去问账号密码 |
| **API 调用规约散落** | Bearer Token、Content-Type、超时、固定 Header 散落在 step5、api-test-spec.md 各处的示例代码中 | 不同测试脚本可能用不同的调用方式 |
| **HTTP 固定参数未统一** | 没有统一的请求拦截器/基类，租户上下文、企业选择器等参数各自拼装 | 重复代码，容易遗漏关键参数 |
| **环境配置按需求复制** | 每个 REQ-ID 生成一份 test-config.yaml，环境定义虽从 environments/*.yaml 加载但缺乏项目级共享基类 | 修改通用约定需要改多处 |
| **凭证管理单一** | 只有 username/password 环境变量，不支持多账号类型（管理后台 vs 业务终端 vs PDA） | 无法覆盖多端测试场景 |

### 1.2 现有资产

| 资产 | 位置 | 保留方式 |
|------|------|---------|
| 5 套环境 YAML | `environments/{sit,uat,xinji,jingmen,ajn}.yaml` | 保留，作为环境数据源 |
| UI 选择器定义 | 各环境 YAML 的 `ui.login.*` 节点 | 保留，环境差异化 |
| 模块名/URL映射 | 各环境 YAML 的 `ui.sidebar.module_names` + `url_patterns` | 保留，环境差异化 |
| API 测试规范 | `skills/api-test-spec.md` | 保留，作为规约引用源 |
| 环境配置规范 | `references/test-environment-config.md` | 重构，提取公共部分 |

---

## 二、目标架构

### 2.1 抽离后的分层

```
┌──────────────────────────────────────────────────────────────────┐
│                     项目级共享配置（新）                            │
│  .claude/config/                                                 │
│  ├── accounts.yaml          ← 账号注册表（PAC/PC/PDA/...）        │
│  ├── api-conventions.yaml   ← API 调用规约（固定Header/参数）      │
│  └── global-config.yaml     ← 全局配置（超时/重试/通用开关）       │
├──────────────────────────────────────────────────────────────────┤
│                     Python 共享模块（新）                           │
│  .claude/claude_tests/                                                  │
│  ├── config_loader.py       ← 统一配置加载器                       │
│  ├── api_client.py          ← API 客户端基类（自动注入固定参数）    │
│  └── auth_manager.py        ← 认证管理器（多账号类型Token管理）     │
├──────────────────────────────────────────────────────────────────┤
│                     环境层（已有，增强）                            │
│  environments/{key}.yaml    ← 环境定义（URL/UI选择器/企业列表）    │
├──────────────────────────────────────────────────────────────────┤
│                     需求级配置（已有，精简）                        │
│  workflow/{REQ-ID}-test-config.yaml  ← 需求上下文 + 引用共享配置    │
└──────────────────────────────────────────────────────────────────┘
```

### 2.2 模块依赖关系

```
accounts.yaml ──┐
                ├──→ config_loader.py ──→ api_client.py ──→ test_*.py
api-conventions  ──┤                                      (Step 5/6)
                ├──→ auth_manager.py ──┘
global-config   ──┘
                        │
environments/*.yaml ────┘
```

---

## 三、详细设计

### 3.1 账号注册表 — `accounts.yaml`

```yaml
# .claude/config/accounts.yaml
# 账号注册表 — 按系统端类型和角色分类
# 实际密码通过环境变量注入，此处仅定义账号标识和用途

accounts:
  # --- PAC 管理后台 ---
  pac:
    description: "PAC 企业管理后台"
    environments:
      sit:
        username_env: PAC_SIT_USERNAME
        password_env: PAC_SIT_PASSWORD
        default_enterprise: "最佳智造"
        note: "管理后台超级管理员"
      uat:
        username_env: PAC_UAT_USERNAME
        password_env: PAC_UAT_PASSWORD
        default_enterprise: "最佳智造"

  # --- PC 业务终端 ---
  pc:
    description: "PC Web 业务操作终端（IMS 主界面）"
    environments:
      sit:
        username_env: SIT_USERNAME
        password_env: SIT_PASSWORD
        # 多企业账号（不同企业使用不同账号）
        enterprises:
          最佳智造:
            username_env: SIT_BEST_MAKER_USERNAME
            password_env: SIT_BEST_MAKER_PASSWORD
          安吉纳_测试:
            username_env: SIT_AJN_USERNAME
            password_env: SIT_AJN_PASSWORD
          # ...可扩展
      uat:
        username_env: UAT_USERNAME
        password_env: UAT_PASSWORD
        enterprises:
          最佳智造:
            username_env: UAT_BEST_MAKER_USERNAME
            password_env: UAT_BEST_MAKER_PASSWORD
      # 客户环境（无企业选择器，一对一）
      xinji:
        username_env: XINJI_USERNAME
        password_env: XINJI_PASSWORD
      jingmen:
        username_env: JINGMEN_USERNAME
        password_env: JINGMEN_PASSWORD
      ajn:
        username_env: AJN_USERNAME
        password_env: AJN_PASSWORD

  # --- PDA 手持终端 ---
  pda:
    description: "PDA 手持终端（仓库/生产扫码操作）"
    environments:
      sit:
        username_env: PDA_SIT_USERNAME
        password_env: PDA_SIT_PASSWORD
        api_prefix: "/api/pda"       # PDA 接口前缀
      uat:
        username_env: PDA_UAT_USERNAME
        password_env: PDA_UAT_PASSWORD
        api_prefix: "/api/pda"

  # --- 平板终端 ---
  tablet:
    description: "平板终端（产线看板/工位操作台）"
    environments:
      sit:
        username_env: TABLET_SIT_USERNAME
        password_env: TABLET_SIT_PASSWORD
      uat:
        username_env: TABLET_UAT_USERNAME
        password_env: TABLET_UAT_PASSWORD

  # --- 外部系统 / M2M ---
  m2m:
    description: "机对机通信账号（PMS/吊挂/物流等外部系统回调）"
    environments:
      sit:
        api_key_env: M2M_SIT_API_KEY
        api_secret_env: M2M_SIT_API_SECRET
        auth_type: api_key            # 非 JWT，使用 API Key 认证

# 账号切换策略
strategy:
  default_type: pc                    # 默认使用 PC 终端账号
  env_defaults:
    sit: pc
    uat: pc
    xinji: pc
    jingmen: pc
    ajn: pc
```

### 3.2 API 调用规约 — `api-conventions.yaml`

```yaml
# .claude/config/api-conventions.yaml
# API 调用规约 — HTTP 固定参数、请求格式、认证方式

# --- 固定 HTTP Headers ---
headers:
  common:
    Content-Type: "application/json"
    Accept: "application/json"
    X-Requested-With: "XMLHttpRequest"
  conditional:
    # 租户上下文（IMS 多租户场景）
    X-Tenant-Id:
      source: "environment"           # 从环境配置获取
      env_key: "tenant_id"
      required_for: [sit, uat]        # 标准/UAT 环境需要
    # 企业标识（切换企业时注入）
    X-Enterprise:
      source: "login_context"         # 从登录上下文获取
      required_for: [sit, uat]

# --- 固定 Query Parameters ---
query_params:
  common:
    _t: "{{timestamp}}"               # 防缓存时间戳
  conditional:
    enterprise_id:
      source: "login_context"
      required_for: [sit, uat]

# --- 认证方式 ---
auth:
  default: bearer_jwt
  methods:
    bearer_jwt:
      header: "Authorization"
      format: "Bearer {token}"
      token_source: "auth_manager"
      refresh:
        enabled: true
        path: "/api/v1/auth/refresh"
        before_expiry_seconds: 300
    api_key:
      header: "X-Api-Key"
      format: "{api_key}"
      token_source: "environment"

# --- 请求/响应规范 ---
request:
  timeout_ms: 30000
  connect_timeout_ms: 5000
  max_retries: 3
  retry_backoff: "exponential"        # exponential | fixed
  retry_on_status: [429, 502, 503, 504]

response:
  standard_envelope:
    code_field: "code"
    message_field: "message"
    data_field: "data"
    success_code: 0
  pagination:
    page_field: "page"
    size_field: "size"
    total_field: "total"
    items_field: "items"

# --- 性能基线 ---
performance:
  avg_response_ms: 500
  p95_response_ms: 1000
  p99_response_ms: 2000
```

### 3.3 全局配置 — `global-config.yaml`

```yaml
# .claude/config/global-config.yaml
# 全局开关和通用配置

# --- 项目信息 ---
project:
  name: "IMS"
  full_name: "fuly智能制造协同平台"
  base_domain: "dtsimple.pro"

# --- 通用超时 ---
timeouts:
  default_page_load_ms: 30000
  default_element_wait_ms: 10000
  default_api_request_ms: 30000

# --- 重试策略（来自 PRD 基线） ---
retry:
  interval_seconds: 10
  tolerance_seconds: 1
  max_count: 3
  read_timeout_seconds: 10
  connect_timeout_seconds: 5

# --- 测试数据标识 ---
test_data:
  marker_prefix: "QA"                    # 测试数据唯一标识前缀
  auto_cleanup: true                     # session 结束时自动清理

# --- 测试开关 ---
features:
  screenshot_on_failure: true
  video_recording: false                 # 默认关闭（耗资源）
  slow_mo_ms: 0                          # Playwright 慢放（调试用）
  headless: true                         # 默认无头模式
  save_trace: false                      # Playwright trace

# --- 日志 ---
logging:
  level: "INFO"                          # DEBUG | INFO | WARNING | ERROR
  format: "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
  sensitive_fields:                      # 自动脱敏字段
    - password
    - token
    - api_key
    - secret
  mask_char: "***"
```

### 3.4 Python 共享模块设计

#### 3.4.1 统一配置加载器 — `config_loader.py`

```python
"""
统一配置加载器 — 项目级配置的单一口径。
所有测试脚本通过此模块获取配置，禁止直接读 yaml/json/env。
"""

import os
import yaml
from pathlib import Path
from typing import Any, Optional
from functools import lru_cache

class ConfigLoader:
    """层次化配置加载：global → api-conventions → accounts → env → requirement"""

    CONFIG_ROOT = Path(".claude/config")

    def __init__(self, req_config_path: Optional[Path] = None):
        self._global = self._load_yaml("global-config.yaml")
        self._api = self._load_yaml("api-conventions.yaml")
        self._accounts = self._load_yaml("accounts.yaml")
        self._req = self._load_yaml(req_config_path) if req_config_path else {}
        self._env_name = os.environ.get("TEST_ENV", "sit")

    def _load_yaml(self, path) -> dict:
        full = self.CONFIG_ROOT / path if not Path(path).is_absolute() else Path(path)
        if full.exists():
            return yaml.safe_load(full.read_text(encoding="utf-8"))
        return {}

    # --- 便捷方法 ---

    @property
    def env_name(self) -> str:
        return self._env_name

    def get_account(self, account_type: str) -> dict[str, str]:
        """获取指定账号类型的凭证环境变量名"""
        accts = self._accounts.get("accounts", {})
        env_accts = accts.get(account_type, {}).get("environments", {})
        return env_accts.get(self._env_name, {})

    def get_credential(self, account_type: str) -> tuple[str, str]:
        """从环境变量读取实际账号密码"""
        cfg = self.get_account(account_type)
        username = os.environ.get(cfg.get("username_env", ""), "")
        password = os.environ.get(cfg.get("password_env", ""), "")
        return username, password

    def get_api_headers(self, extra: dict = None) -> dict:
        """构建标准 API 请求 Headers"""
        headers = dict(self._api.get("headers", {}).get("common", {}))
        headers.update(extra or {})
        return headers

    def get_auth_header(self, token: str) -> dict:
        """构建认证 Header"""
        auth_cfg = self._api.get("auth", {}).get("methods", {}).get("bearer_jwt", {})
        fmt = auth_cfg.get("format", "Bearer {token}")
        return {auth_cfg.get("header", "Authorization"): fmt.format(token=token)}

    @property
    def timeout_ms(self) -> int:
        return self._api.get("request", {}).get("timeout_ms", 30000)

    @property
    def success_code(self) -> int:
        return self._api.get("response", {}).get("standard_envelope", {}).get("success_code", 0)

    def get_retry_policy(self) -> dict:
        return self._global.get("retry", {})

    def get_performance_baseline(self) -> dict:
        return self._api.get("performance", {})

# 单例
_config_instance: Optional[ConfigLoader] = None

def get_config(req_config_path: Optional[Path] = None) -> ConfigLoader:
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader(req_config_path)
    return _config_instance
```

#### 3.4.2 API 客户端基类 — `api_client.py`

```python
"""
API 客户端基类 — 自动注入固定 Header、Query 参数、超时、重试。
所有 API 测试继承此类，禁止裸用 requests。
"""

import time
import logging
import requests
from typing import Optional
from .config_loader import get_config

logger = logging.getLogger(__name__)

class BaseAPIClient:
    """IMS API 客户端基类，自动注入规约约定的固定参数"""

    def __init__(self, base_url: str, env_name: str = None):
        self.config = get_config()
        self.base_url = base_url.rstrip("/")
        self.env_name = env_name or self.config.env_name
        self.session = requests.Session()
        self._token: Optional[str] = None

        # 自动注入固定 Headers
        self.session.headers.update(self.config.get_api_headers())

        # 超时
        self.timeout = self.config.timeout_ms / 1000

    # --- 认证 ---

    @property
    def token(self) -> Optional[str]:
        return self._token

    def login(self, account_type: str = "pc"):
        """统一登录入口，自动获取 Token 并注入 Authorization Header"""
        username, password = self.config.get_credential(account_type)
        resp = self._raw_post("/api/v1/auth/login", json={
            "username": username,
            "password": password
        })
        data = resp.json()
        code_field = self.config._api.get("response", {}).get("standard_envelope", {}).get("code_field", "code")
        data_field = self.config._api.get("response", {}).get("standard_envelope", {}).get("data_field", "data")

        if data.get(code_field) != self.config.success_code:
            raise AuthError(f"Login failed: {data}")

        self._token = data.get(data_field, {}).get("token")
        self.session.headers.update(self.config.get_auth_header(self._token))
        return self._token

    # --- 请求方法（自动注入固定参数） ---

    def _build_params(self, params: dict = None) -> dict:
        """自动注入防缓存时间戳等固定 Query 参数"""
        p = dict(params or {})
        common = self.config._api.get("query_params", {}).get("common", {})
        for k, v in common.items():
            if k not in p:
                p[k] = str(int(time.time() * 1000)) if v == "{{timestamp}}" else v
        return p

    def _raw_post(self, path: str, **kwargs):
        return self.session.post(
            f"{self.base_url}{path}",
            timeout=kwargs.pop("timeout", self.timeout),
            **kwargs
        )

    def get(self, path: str, params: dict = None, **kwargs):
        logger.info(f"GET {path}")
        return self.session.get(
            f"{self.base_url}{path}",
            params=self._build_params(params),
            timeout=kwargs.pop("timeout", self.timeout),
            **kwargs
        )

    def post(self, path: str, json_data: dict = None, params: dict = None, **kwargs):
        logger.info(f"POST {path}")
        return self.session.post(
            f"{self.base_url}{path}",
            json=json_data,
            params=self._build_params(params),
            timeout=kwargs.pop("timeout", self.timeout),
            **kwargs
        )

    def put(self, path: str, json_data: dict = None, params: dict = None, **kwargs):
        logger.info(f"PUT {path}")
        return self.session.put(
            f"{self.base_url}{path}",
            json=json_data,
            params=self._build_params(params),
            timeout=kwargs.pop("timeout", self.timeout),
            **kwargs
        )

    def delete(self, path: str, params: dict = None, **kwargs):
        logger.info(f"DELETE {path}")
        return self.session.delete(
            f"{self.base_url}{path}",
            params=self._build_params(params),
            timeout=kwargs.pop("timeout", self.timeout),
            **kwargs
        )


class AuthError(Exception):
    pass
```

#### 3.4.3 认证管理器 — `auth_manager.py`

```python
"""
认证管理器 — 多账号类型的 Token 管理（PAC/PC/PDA/M2M）。
支持 Token 缓存和自动刷新。
"""

import time
import threading
from typing import Optional
from .config_loader import get_config

class AuthManager:
    """多账号类型 Token 管理器"""

    def __init__(self):
        self.config = get_config()
        self._tokens: dict[str, dict] = {}       # {type: {token, expires_at}}
        self._lock = threading.Lock()

    def get_token(self, account_type: str = "pc", api_client=None) -> str:
        """获取指定账号类型的有效 Token（缓存优先）"""
        with self._lock:
            cached = self._tokens.get(account_type)
            if cached and cached.get("expires_at", 0) > time.time() + 300:
                return cached["token"]

        # 需要重新登录
        if api_client is None:
            from .api_client import BaseAPIClient
            raise ValueError("api_client required for initial login")

        token = api_client.login(account_type)
        # 简单估算过期时间（JWT 默认 7200s）
        self._tokens[account_type] = {
            "token": token,
            "expires_at": time.time() + 7200
        }
        return token

    def invalidate(self, account_type: str = None):
        """清除 Token 缓存"""
        with self._lock:
            if account_type:
                self._tokens.pop(account_type, None)
            else:
                self._tokens.clear()

# 全局单例
auth_manager = AuthManager()
```

### 3.5 需求级配置精简

`workflow/{REQ-ID}-test-config.yaml` 从原来的"包含一切"精简为仅包含**需求差异化部分**，其他一律引用共享配置：

```yaml
# workflow/{REQ-ID}-test-config.yaml  （精简版）

# --- 继承共享配置 ---
extends:
  accounts: ".claude/config/accounts.yaml"
  api: ".claude/config/api-conventions.yaml"
  global: ".claude/config/global-config.yaml"

# --- 环境选择 ---
environment:
  selected: sit
  available: [sit, uat, xinji, jingmen, ajn]

# --- 本需求上下文 ---
requirement:
  id: "{REQ-ID}"
  title: "{需求标题}"
  target_enterprise: "{目标企业}"
  target_modules: ["销售", "采购"]      # 只测相关模块

# --- 本需求特殊配置（覆盖共享配置） ---
overrides:
  account_type: pc                       # 本需求使用 PC 终端账号
  timeout_ms: 60000                      # 本需求接口较慢，放宽超时
```

---

## 四、实施步骤

### Phase 1: 创建共享配置目录和文件 ⭐ P0

| 序号 | 任务 | 产出物 | 估计工时 |
|------|------|--------|---------|
| 1.1 | 创建 `.claude/config/` 目录结构 | 目录 | 5min |
| 1.2 | 编写 `accounts.yaml` 账号注册表 | 文件 | 30min |
| 1.3 | 编写 `api-conventions.yaml` API 规约 | 文件 | 30min |
| 1.4 | 编写 `global-config.yaml` 全局配置 | 文件 | 20min |
| 1.5 | 与现有 `environments/*.yaml` 做差异分析，去重 | 对照表 | 20min |

### Phase 2: 实现 Python 共享模块 ⭐ P0

| 序号 | 任务 | 产出物 | 估计工时 |
|------|------|--------|---------|
| 2.1 | 实现 `config_loader.py` 统一配置加载器 | 模块 | 40min |
| 2.2 | 实现 `api_client.py` API 客户端基类 | 模块 | 40min |
| 2.3 | 实现 `auth_manager.py` 认证管理器 | 模块 | 30min |
| 2.4 | 编写 `__init__.py` 统一导出 | 模块 | 5min |

### Phase 3: 改造现有工作流引用 ⭐ P1

| 序号 | 任务 | 影响范围 | 估计工时 |
|------|------|---------|---------|
| 3.1 | 更新 `step5-api-test.md` 中的 conftest.py 示例代码，改用新模块 | 文档 | 20min |
| 3.2 | 更新 `step6-automation-test.md` 中的 conftest.py/base_page.py 示例代码 | 文档 | 20min |
| 3.3 | 更新 `step4-test-preparation.md` 中 test-config.yaml 结构 | 文档 | 15min |
| 3.4 | 更新 `references/test-environment-config.md` 添加共享配置引用 | 文档 | 15min |
| 3.5 | 更新 `skills/api-test-spec.md` 添加 API 客户端基类引用 | 文档 | 10min |
| 3.6 | 更新 `skills/automation-test-spec.md` 添加配置加载器引用 | 文档 | 10min |

### Phase 4: 模板和初始化流程适配 ⭐ P1

| 序号 | 任务 | 影响范围 | 估计工时 |
|------|------|---------|---------|
| 4.1 | 更新 `init-workflow/phase1-generate.md` 确保 `.claude/config/` 被复制 | init | 10min |
| 4.2 | 更新 `init-workflow/phase2-update.md` 确保配置目录同步 | update | 10min |
| 4.3 | 更新 `meta.json` 版本号和 changelog | meta | 5min |
| 4.4 | 更新 `QUICKSTART.md` 添加账号配置说明 | 文档 | 15min |

### Phase 5: 扩展至其他岗位（可选） ⭐ P2

| 序号 | 任务 | 说明 |
|------|------|------|
| 5.1 | 评估 backend/frontend/product-manager 岗位是否可复用 `.claude/config/` | 跨角色共享 |
| 5.2 | 如可复用，添加跨岗位配置引用文档 | 减少重复 |

---

## 五、文件变更清单

### 新增文件

| 文件 | 用途 |
|------|------|
| `.claude/config/accounts.yaml` | 账号注册表（PAC/PC/PDA/M2M） |
| `.claude/config/api-conventions.yaml` | API 调用规约（固定Header/参数/认证） |
| `.claude/config/global-config.yaml` | 全局配置（超时/重试/开关/日志） |
| `.claude/claude_tests/__init__.py` | 共享模块包 |
| `.claude/claude_tests/config_loader.py` | 统一配置加载器 |
| `.claude/claude_tests/api_client.py` | API 客户端基类 |
| `.claude/claude_tests/auth_manager.py` | 认证管理器 |

### 修改文件

| 文件 | 变更内容 |
|------|---------|
| `workflow/step5-api-test.md` | conftest.py 示例改用 api_client + config_loader |
| `workflow/step6-automation-test.md` | conftest.py/base_page.py 示例改用共享模块 |
| `workflow/step4-test-preparation.md` | test-config.yaml 增加 extends 机制 |
| `references/test-environment-config.md` | 添加共享配置层说明 |
| `skills/api-test-spec.md` | 添加基类引用 |
| `skills/automation-test-spec.md` | 添加配置加载器引用 |
| `init-workflow/phase1-generate.md` | 添加 .claude/config/ 复制步骤 |
| `init-workflow/phase2-update.md` | 添加配置目录同步步骤 |
| `meta.json` | 版本号更新 |
| `QUICKSTART.md` | 添加账号配置章节 |

### 不变文件

| 文件 | 原因 |
|------|------|
| `environments/*.yaml` (5 files) | 环境差异化数据源，保持不变 |
| `references/external-systems.md` | 系统级引用，无需改动 |

---

## 六、使用示例

### 6.1 API 测试中使用（Step 5）

```python
# 改造前 (conftest.py)
@pytest.fixture(scope="session")
def base_url(test_config):
    return test_config['environment']['base_url']

@pytest.fixture(scope="session")
def auth_headers(base_url):
    response = requests.post(f"{base_url}/api/v1/auth/login", json={
        "username": "admin_test",   # 硬编码!
        "password": "Admin@12345"   # 硬编码!
    })
    token = response.json()['data']['token']
    return {"Authorization": f"Bearer {token}"}

# 改造后 (conftest.py)
from claude_tests import get_config, BaseAPIClient

@pytest.fixture(scope="session")
def api_client():
    config = get_config("workflow/{REQ-ID}-test-config.yaml")
    client = BaseAPIClient(
        base_url=config.get_env_url(),
    )
    client.login(account_type=config.get("overrides", {}).get("account_type", "pc"))
    return client
```

### 6.2 自动化测试中使用（Step 6）

```python
# 改造前
@pytest.fixture(scope="session")
def test_config():
    import yaml
    with open('../test-data/config/test_config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

# 改造后
from claude_tests import get_config

@pytest.fixture(scope="session")
def test_config():
    return get_config("workflow/{REQ-ID}-test-config.yaml")
```

### 6.3 多账号切换

```python
# 使用 PAC 管理后台账号
client = BaseAPIClient(base_url)
client.login(account_type="pac")

# 使用 PDA 手持终端账号
client = BaseAPIClient(base_url)
client.login(account_type="pda")
```

---

## 七、风险与应对

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| 环境变量命名与现有冲突 | 已有脚本报错 | Phase 3 改造时向后兼容，保留旧变量名别名 |
| 多项目 accounts.yaml 差异大 | 模板无法通用 | 提供默认模板 + 项目自定义覆盖机制 |
| M2M 认证方式特殊（API Key 非 JWT） | api_client 需要分支 | auth_manager 按 auth_type 分派 |
| 跨岗位配置耦合 | 一个岗位改配置影响其他 | roles 各自拥有 `.claude/config/` 副本，按需同步 |

---

## 八、验收标准

1. **账号配置统一**: PAC/PC/PDA/M2M 所有账号类型的凭证通过 `accounts.yaml` 注册表管理，测试代码不再硬编码账号密码
2. **HTTP 参数自动注入**: `BaseAPIClient` 自动注入 `Content-Type: application/json`、`X-Requested-With`、防缓存时间戳等固定参数
3. **Token 管理集中化**: `AuthManager` 支持多账号类型的 Token 缓存和自动刷新，测试脚本调用 `client.login("pc")` 即可
4. **配置层次清晰**: global → api-conventions → accounts → env → requirement 五层加载，就近覆盖
5. **现有工作流文档已更新**: step5/step6/step4 中的示例代码全部切换为使用新模块
6. **向后兼容**: 旧的 env var 命名方式继续有效，无需强制迁移
