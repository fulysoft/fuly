"""
IMS 认证管理器 — 多账号类型 Token 生命周期管理

功能:
  - 缓存各账号类型的 Token，避免重复登录
  - Token 过期前自动刷新
  - 线程安全
  - 支持手动失效

使用方式:
    from claude_tests import auth_manager, BaseAPIClient, get_config

    config = get_config()
    client = BaseAPIClient("http://test.fj.dtsimple.pro")

    # 获取 PC 端 Token（首次调用自动登录，后续命中缓存）
    token = auth_manager.get_token("pc", client)

    # 获取 PAC 端 Token（独立缓存，不影响 PC）
    pac_token = auth_manager.get_token("pac", client)

    # 切换账号后手动失效
    auth_manager.invalidate("pc")
"""

import time
import threading
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Token 默认有效期（秒）— 如果登录响应中没有 expires_in 字段
DEFAULT_TOKEN_TTL_SECONDS = 7200
# 过期前多久刷新（秒）
DEFAULT_REFRESH_BEFORE_SECONDS = 300


class AuthManager:
    """
    多账号类型 Token 管理器（线程安全单例）。

    每个账号类型独立缓存，互不影响:
      - pc:  PC 业务终端的 Token
      - pac: PAC 管理后台的 Token
      - pda: PDA 手持终端的 Token
      - tablet: 平板终端的 Token
      - m2m: M2M API Key
    """

    def __init__(self):
        self._tokens: dict[str, dict] = {}  # {account_type: {token, expires_at, api_client}}
        self._lock = threading.Lock()

    def get_token(
        self,
        account_type: str = "pc",
        api_client=None,
        force_login: bool = False,
    ) -> str:
        """
        获取指定账号类型的 Token（缓存优先）。

        Args:
            account_type: 账号类型 (pac/pc/pda/tablet/m2m)
            api_client: BaseAPIClient 实例（首次登录时需要）
            force_login: 强制重新登录，忽略缓存

        Returns:
            有效的 Token / API Key 字符串
        """
        with self._lock:
            # 检查缓存
            if not force_login:
                cached = self._tokens.get(account_type)
                if cached:
                    expires_at = cached.get("expires_at", 0)
                    now = time.time()
                    if expires_at > now + DEFAULT_REFRESH_BEFORE_SECONDS:
                        logger.debug(
                            f"Token cache hit: {account_type} "
                            f"(expires in {int(expires_at - now)}s)"
                        )
                        return cached["token"]
                    else:
                        logger.debug(f"Token expired or expiring soon: {account_type}")

            # 需要登录 / 刷新
            if api_client is None:
                raise ValueError(
                    f"api_client 参数为必填项（{account_type} Token 需要登录获取）"
                )

            token = api_client.login(account_type)

            # 估算过期时间
            ttl = DEFAULT_TOKEN_TTL_SECONDS
            self._tokens[account_type] = {
                "token": token,
                "expires_at": time.time() + ttl,
            }

            logger.info(f"Token cached: {account_type} (TTL={ttl}s)")
            return token

    def invalidate(self, account_type: str = None):
        """
        清除 Token 缓存。

        Args:
            account_type: 指定账号类型（None = 清除所有）
        """
        with self._lock:
            if account_type:
                removed = self._tokens.pop(account_type, None)
                if removed:
                    logger.info(f"Token invalidated: {account_type}")
            else:
                count = len(self._tokens)
                self._tokens.clear()
                logger.info(f"All tokens invalidated ({count} entries)")

    def list_cached(self) -> list[str]:
        """列出当前缓存的账号类型"""
        with self._lock:
            result = []
            for at, info in self._tokens.items():
                remaining = int(info.get("expires_at", 0) - time.time())
                result.append(f"{at} (expires in {remaining}s)")
            return result


# =============================================================================
# 全局单例
# =============================================================================

auth_manager = AuthManager()
