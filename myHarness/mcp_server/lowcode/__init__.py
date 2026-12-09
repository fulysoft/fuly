"""
MTS 低代码平台 MCP 工具集

提供低代码平台页面配置的查询与编辑能力。
通过环境变量配置认证信息：
- MTS_AUTH_TOKEN: 认证 Token
- MTS_API_BASE_URL: API 基地址（默认 http://dev.fj.dtsimple.pro:90/api）
"""

from . import tools

__all__ = ["tools"]
