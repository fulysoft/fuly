"""
GitLab API 封装

封装 GitLab REST API 调用逻辑，包括认证、MR 操作等。

GitLab API 文档: https://docs.gitlab.com/ee/api/

环境变量：
  GITLAB_BASE_URL    — GitLab 地址（如 http://git.dtsimple.pro）
  GITLAB_TOKEN       — GitLab Private Access Token（PAT）
"""

import os
from typing import Optional
from urllib.parse import quote

import httpx


# ── 异常定义 ─────────────────────────────────────────────────────

class GitLabError(Exception):
    """GitLab API 错误基类"""
    pass


class AuthenticationError(GitLabError):
    """认证失败"""
    pass


class APIError(GitLabError):
    """API 调用失败"""
    pass


# ── 配置读取 ─────────────────────────────────────────────────────

def get_config() -> dict:
    """
    从环境变量或 .mcp.json 读取 GitLab 配置。

    查找顺序：
    1. 环境变量（GITLAB_BASE_URL, GITLAB_TOKEN）
    2. 项目 .mcp.json 中 fuly-harness MCP Server 的 env 字段

    Returns:
        {
            "base_url": "http://git.dtsimple.pro",
            "token": "glpat-xxx"
        }
    """
    from .. import config_checker

    base_url = config_checker.get_mcp_env("GITLAB_BASE_URL", "").strip().rstrip("/")
    token = config_checker.get_mcp_env("GITLAB_TOKEN", "").strip()

    if not base_url:
        base_url = "http://git.dtsimple.pro"

    if not token:
        # 配置缺失 — 返回结构化引导信息，让 Claude Code 强制询问用户
        prompt = config_checker.build_gitlab_config_prompt()
        raise AuthenticationError(prompt)

    return {
        "base_url": base_url,
        "token": token,
    }


# ── API 请求 ─────────────────────────────────────────────────────

def api_request(method: str, path: str, config: dict, **kwargs) -> dict:
    """
    发起 GitLab API 请求。

    Args:
        method: HTTP 方法（GET/POST/PUT/DELETE）
        path: API 路径（如 /projects/1/merge_requests）
        config: 配置字典
        **kwargs: 传递给 httpx 的其他参数（json, params 等）

    Returns:
        API 返回的 JSON 数据（或空 dict）
    """
    url = f"{config['base_url']}/api/v4{path}"
    headers = {
        "PRIVATE-TOKEN": config["token"],
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=30) as client:
            resp = client.request(method, url, headers=headers, **kwargs)

            if resp.status_code == 401:
                raise AuthenticationError(
                    "GitLab 认证失败，请检查 GITLAB_TOKEN 是否正确。\n"
                    f"接口返回：{resp.text}"
                )

            resp.raise_for_status()

            # 部分接口返回空内容
            if resp.status_code == 204 or not resp.text:
                return {}

            return resp.json()

    except httpx.HTTPStatusError as e:
        raise APIError(
            f"GitLab API 错误 [{e.response.status_code}]: {e.response.text}"
        )
    except httpx.RequestError as e:
        raise APIError(f"请求失败：{e}")
    except Exception as e:
        raise APIError(f"未知错误：{e}")


# ── 项目相关 ─────────────────────────────────────────────────────

def search_project(config: dict, keyword: str) -> list[dict]:
    """
    搜索项目。

    Args:
        config: GitLab 配置
        keyword: 搜索关键词

    Returns:
        匹配的项目列表
    """
    return api_request(
        "GET", "/projects",
        config,
        params={"search": keyword, "per_page": 10},
    )


def get_project_by_path(config: dict, project_path: str) -> dict:
    """
    通过路径获取项目信息。

    Args:
        config: GitLab 配置
        project_path: 项目路径（如 "ai-project/fuly-harness"）

    Returns:
        项目信息字典
    """
    encoded_path = quote(project_path, safe="")
    return api_request("GET", f"/projects/{encoded_path}", config)


# ── 用户相关 ─────────────────────────────────────────────────────

def get_current_user(config: dict) -> dict:
    """获取当前 Token 对应的用户信息。"""
    return api_request("GET", "/user", config)


def search_user(config: dict, username: str) -> list[dict]:
    """
    搜索用户。

    Args:
        config: GitLab 配置
        username: 用户名

    Returns:
        匹配的用户列表
    """
    return api_request(
        "GET", "/users",
        config,
        params={"username": username},
    )


# ── MR 相关 ───────────────────────────────────────────────────────

def create_merge_request(
    config: dict,
    project_id: int,
    source_branch: str,
    target_branch: str,
    title: str,
    description: str = "",
    reviewer_ids: Optional[list[int]] = None,
    labels: Optional[str] = None,
) -> dict:
    """
    创建合并请求（MR）。

    Args:
        config: GitLab 配置
        project_id: 项目 ID
        source_branch: 源分支
        target_branch: 目标分支
        title: MR 标题
        description: MR 描述
        reviewer_ids: 审查人用户 ID 列表
        labels: 逗号分隔的标签（如 "enhancement,bug"）

    Returns:
        MR 信息字典
    """
    payload = {
        "source_branch": source_branch,
        "target_branch": target_branch,
        "title": title,
        "description": description,
    }

    if reviewer_ids:
        payload["reviewer_ids"] = reviewer_ids
    if labels:
        payload["labels"] = labels

    return api_request(
        "POST",
        f"/projects/{project_id}/merge_requests",
        config,
        json=payload,
    )


def get_merge_request(config: dict, project_id: int, mr_iid: int) -> dict:
    """
    获取 MR 详情。

    Args:
        config: GitLab 配置
        project_id: 项目 ID
        mr_iid: MR 的内部 ID（在项目中唯一）

    Returns:
        MR 信息字典
    """
    return api_request(
        "GET",
        f"/projects/{project_id}/merge_requests/{mr_iid}",
        config,
    )


def list_merge_requests(
    config: dict,
    project_id: int,
    state: str = "opened",
    target_branch: Optional[str] = None,
) -> list[dict]:
    """
    列出项目的 MR。

    Args:
        config: GitLab 配置
        project_id: 项目 ID
        state: 状态过滤（opened/closed/merged/all）
        target_branch: 目标分支过滤

    Returns:
        MR 列表
    """
    params = {"state": state}
    if target_branch:
        params["target_branch"] = target_branch

    return api_request(
        "GET",
        f"/projects/{project_id}/merge_requests",
        config,
        params=params,
    )
