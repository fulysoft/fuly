"""
claude_tests — IMS 测试共享模块

统一配置加载 + API 客户端基类 + 认证管理器。

使用方式:

    # 需要在 sys.path 中添加 .claude/ 目录
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '.claude'))

    from claude_tests import get_config, BaseAPIClient, auth_manager

    # 加载配置
    config = get_config("workflow/REQ001-test-config.yaml")

    # 创建 API 客户端（自动注入固定 Header/参数）
    client = BaseAPIClient("http://test.fj.dtsimple.pro")
    client.login("pc")  # 从 accounts.yaml + 环境变量读取凭证

    # 发送请求
    resp = client.get("/api/v1/users")
    data = client.assert_success(resp)
"""

from .config_loader import ConfigLoader, get_config, reset_config
from .api_client import BaseAPIClient, AuthError
from .auth_manager import AuthManager, auth_manager

__all__ = [
    "ConfigLoader",
    "get_config",
    "reset_config",
    "BaseAPIClient",
    "AuthError",
    "AuthManager",
    "auth_manager",
]
