"""
GitLab MCP 工具函数

提供 gitlab_ping、gitlab_create_mr、gitlab_search_project 等 MCP 工具实现。
"""

from typing import Optional

from . import api


# ── 连接测试 ─────────────────────────────────────────────────────

def ping() -> dict:
    """
    测试 GitLab 连接。

    验证 Token 是否有效，返回当前用户信息。
    """
    config = None
    try:
        config = api.get_config()
        user = api.get_current_user(config)

        return {
            "success": True,
            "message": "GitLab 连接正常",
            "gitlab_url": config["base_url"],
            "user": {
                "id": user.get("id"),
                "username": user.get("username"),
                "name": user.get("name"),
                "email": user.get("email"),
            },
        }

    except api.AuthenticationError as e:
        return {
            "success": False,
            "message": str(e),
            "gitlab_url": config.get("base_url", "未配置") if config else "未配置",
            "authenticated": False,
        }
    except Exception as e:
        return {
            "success": False,
            "message": str(e),
        }


# ── 项目操作 ─────────────────────────────────────────────────────

def search_project(keyword: str) -> dict:
    """
    搜索 GitLab 项目。

    Args:
        keyword: 搜索关键词

    Returns:
        {
            "success": true,
            "keyword": "...",
            "projects": [{"id": ..., "path_with_namespace": "...", "name": "..."}]
        }
    """
    try:
        config = api.get_config()
        projects = api.search_project(config, keyword)

        return {
            "success": True,
            "keyword": keyword,
            "count": len(projects),
            "projects": [
                {
                    "id": p.get("id"),
                    "path_with_namespace": p.get("path_with_namespace"),
                    "name": p.get("name"),
                    "web_url": p.get("web_url"),
                }
                for p in projects
            ],
        }

    except Exception as e:
        return {"success": False, "error": str(e), "keyword": keyword}


def get_project(project_path: str) -> dict:
    """
    通过路径获取项目信息。

    Args:
        project_path: 项目路径（如 "ai-project/fuly-harness"）

    Returns:
        {
            "success": true,
            "project": {"id": ..., "path_with_namespace": "...", ...}
        }
    """
    try:
        config = api.get_config()
        project = api.get_project_by_path(config, project_path)

        return {
            "success": True,
            "project_path": project_path,
            "project": {
                "id": project.get("id"),
                "path_with_namespace": project.get("path_with_namespace"),
                "name": project.get("name"),
                "web_url": project.get("web_url"),
                "default_branch": project.get("default_branch"),
            },
        }

    except Exception as e:
        return {"success": False, "error": str(e), "project_path": project_path}


# ── 用户操作 ─────────────────────────────────────────────────────

def search_user(username: str) -> dict:
    """
    搜索 GitLab 用户。

    Args:
        username: 用户名

    Returns:
        {
            "success": true,
            "username": "...",
            "users": [{"id": ..., "username": "...", "name": "..."}]
        }
    """
    try:
        config = api.get_config()
        users = api.search_user(config, username)

        return {
            "success": True,
            "username": username,
            "count": len(users),
            "users": [
                {
                    "id": u.get("id"),
                    "username": u.get("username"),
                    "name": u.get("name"),
                    "state": u.get("state"),
                }
                for u in users
            ],
        }

    except Exception as e:
        return {"success": False, "error": str(e), "username": username}


# ── MR 操作 ───────────────────────────────────────────────────────

def create_mr(
    project_path: str,
    source_branch: str,
    target_branch: str,
    title: str,
    description: str = "",
    reviewer_usernames: Optional[list[str]] = None,
    labels: Optional[str] = None,
) -> dict:
    """
    创建合并请求（MR）。

    Args:
        project_path: 项目路径（如 "ai-project/fuly-harness"）
        source_branch: 源分支
        target_branch: 目标分支
        title: MR 标题
        description: MR 描述
        reviewer_usernames: 审查人用户名列表（自动查找用户 ID）
        labels: 逗号分隔的标签（如 "enhancement,bug"）

    Returns:
        {
            "success": true,
            "mr": {"iid": ..., "web_url": "...", "state": "opened", ...}
        }
    """
    try:
        config = api.get_config()

        # 获取项目 ID
        project = api.get_project_by_path(config, project_path)
        project_id = project["id"]

        # 查找审查人用户 ID
        reviewer_ids = None
        if reviewer_usernames:
            reviewer_ids = []
            for uname in reviewer_usernames:
                users = api.search_user(config, uname)
                if users:
                    reviewer_ids.append(users[0]["id"])
                else:
                    return {
                        "success": False,
                        "error": f"未找到用户：{uname}",
                        "project_path": project_path,
                        "source_branch": source_branch,
                        "target_branch": target_branch,
                    }

        # 创建 MR
        mr = api.create_merge_request(
            config=config,
            project_id=project_id,
            source_branch=source_branch,
            target_branch=target_branch,
            title=title,
            description=description,
            reviewer_ids=reviewer_ids,
            labels=labels,
        )

        return {
            "success": True,
            "project_path": project_path,
            "mr": {
                "iid": mr.get("iid"),
                "title": mr.get("title"),
                "state": mr.get("state"),
                "web_url": mr.get("web_url"),
                "source_branch": mr.get("source_branch"),
                "target_branch": mr.get("target_branch"),
            },
            "message": f"MR 已创建：{mr.get('web_url')}",
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "project_path": project_path,
            "source_branch": source_branch,
            "target_branch": target_branch,
        }


def get_mr(project_path: str, mr_iid: int) -> dict:
    """
    获取 MR 详情。

    Args:
        project_path: 项目路径
        mr_iid: MR 的内部 ID

    Returns:
        {
            "success": true,
            "mr": {"iid": ..., "state": "...", "web_url": "...", ...}
        }
    """
    try:
        config = api.get_config()
        project = api.get_project_by_path(config, project_path)
        mr = api.get_merge_request(config, project["id"], mr_iid)

        return {
            "success": True,
            "project_path": project_path,
            "mr": {
                "iid": mr.get("iid"),
                "title": mr.get("title"),
                "state": mr.get("state"),
                "web_url": mr.get("web_url"),
                "source_branch": mr.get("source_branch"),
                "target_branch": mr.get("target_branch"),
                "author": mr.get("author", {}).get("username"),
                "reviewers": [
                    r.get("username")
                    for r in mr.get("reviewers", [])
                ],
                "created_at": mr.get("created_at"),
                "updated_at": mr.get("updated_at"),
            },
        }

    except Exception as e:
        return {"success": False, "error": str(e), "project_path": project_path, "mr_iid": mr_iid}


def list_mrs(
    project_path: str,
    state: str = "opened",
    target_branch: Optional[str] = None,
) -> dict:
    """
    列出项目的 MR。

    Args:
        project_path: 项目路径
        state: 状态过滤（opened/closed/merged/all）
        target_branch: 目标分支过滤

    Returns:
        {
            "success": true,
            "count": ...,
            "mrs": [{"iid": ..., "title": "...", "state": "...", "web_url": "..."}]
        }
    """
    try:
        config = api.get_config()
        project = api.get_project_by_path(config, project_path)
        mrs = api.list_merge_requests(config, project["id"], state, target_branch)

        return {
            "success": True,
            "project_path": project_path,
            "state": state,
            "target_branch": target_branch,
            "count": len(mrs),
            "mrs": [
                {
                    "iid": m.get("iid"),
                    "title": m.get("title"),
                    "state": m.get("state"),
                    "web_url": m.get("web_url"),
                    "source_branch": m.get("source_branch"),
                    "target_branch": m.get("target_branch"),
                }
                for m in mrs
            ],
        }

    except Exception as e:
        return {"success": False, "error": str(e), "project_path": project_path}
