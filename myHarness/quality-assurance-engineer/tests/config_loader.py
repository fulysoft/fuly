"""
IMS 测试共享模块 — 统一配置加载器

层次化配置加载，优先级从低到高:
  1. global-config.yaml     (全局默认值)
  2. api-conventions.yaml   (API 规约)
  3. accounts.yaml          (账号注册表)
  4. 环境变量               (运行时覆盖)
  5. {REQ-ID}-test-config.yaml (需求级覆盖)

使用方式:
    from claude_tests import get_config

    config = get_config()
    username, password = config.get_credential("pc")
    headers = config.get_api_headers()
"""

import os
import yaml
from pathlib import Path
from typing import Any, Optional
from functools import lru_cache


class ConfigLoader:
    """统一配置加载器 — 层次化合并所有配置源"""

    # 配置根目录（相对于本模块: claude_tests/ -> ../config/）
    CONFIG_ROOT = Path(__file__).resolve().parent.parent / "config"

    def __init__(self, req_config_path: Optional[str] = None):
        """
        Args:
            req_config_path: 需求级配置文件路径 (如 "workflow/REQ001-test-config.yaml")
                             可为相对路径（相对于项目根）或绝对路径
        """
        self._global = self._load_yaml("global-config.yaml")
        self._api = self._load_yaml("api-conventions.yaml")
        self._accounts = self._load_yaml("accounts.yaml")
        self._req = {}
        self._project_root = None

        if req_config_path:
            req_path = Path(req_config_path)
            if not req_path.is_absolute():
                # 查找项目根目录（包含 .claude/ 的目录）
                self._project_root = self._find_project_root()
                req_path = self._project_root / req_path
            if req_path.exists():
                self._req = self._load_yaml(str(req_path))

        # 环境名: 环境变量 TEST_ENV > 需求配置 selected > 默认 sit
        self._env_name = os.environ.get(
            "TEST_ENV",
            self._req.get("environment", {}).get("selected", "sit")
        )

    # ------------------------------------------------------------------
    # 内部方法
    # ------------------------------------------------------------------

    def _find_project_root(self) -> Path:
        """向上查找包含 .claude/ 目录的项目根"""
        current = Path.cwd()
        for parent in [current] + list(current.parents):
            if (parent / ".claude").is_dir():
                return parent
        return current

    def _load_yaml(self, path: str) -> dict:
        """加载 YAML 文件，文件不存在时返回空字典"""
        full = Path(path)
        if not full.is_absolute():
            full = self.CONFIG_ROOT / path
        if full.exists():
            with open(full, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}

    # ------------------------------------------------------------------
    # 环境
    # ------------------------------------------------------------------

    @property
    def env_name(self) -> str:
        """当前环境 key（sit / uat / xinji / jingmen / ajn）"""
        return self._env_name

    @property
    def project_root(self) -> Optional[Path]:
        """项目根目录"""
        if self._project_root is None:
            self._project_root = self._find_project_root()
        return self._project_root

    # ------------------------------------------------------------------
    # 账号凭证
    # ------------------------------------------------------------------

    def get_account_config(self, account_type: str) -> dict:
        """
        获取指定账号类型在当前环境下的配置字典。
        包含 username_env, password_env, has_enterprise_selector 等字段。
        """
        accts = self._accounts.get("accounts", {})
        type_cfg = accts.get(account_type, {})
        env_cfg = type_cfg.get("environments", {}).get(self._env_name, {})
        return env_cfg

    def get_credential(self, account_type: str = None) -> tuple:
        """
        从环境变量读取实际账号密码。

        Args:
            account_type: 账号类型 (pac/pc/pda/tablet/m2m)，默认使用策略中的 default_type

        Returns:
            (username, password) 元组。未配置时对应元素为空字符串。

        Raises:
            ValueError: 账号类型不存在
        """
        if account_type is None:
            account_type = self._accounts.get("strategy", {}).get("default_type", "pc")

        cfg = self.get_account_config(account_type)
        if not cfg:
            raise ValueError(
                f"账号类型 '{account_type}' 在环境 '{self._env_name}' 下未配置。"
                f"请检查 accounts.yaml。"
            )

        username_env = cfg.get("username_env", "")
        password_env = cfg.get("password_env", "")

        username = os.environ.get(username_env, "") if username_env else ""
        password = os.environ.get(password_env, "") if password_env else ""

        return username, password

    def get_credential_for_enterprise(self, account_type: str, enterprise: str) -> tuple:
        """
        获取指定企业在当前环境下的独立账号密码。
        如果该企业未配置独立账号，回退到账号类型的默认凭证。

        Args:
            account_type: 账号类型
            enterprise: 企业名称

        Returns:
            (username, password) 元组
        """
        cfg = self.get_account_config(account_type)
        enterprises = cfg.get("enterprises", {})

        if enterprise in enterprises:
            ent = enterprises[enterprise]
            username = os.environ.get(ent.get("username_env", ""), "")
            password = os.environ.get(ent.get("password_env", ""), "")
            if username and password:
                return username, password

        # 回退到默认凭证
        return self.get_credential(account_type)

    def has_enterprise_selector(self, account_type: str = "pc") -> bool:
        """当前环境下是否需要企业选择器"""
        cfg = self.get_account_config(account_type)
        return cfg.get("has_enterprise_selector", False)

    # ------------------------------------------------------------------
    # API 规约
    # ------------------------------------------------------------------

    def get_api_headers(self, extra: dict = None) -> dict:
        """
        构建标准 API 请求 Headers。
        自动注入 Content-Type, Accept, X-Requested-With 等固定 Header。
        """
        headers = dict(self._api.get("headers", {}).get("common", {}))
        headers.update(extra or {})
        return headers

    def get_conditional_headers(self, account_type: str = "pc") -> dict:
        """构建条件 Headers（租户ID、客户端类型、语言等）"""
        conditional = self._api.get("headers", {}).get("conditional", {})
        headers = {}
        for key, cfg in conditional.items():
            required_for = cfg.get("required_for", [])
            if self._env_name in required_for or not required_for:
                source = cfg.get("source", "static")
                if source == "static":
                    headers[key] = cfg.get("default", "")
                elif source == "account_type":
                    headers[key] = account_type.upper()
                elif source == "environment":
                    headers[key] = cfg.get("default", "")
        return headers

    def get_auth_header(self, token: str) -> dict:
        """构建 Bearer Token 认证 Header"""
        auth_cfg = self._api.get("auth", {}).get("methods", {}).get("bearer_jwt", {})
        header_name = auth_cfg.get("header", "Authorization")
        fmt = auth_cfg.get("format", "Bearer {token}")
        return {header_name: fmt.format(token=token)}

    def get_query_params(self) -> dict:
        """获取自动注入的 Query 参数（如防缓存时间戳）"""
        import time
        params = {}
        common = self._api.get("query_params", {}).get("common", {})
        for k, v in common.items():
            if v == "{{timestamp}}":
                params[k] = str(int(time.time() * 1000))
            else:
                params[k] = v
        return params

    # ------------------------------------------------------------------
    # 超时 / 重试 / 性能
    # ------------------------------------------------------------------

    @property
    def timeout_ms(self) -> int:
        """API 请求超时（毫秒）"""
        return self._api.get("request", {}).get("timeout_ms", 30000)

    @property
    def connect_timeout_ms(self) -> int:
        """连接超时（毫秒）"""
        return self._api.get("request", {}).get("connect_timeout_ms", 5000)

    @property
    def max_retries(self) -> int:
        """最大重试次数"""
        return self._api.get("request", {}).get("max_retries", 3)

    def get_retry_policy(self) -> dict:
        """业务重试策略"""
        return self._global.get("retry", {})

    def get_performance_baseline(self) -> dict:
        """性能基线（avg/P95/P99）"""
        return self._api.get("performance", {})

    # ------------------------------------------------------------------
    # 响应规范
    # ------------------------------------------------------------------

    @property
    def success_code(self) -> int:
        """标准响应信封中的成功 code"""
        return self._api.get("response", {}).get("standard_envelope", {}).get("success_code", 0)

    @property
    def response_code_field(self) -> str:
        """响应中业务码的字段名"""
        return self._api.get("response", {}).get("standard_envelope", {}).get("code_field", "code")

    @property
    def response_data_field(self) -> str:
        """响应中数据负载的字段名"""
        return self._api.get("response", {}).get("standard_envelope", {}).get("data_field", "data")

    @property
    def response_message_field(self) -> str:
        """响应中提示信息的字段名"""
        return self._api.get("response", {}).get("standard_envelope", {}).get("message_field", "message")

    # ------------------------------------------------------------------
    # 全局配置
    # ------------------------------------------------------------------

    @property
    def page_load_timeout_ms(self) -> int:
        """Playwright 页面加载超时"""
        return self._global.get("timeouts", {}).get("default_page_load_ms", 30000)

    @property
    def element_wait_timeout_ms(self) -> int:
        """Playwright 元素等待超时"""
        return self._global.get("timeouts", {}).get("default_element_wait_ms", 10000)

    @property
    def headless(self) -> bool:
        """是否无头模式"""
        return self._global.get("browser", {}).get("headless", True)

    @property
    def screenshot_on_failure(self) -> bool:
        """失败时是否截图"""
        return self._global.get("browser", {}).get("screenshot_on_failure", True)

    @property
    def viewport(self) -> dict:
        """浏览器视口"""
        return self._global.get("browser", {}).get("viewport", {"width": 1920, "height": 1080})

    def get_pytest_config(self) -> dict:
        """pytest 配置"""
        return self._global.get("pytest", {})

    def get_test_data_config(self) -> dict:
        """测试数据标识配置"""
        return self._global.get("test_data", {})

    def get_sensitive_fields(self) -> list:
        """需要脱敏的敏感字段列表"""
        return self._global.get("logging", {}).get("sensitive_fields", [])

    # ------------------------------------------------------------------
    # 需求级覆盖
    # ------------------------------------------------------------------

    def get_requirement_overrides(self) -> dict:
        """获取需求级覆盖配置"""
        return self._req.get("overrides", {})

    def get_target_enterprise(self) -> str:
        """获取本需求的目标企业"""
        return self._req.get("requirement", {}).get("target_enterprise", "")


# =============================================================================
# 单例
# =============================================================================

_config_instance: Optional[ConfigLoader] = None


def get_config(req_config_path: Optional[str] = None) -> ConfigLoader:
    """
    获取全局配置加载器单例。

    首次调用时初始化，后续调用返回同一实例。
    如需重新加载，调用 reset_config()。

    Args:
        req_config_path: 需求级配置文件路径
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader(req_config_path)
    return _config_instance


def reset_config():
    """重置配置单例（测试中使用）"""
    global _config_instance
    _config_instance = None
