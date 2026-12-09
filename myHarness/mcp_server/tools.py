"""
fuly-harness MCP 工具实现

定义所有 MCP 工具函数。
"""

from pathlib import Path
from typing import Optional

from . import core


def list_roles() -> dict:
    """
    列出所有可用岗位。

    Returns:
        {
            "success": true,
            "roles": [
                {
                    "nameEn": "back-end-engineer",
                    "name": "后端工程师",
                    "version": "1.0.0",
                    "description": "..."
                },
                ...
            ]
        }
    """
    try:
        repo_root = core.get_meta_root()
        roles = core.list_roles(repo_root)
        return {
            "success": True,
            "roles": roles,
            "repo_root": str(repo_root)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def get_role_info(role: str) -> dict:
    """
    获取岗位详细信息。

    Args:
        role: 岗位标识（如 back-end-engineer）

    Returns:
        {
            "success": true,
            "role": "back-end-engineer",
            "meta": {...},
            "has_workflow": true,
            "workflow_files": [...],
            "template_files": [...]
        }
    """
    try:
        repo_root = core.get_meta_root()
        info = core.get_role_info(repo_root, role)
        return {
            "success": True,
            "role": role,
            **info
        }
    except ValueError as e:
        # 获取可用岗位列表作为提示
        try:
            repo_root = core.get_meta_root()
            available = [d.name for d in repo_root.iterdir()
                        if d.is_dir() and (d / "meta.json").exists()]
            return {
                "success": False,
                "error": str(e),
                "available_roles": available
            }
        except Exception:
            return {
                "success": False,
                "error": str(e)
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def get_workflow_phases(role: str) -> dict:
    """
    获取工作流阶段信息。

    Args:
        role: 岗位标识（如 back-end-engineer）

    Returns:
        {
            "success": true,
            "role": "back-end-engineer",
            "phases": [
                {
                    "title": "Phase 1: 项目确认",
                    "file": "/path/to/phase1-confirm.md",
                    "master_file": "/path/to/master.md"
                },
                ...
            ]
        }
    """
    try:
        repo_root = core.get_meta_root()
        phases = core.get_workflow_phases(repo_root, role)
        return {
            "success": True,
            "role": role,
            "phases": phases
        }
    except ValueError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def read_workflow_file(role: str, filename: str) -> dict:
    """
    读取工作流文件内容。

    Args:
        role: 岗位标识（如 back-end-engineer）
        filename: 文件名（如 master.md, phase1-confirm.md, templates/01-project-info.md）

    Returns:
        {
            "success": true,
            "role": "back-end-engineer",
            "filename": "phase1-confirm.md",
            "content": "..."
        }
    """
    try:
        repo_root = core.get_meta_root()
        content = core.read_workflow_file(repo_root, role, filename)
        return {
            "success": True,
            "role": role,
            "filename": filename,
            "content": content
        }
    except ValueError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def init_harness(role: str, path: Optional[str] = None) -> dict:
    """
    定位岗位并创建初始化命令。

    在目标项目中写入基础配置，并创建 /init-harness 和 /update-harness 两个自定义命令。

    Args:
        role: 岗位标识（如 back-end-engineer）
        path: 目标项目路径（默认为当前工作目录）

    Returns:
        {
            "success": true,
            "role": "back-end-engineer",
            "role_name": "后端工程师",
            "target_dir": "/path/to/project",
            "master_path": "/path/to/master.md",
            "files_written": ["CLAUDE.md", ".claude/commands/init-harness.md", ".claude/commands/update-harness.md"],
            "warnings": []
        }
    """
    try:
        repo_root = core.get_meta_root()

        # 验证岗位
        meta = core.validate_role(repo_root, role)
        role_name = meta.get("name", "后端工程师")

        # 确定目标目录
        if path:
            target_dir = Path(path).resolve()
        else:
            target_dir = Path.cwd()

        # 注入工作流配置
        result = core.inject_workflow_config(
            repo_root=repo_root,
            role=role,
            target_dir=target_dir,
            role_name=role_name
        )

        return {
            "success": True,
            "role": role,
            "role_name": role_name,
            "target_dir": str(target_dir),
            "master_path": result["master_path"],
            "files_written": result["files_written"],
            "warnings": result["warnings"],
            "message": f"已为 {target_dir} 注入 {role_name} 工作流配置"
        }
    except ValueError as e:
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def inject_gitlab_mcp(
    gitlab_token: str,
    gitlab_base_url: str = "http://git.dtsimple.pro",
    path: Optional[str] = None,
) -> dict:
    """
    注入 GitLab 环境变量到 .mcp.json。

    Args:
        gitlab_token: GitLab Private Access Token
        gitlab_base_url: GitLab 地址（默认 http://git.dtsimple.pro）
        path: 目标项目路径（默认为当前工作目录）

    Returns:
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    try:
        if path:
            target_dir = Path(path).resolve()
        else:
            target_dir = Path.cwd()

        repo_root = core.get_meta_root()

        result = core.inject_gitlab_mcp_config(
            target_dir=target_dir,
            gitlab_token=gitlab_token,
            gitlab_base_url=gitlab_base_url,
            fuly_harness_root=str(repo_root),
        )

        return {
            "success": True,
            "target_dir": str(target_dir),
            **result,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def inject_lowcode_mcp(
    lowcode_user: str,
    lowcode_password: str,
    lowcode_base_url: str = "http://dev.fj.dtsimple.pro:90/api",
    path: Optional[str] = None,
) -> dict:
    """
    通过账号密码登录低代码平台，将获取的 Token 注入 .mcp.json。

    Args:
        lowcode_user: 登录账号
        lowcode_password: 登录密码
        lowcode_base_url: API 基地址（默认 http://dev.fj.dtsimple.pro:90/api）
        path: 目标项目路径（默认为当前工作目录）

    Returns:
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    try:
        if path:
            target_dir = Path(path).resolve()
        else:
            target_dir = Path.cwd()

        repo_root = core.get_meta_root()

        result = core.inject_lowcode_mcp_config(
            target_dir=target_dir,
            lowcode_user=lowcode_user,
            lowcode_password=lowcode_password,
            lowcode_base_url=lowcode_base_url,
            fuly_harness_root=str(repo_root),
        )

        return {
            "success": True,
            "target_dir": str(target_dir),
            **result,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def inject_knowledge_mcp(
    knowledge_user: str,
    knowledge_password: str,
    knowledge_repo_url: str = "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git",
    path: Optional[str] = None,
) -> dict:
    """
    注入知识库环境变量到 .mcp.json。

    Args:
        knowledge_user: Git 账号
        knowledge_password: Git 密码
        knowledge_repo_url: 知识库仓库地址
        path: 目标项目路径（默认为当前工作目录）

    Returns:
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    try:
        if path:
            target_dir = Path(path).resolve()
        else:
            target_dir = Path.cwd()

        repo_root = core.get_meta_root()

        result = core.inject_knowledge_mcp_config(
            target_dir=target_dir,
            knowledge_user=knowledge_user,
            knowledge_password=knowledge_password,
            knowledge_repo_url=knowledge_repo_url,
            fuly_harness_root=str(repo_root),
        )

        return {
            "success": True,
            "target_dir": str(target_dir),
            **result,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def update_templates() -> dict:
    """
    更新本地模板缓存。

    Returns:
        {
            "success": true,
            "message": "模板已更新到最新版本",
            "cache_dir": "/path/to/cache"
        }
    """
    try:
        result = core.update_templates()
        return result
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def inject_zentao_mcp(
    zentao_user: str,
    zentao_password: str,
    zentao_base_url: str = "http://zentao.dtsimple.pro/zentao",
    path: Optional[str] = None,
) -> dict:
    """
    注入 Zentao MCP Server 配置到目标项目。

    将 Zentao MCP 配置写入 .mcp.json，
    使 Claude Code 能够通过 MCP 协议访问禅道数据。

    Args:
        zentao_user: 禅道账号
        zentao_password: 禅道密码
        zentao_base_url: 禅道地址（默认 http://zentao.dtsimple.pro/zentao）
        path: 目标项目路径（默认为当前工作目录）

    Returns:
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    try:
        if path:
            target_dir = Path(path).resolve()
        else:
            target_dir = Path.cwd()

        repo_root = core.get_meta_root()

        result = core.inject_zentao_mcp_config(
            target_dir=target_dir,
            zentao_user=zentao_user,
            zentao_password=zentao_password,
            zentao_base_url=zentao_base_url,
            fuly_harness_root=str(repo_root),
        )

        return {
            "success": True,
            "target_dir": str(target_dir),
            **result,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
