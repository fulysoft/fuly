"""
禅道 API 封装

封装禅道 REST API 调用逻辑，包括认证、Token 管理等。

注意：
- 禅道开源版 API 功能有限，部分接口可能不可用
- API 基地址通常为：{ZENTAO_BASE_URL}/api.php/v1/
- 认证方式：POST /tokens 获取 token，后续请求带 Token header
"""

import os
from typing import Optional

import httpx


# ── 异常定义 ─────────────────────────────────────────────────────

class ZentaoError(Exception):
    """Zentao API 错误基类"""
    pass


class AuthenticationError(ZentaoError):
    """认证失败"""
    pass


class APIError(ZentaoError):
    """API 调用失败"""
    pass


# ── 配置读取 ─────────────────────────────────────────────────────

def get_config() -> dict:
    """
    从环境变量或 .mcp.json 读取禅道配置。

    查找顺序：
    1. 环境变量（ZENTAO_BASE_URL, ZENTAO_USER, ZENTAO_PASSWORD）
    2. 项目 .mcp.json 中 fuly-harness MCP Server 的 env 字段

    Returns:
        {
            "base_url": "http://zentao.dtsimple.pro/zentao",
            "user": "账号",
            "password": "密码"
        }
    """
    from .. import config_checker

    base_url = config_checker.get_mcp_env("ZENTAO_BASE_URL", "").rstrip("/")
    user = config_checker.get_mcp_env("ZENTAO_USER", "")
    password = config_checker.get_mcp_env("ZENTAO_PASSWORD", "")

    if not base_url:
        # 使用默认地址
        base_url = "http://zentao.dtsimple.pro/zentao"

    if not user or not password:
        # 配置缺失 — 返回结构化引导信息，让 Claude Code 强制询问用户
        prompt = config_checker.build_zentao_config_prompt()
        raise AuthenticationError(prompt)

    return {
        "base_url": base_url,
        "user": user,
        "password": password,
    }


# ── Token 管理 ───────────────────────────────────────────────────

_token_cache: dict[str, str] = {}


def get_token(config: dict) -> str:
    """
    获取禅道 API Token。

    优先使用缓存，过期后重新获取。
    """
    cache_key = f"{config['base_url']}:{config['user']}"

    if cache_key in _token_cache:
        return _token_cache[cache_key]

    # 调用 /tokens 接口获取 token
    url = f"{config['base_url']}/api.php/v1/tokens"
    payload = {
        "account": config["user"],
        "password": config["password"],
    }

    try:
        with httpx.Client(timeout=10) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

            # 禅道 API 返回格式：{"token": "xxx", ...}
            token = data.get("token")
            if not token:
                raise AuthenticationError(
                    f"获取 token 失败，返回数据：{data}\n"
                    "请检查账号密码是否正确。"
                )

            _token_cache[cache_key] = token
            return token

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            raise AuthenticationError(
                "禅道认证失败，请检查账号密码。\n"
                f"接口返回：{e.response.text}"
            )
        raise APIError(f"HTTP 错误 {e.response.status_code}: {e.response.text}")
    except httpx.RequestError as e:
        raise APIError(f"请求失败：{e}")
    except Exception as e:
        raise APIError(f"未知错误：{e}")


def api_request(method: str, path: str, config: dict, **kwargs) -> dict:
    """
    发起禅道 API 请求。

    Args:
        method: HTTP 方法（GET/POST/PUT/DELETE）
        path: API 路径（如 /products/1/stories/123）
        config: 配置字典
        **kwargs: 传递给 httpx 的其他参数

    Returns:
        API 返回的 JSON 数据
    """
    token = get_token(config)
    url = f"{config['base_url']}/api.php/v1{path}"
    headers = {
        "Token": token,
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=10) as client:
            resp = client.request(method, url, headers=headers, **kwargs)
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPStatusError as e:
        # Token 过期，清除缓存并重试一次
        if e.response.status_code == 401:
            cache_key = f"{config['base_url']}:{config['user']}"
            _token_cache.pop(cache_key, None)
            # 重试
            token = get_token(config)
            headers["Token"] = token
            with httpx.Client(timeout=10) as client:
                resp = client.request(method, url, headers=headers, **kwargs)
                resp.raise_for_status()
                return resp.json()
        raise APIError(f"HTTP 错误 {e.response.status_code}: {e.response.text}")
    except httpx.RequestError as e:
        raise APIError(f"请求失败：{e}")
