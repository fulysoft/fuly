"""
MCP 配置检查器

提供 .mcp.json 读取和配置检查功能。
当环境变量缺少凭证时，尝试从项目 .mcp.json 读取；
如果 .mcp.json 也不存在或缺少配置，返回结构化错误信息，
指引 Claude Code 强制询问用户配置。
"""

import json
import os
from pathlib import Path
from typing import Optional


def get_project_dir() -> Optional[Path]:
    """
    获取当前项目目录。

    优先使用 MTS_PROJECT_DIR 环境变量，否则使用当前工作目录。
    """
    project_dir = os.environ.get("MTS_PROJECT_DIR")
    if project_dir:
        return Path(project_dir)
    return Path.cwd()


def read_mcp_json() -> Optional[dict]:
    """
    读取当前项目的 .mcp.json 文件。

    返回 None 表示文件不存在或读取失败。
    """
    project_dir = get_project_dir()
    if not project_dir:
        return None

    mcp_json_path = project_dir / ".mcp.json"
    if not mcp_json_path.exists():
        return None

    try:
        with open(mcp_json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def get_mcp_env(key: str, default: str = "") -> str:
    """
    从环境变量或 .mcp.json 获取配置值。

    查找顺序：
    1. 环境变量
    2. .mcp.json 中 fuly-harness MCP Server 的 env 字段

    Args:
        key: 环境变量名
        default: 默认值

    Returns:
        配置值，未找到时返回 default
    """
    value = os.environ.get(key, "")
    if value:
        return value

    mcp_config = read_mcp_json()
    if mcp_config:
        env = (
            mcp_config.get("mcpServers", {})
            .get("fuly-harness", {})
            .get("env", {})
        )
        value = env.get(key, "")
        if value:
            return value

    return default


def check_mcp_config_status(required_keys: list[str]) -> dict:
    """
    检查必要配置是否存在（环境变量或 .mcp.json）。

    Args:
        required_keys: 必须配置的环境变量名列表

    Returns:
        {
            "has_config": bool,       # 是否全部配置
            "missing_keys": [...],    # 缺失的变量名
            "mcp_json_exists": bool,  # .mcp.json 是否存在
            "source": "env"/"mcp_json"/"none"  # 配置来源
        }
    """
    # 1. 先检查环境变量
    env_values = {key: os.environ.get(key, "") for key in required_keys}
    all_from_env = all(env_values.values())

    if all_from_env:
        return {
            "has_config": True,
            "missing_keys": [],
            "mcp_json_exists": (get_project_dir() / ".mcp.json").exists(),
            "source": "env",
        }

    # 2. 检查 .mcp.json
    mcp_config = read_mcp_json()
    if mcp_config:
        env = (
            mcp_config.get("mcpServers", {})
            .get("fuly-harness", {})
            .get("env", {})
        )

        # 补充环境变量中缺失的值
        merged = {}
        for key in required_keys:
            merged[key] = env_values.get(key, "") or env.get(key, "")

        all_merged = all(merged.values())
        if all_merged:
            return {
                "has_config": True,
                "missing_keys": [],
                "mcp_json_exists": True,
                "source": "mcp_json",
            }

        # 有部分缺失
        missing = [k for k in required_keys if not merged.get(k)]
        return {
            "has_config": False,
            "missing_keys": missing,
            "mcp_json_exists": True,
            "source": "none",
        }

    # .mcp.json 不存在
    missing = [k for k in required_keys if not env_values.get(k)]
    return {
        "has_config": False,
        "missing_keys": missing,
        "mcp_json_exists": False,
        "source": "none",
    }


# ── 禅道配置检查 ───────────────────────────────────────────────────

_ZENTAO_KEYS = ["ZENTAO_BASE_URL", "ZENTAO_USER", "ZENTAO_PASSWORD"]


def check_zentao_config() -> dict:
    """检查禅道配置状态。"""
    return check_mcp_config_status(_ZENTAO_KEYS)


def build_zentao_config_prompt() -> str:
    """构建禅道配置引导提示，用于 MCP 工具返回给 Claude Code 的错误消息。"""
    status = check_zentao_config()

    if status["has_config"]:
        return ""

    missing = status["missing_keys"]
    missing_desc = []
    if "ZENTAO_USER" in missing:
        missing_desc.append("ZENTAO_USER（禅道账号）")
    if "ZENTAO_PASSWORD" in missing:
        missing_desc.append("ZENTAO_PASSWORD（禅道密码）")
    if "ZENTAO_BASE_URL" in missing:
        missing_desc.append("ZENTAO_BASE_URL（禅道地址，默认 http://zentao.dtsimple.pro/zentao）")

    if status["mcp_json_exists"]:
        header = (
            "⚠️ 禅道 MCP 凭证未配置。\n"
            ".mcp.json 文件存在，但缺少禅道相关配置。\n\n"
            "请向用户询问禅道凭证后，调用 inject_zentao_mcp 工具写入配置：\n"
        )
    else:
        header = (
            "⚠️ 禅道 MCP 凭证未配置，且 .mcp.json 文件不存在。\n\n"
            "请先执行以下步骤之一：\n"
            "1. 运行 `/init-harness` 完成完整初始化（推荐）\n"
            "2. 或向用户询问禅道凭证后，调用 inject_zentao_mcp 工具手动配置\n\n"
            "请向用户询问以下信息：\n"
        )

    fields = "\n".join(f"  • {d}" for d in missing_desc)
    return header + fields


# ── GitLab 配置检查 ────────────────────────────────────────────────

_GITLAB_KEYS = ["GITLAB_BASE_URL", "GITLAB_TOKEN"]


def check_gitlab_config() -> dict:
    """检查 GitLab 配置状态。"""
    return check_mcp_config_status(_GITLAB_KEYS)


def build_gitlab_config_prompt() -> str:
    """构建 GitLab 配置引导提示。"""
    status = check_gitlab_config()

    if status["has_config"]:
        return ""

    missing = status["missing_keys"]
    missing_desc = []
    if "GITLAB_TOKEN" in missing:
        missing_desc.append("GITLAB_TOKEN（GitLab Private Access Token）")
    if "GITLAB_BASE_URL" in missing:
        missing_desc.append("GITLAB_BASE_URL（GitLab 地址，默认 http://git.dtsimple.pro）")

    if status["mcp_json_exists"]:
        header = (
            "⚠️ GitLab MCP 凭证未配置。\n"
            ".mcp.json 文件存在，但缺少 GitLab 相关配置。\n\n"
            "请向用户询问 GitLab 凭证后，调用 inject_gitlab_mcp 工具写入配置：\n"
        )
    else:
        header = (
            "⚠️ GitLab MCP 凭证未配置，且 .mcp.json 文件不存在。\n\n"
            "请先执行以下步骤之一：\n"
            "1. 运行 `/init-harness` 完成完整初始化（推荐）\n"
            "2. 或向用户询问 GitLab 凭证后，调用 inject_gitlab_mcp 工具手动配置\n\n"
            "请向用户询问以下信息：\n"
        )

    fields = "\n".join(f"  • {d}" for d in missing_desc)
    return header + fields


# ── 知识库配置检查 ─────────────────────────────────────────────────

_KNOWLEDGE_KEYS = ["KNOWLEDGE_REPO_URL", "KNOWLEDGE_USER", "KNOWLEDGE_PASSWORD"]


def check_knowledge_config() -> dict:
    """检查知识库配置状态。"""
    return check_mcp_config_status(_KNOWLEDGE_KEYS)


def build_knowledge_config_prompt() -> str:
    """构建知识库配置引导提示。"""
    status = check_knowledge_config()

    if status["has_config"]:
        return ""

    missing = status["missing_keys"]
    missing_desc = []
    if "KNOWLEDGE_USER" in missing:
        missing_desc.append("KNOWLEDGE_USER（Git 账号）")
    if "KNOWLEDGE_PASSWORD" in missing:
        missing_desc.append("KNOWLEDGE_PASSWORD（Git 密码）")
    if "KNOWLEDGE_REPO_URL" in missing:
        missing_desc.append(
            "KNOWLEDGE_REPO_URL（仓库地址，默认 "
            "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git）"
        )

    if status["mcp_json_exists"]:
        header = (
            "⚠️ 知识库 MCP 凭证未配置。\n"
            ".mcp.json 文件存在，但缺少知识库相关配置。\n\n"
            "请向用户询问知识库凭证后，调用 inject_knowledge_mcp 工具写入配置：\n"
        )
    else:
        header = (
            "⚠️ 知识库 MCP 凭证未配置，且 .mcp.json 文件不存在。\n\n"
            "请先执行以下步骤之一：\n"
            "1. 运行 `/init-harness` 完成完整初始化（推荐）\n"
            "2. 或向用户询问知识库凭证后，调用 inject_knowledge_mcp 工具手动配置\n\n"
            "请向用户询问以下信息：\n"
        )

    fields = "\n".join(f"  • {d}" for d in missing_desc)
    return header + fields


# ── 低代码平台配置检查 ─────────────────────────────────────────────

def check_lowcode_config() -> dict:
    """
    检查低代码平台配置状态。

    低代码平台需要 MTS_AUTH_TOKEN，或 MTS_USERNAME + MTS_PASSWORD。
    """
    # Token 直接配置
    token = os.environ.get("MTS_AUTH_TOKEN", "")
    if token:
        return {
            "has_config": True,
            "missing_keys": [],
            "mcp_json_exists": (get_project_dir() / ".mcp.json").exists(),
            "source": "env",
        }

    # 账号密码配置（环境变量）
    env_user = os.environ.get("MTS_USERNAME", "")
    env_pass = os.environ.get("MTS_PASSWORD", "")
    if env_user and env_pass:
        return {
            "has_config": True,
            "missing_keys": [],
            "mcp_json_exists": (get_project_dir() / ".mcp.json").exists(),
            "source": "env",
        }

    # 检查 .mcp.json
    mcp_config = read_mcp_json()
    if mcp_config:
        env = (
            mcp_config.get("mcpServers", {})
            .get("fuly-harness", {})
            .get("env", {})
        )
        mcp_token = env.get("MTS_AUTH_TOKEN", "")
        mcp_user = env.get("MTS_USERNAME", "")
        mcp_pass = env.get("MTS_PASSWORD", "")

        if mcp_token or (mcp_user and mcp_pass):
            return {
                "has_config": True,
                "missing_keys": [],
                "mcp_json_exists": True,
                "source": "mcp_json",
            }

        return {
            "has_config": False,
            "missing_keys": ["MTS_AUTH_TOKEN 或 MTS_USERNAME+MTS_PASSWORD"],
            "mcp_json_exists": True,
            "source": "none",
        }

    return {
        "has_config": False,
        "missing_keys": ["MTS_AUTH_TOKEN 或 MTS_USERNAME+MTS_PASSWORD"],
        "mcp_json_exists": False,
        "source": "none",
    }


def build_lowcode_config_prompt() -> str:
    """构建低代码平台配置引导提示。"""
    status = check_lowcode_config()

    if status["has_config"]:
        return ""

    if status["mcp_json_exists"]:
        return (
            "⚠️ 低代码平台凭证未配置。\n"
            ".mcp.json 文件存在，但缺少低代码平台相关配置。\n\n"
            "请向用户询问低代码平台账号密码后，调用 lowcode_login 工具登录并写入配置：\n"
            "  • 低代码平台账号\n"
            "  • 低代码平台密码"
        )
    else:
        return (
            "⚠️ 低代码平台凭证未配置，且 .mcp.json 文件不存在。\n\n"
            "请先执行以下步骤之一：\n"
            "1. 运行 `/init-harness` 完成完整初始化（推荐）\n"
            "2. 或向用户询问低代码平台账号密码后，调用 lowcode_login 工具手动配置\n\n"
            "请向用户询问以下信息：\n"
            "  • 低代码平台账号\n"
            "  • 低代码平台密码"
        )
