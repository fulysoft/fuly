"""
IMS API 客户端基类

自动注入规约约定的:
  - 固定 HTTP Headers (Content-Type, Accept, X-Requested-With)
  - 条件 Headers (X-Tenant-Id, X-Client-Type, X-Lang)
  - 防缓存时间戳参数
  - 超时 / 重试配置

使用方式:
    from claude_tests import BaseAPIClient, get_config

    config = get_config("workflow/REQ001-test-config.yaml")
    client = BaseAPIClient("http://test.fj.dtsimple.pro")
    client.login(account_type="pc")  # 自动从环境变量读取凭证并登录

    resp = client.get("/api/v1/users", params={"page": 1})
    resp = client.post("/api/v1/orders", json_data={"orderId": "xxx"})
"""

import time
import logging
from typing import Optional
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config_loader import get_config

logger = logging.getLogger(__name__)


class AuthError(Exception):
    """认证失败异常"""
    pass


class BaseAPIClient:
    """
    IMS API 客户端基类。

    自动行为（无需手动处理）:
      - 注入 Content-Type: application/json, Accept: application/json
      - 注入 X-Requested-With: XMLHttpRequest
      - 注入防缓存时间戳 _t 参数
      - 注入条件 Headers (X-Tenant-Id, X-Client-Type, X-Lang)
      - 按规约设置超时和重试策略
      - Token 过期自动刷新（通过 AuthManager）

    禁止行为:
      - 禁止裸用 requests 库发送请求
      - 禁止手动拼接 URL（使用 path 参数）
      - 禁止在测试中硬编码 Content-Type / Authorization Header
    """

    def __init__(self, base_url: str, env_name: str = None):
        """
        Args:
            base_url: API 基础 URL（如 "http://test.fj.dtsimple.pro"）
            env_name: 环境名称，默认从配置读取
        """
        self.config = get_config()
        self.base_url = base_url.rstrip("/")
        self.env_name = env_name or self.config.env_name
        self._token: Optional[str] = None
        self._account_type: Optional[str] = None

        # 创建 Session
        self.session = requests.Session()

        # 自动注入固定 Headers
        self.session.headers.update(self.config.get_api_headers())

        # 配置重试策略
        self._setup_retry()

    # ------------------------------------------------------------------
    # 重试
    # ------------------------------------------------------------------

    def _setup_retry(self):
        """根据 api-conventions.yaml 配置 requests 重试策略"""
        retry_cfg = self.config._api.get("request", {})
        max_retries = retry_cfg.get("max_retries", 3)
        retry_statuses = retry_cfg.get("retry_on_status", [429, 502, 503, 504])
        backoff = retry_cfg.get("retry_backoff", "exponential")

        if backoff == "exponential":
            backoff_factor = 0.5
        else:
            backoff_factor = 0.1

        retry_strategy = Retry(
            total=max_retries,
            status_forcelist=retry_statuses,
            backoff_factor=backoff_factor,
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    # ------------------------------------------------------------------
    # 认证
    # ------------------------------------------------------------------

    @property
    def token(self) -> Optional[str]:
        return self._token

    @property
    def account_type(self) -> Optional[str]:
        return self._account_type

    def login(self, account_type: str = None, enterprise: str = None) -> str:
        """
        统一登录入口。

        1. 从 accounts.yaml 读取当前环境的凭证环境变量名
        2. 从环境变量读取实际账号密码
        3. 调用登录接口获取 JWT Token
        4. 自动注入 Authorization Header
        5. 自动注入条件 Headers (X-Client-Type 等)

        Args:
            account_type: 账号类型 (pac/pc/pda/tablet/m2m)
            enterprise: 目标企业名（多企业环境切换企业时指定）

        Returns:
            JWT Token 字符串

        Raises:
            AuthError: 登录失败
            ValueError: 账号类型未配置或环境变量未设置
        """
        if account_type is None:
            account_type = self.config._accounts.get("strategy", {}).get("default_type", "pc")

        self._account_type = account_type

        # M2M 使用 API Key 认证，不需要登录
        cfg = self.config.get_account_config(account_type)
        if cfg.get("auth_type") == "api_key":
            import os
            api_key = os.environ.get(cfg.get("api_key_env", ""), "")
            self.session.headers.update({"X-Api-Key": api_key})
            self._token = api_key
            logger.info(f"M2M API Key loaded for env={self.env_name}")
            return api_key

        # 获取凭证
        if enterprise:
            username, password = self.config.get_credential_for_enterprise(account_type, enterprise)
        else:
            username, password = self.config.get_credential(account_type)

        if not username or not password:
            raise ValueError(
                f"{account_type.upper()} 账号凭证未设置。\n"
                f"  账号类型: {account_type}\n"
                f"  环境: {self.env_name}\n"
                f"  需要的环境变量: 请参考 accounts.yaml 中 {account_type}.environments.{self.env_name}\n"
                f"  设置方法: export VAR_NAME='your_value'"
            )

        # 调用登录接口
        login_path = self.config._api.get("auth", {}).get("methods", {}).get(
            "bearer_jwt", {}
        ).get("login_path", "/api/v1/auth/login")

        resp = self._raw_post(login_path, json={
            "username": username,
            "password": password,
        })

        data = resp.json()
        code_field = self.config.response_code_field
        data_field = self.config.response_data_field

        if data.get(code_field) != self.config.success_code:
            raise AuthError(
                f"{account_type.upper()} 登录失败 [{self.env_name}]: "
                f"code={data.get(code_field)}, message={data.get(self.config.response_message_field)}"
            )

        # 提取 Token 并注入 Header
        self._token = data.get(data_field, {}).get("token")
        if not self._token:
            raise AuthError(f"{account_type.upper()} 登录响应中未找到 token 字段")

        self.session.headers.update(self.config.get_auth_header(self._token))

        # 注入条件 Headers
        self.session.headers.update(self.config.get_conditional_headers(account_type))

        logger.info(
            f"{account_type.upper()} 登录成功 [env={self.env_name}"
            + (f", enterprise={enterprise}" if enterprise else "")
            + "]"
        )
        return self._token

    def is_authenticated(self) -> bool:
        """检查是否已认证"""
        return self._token is not None

    # ------------------------------------------------------------------
    # 请求方法
    # ------------------------------------------------------------------

    def _build_url(self, path: str) -> str:
        """构建完整 URL"""
        return urljoin(self.base_url + "/", path.lstrip("/"))

    def _build_params(self, params: dict = None) -> dict:
        """自动注入固定 Query 参数（防缓存时间戳等）"""
        p = self.config.get_query_params()
        if params:
            p.update(params)
        return p

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        """统一请求入口"""
        url = self._build_url(path)

        # 处理 params
        if "params" in kwargs:
            kwargs["params"] = self._build_params(kwargs["params"])
        elif method.upper() in ("GET", "DELETE"):
            kwargs["params"] = self._build_params()

        # 默认超时
        if "timeout" not in kwargs:
            kwargs["timeout"] = self.config.timeout_ms / 1000

        logger.info(f"{method.upper()} {url}")
        resp = self.session.request(method=method, url=url, **kwargs)
        logger.info(f"  → {resp.status_code} ({len(resp.content)} bytes)")
        return resp

    def _raw_post(self, path: str, **kwargs) -> requests.Response:
        """内部：不注入额外参数的 POST（用于登录）"""
        url = self._build_url(path)
        if "timeout" not in kwargs:
            kwargs["timeout"] = self.config.timeout_ms / 1000
        return self.session.post(url, **kwargs)

    def get(self, path: str, params: dict = None, **kwargs) -> requests.Response:
        return self._request("GET", path, params=params, **kwargs)

    def post(self, path: str, json_data: dict = None, params: dict = None, **kwargs) -> requests.Response:
        return self._request("POST", path, json=json_data, params=params, **kwargs)

    def put(self, path: str, json_data: dict = None, params: dict = None, **kwargs) -> requests.Response:
        return self._request("PUT", path, json=json_data, params=params, **kwargs)

    def delete(self, path: str, params: dict = None, **kwargs) -> requests.Response:
        return self._request("DELETE", path, params=params, **kwargs)

    def patch(self, path: str, json_data: dict = None, params: dict = None, **kwargs) -> requests.Response:
        return self._request("PATCH", path, json=json_data, params=params, **kwargs)

    # ------------------------------------------------------------------
    # 便捷方法
    # ------------------------------------------------------------------

    def assert_success(self, resp: requests.Response) -> dict:
        """
        断言响应成功并返回 data 字段。
        失败时抛出 AssertionError 并包含完整的响应信息。
        """
        data = resp.json()
        code = data.get(self.config.response_code_field, -1)
        msg = data.get(self.config.response_message_field, "")

        assert code == self.config.success_code, (
            f"API 返回业务错误: code={code}, message={msg}\n"
            f"  URL: {resp.request.method} {resp.request.url}\n"
            f"  Status: {resp.status_code}"
        )

        return data.get(self.config.response_data_field)

    def assert_status(self, resp: requests.Response, expected_status: int) -> requests.Response:
        """断言 HTTP 状态码"""
        assert resp.status_code == expected_status, (
            f"HTTP 状态码不匹配: expected={expected_status}, actual={resp.status_code}\n"
            f"  URL: {resp.request.method} {resp.request.url}\n"
            f"  Body: {resp.text[:500]}"
        )
        return resp

    def close(self):
        """关闭会话"""
        self.session.close()
