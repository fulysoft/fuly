"""
fuly-harness 核心逻辑模块

提供岗位管理、工作流注入等核心功能，供 CLI 和 MCP 服务器共享。
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Optional

# ── 常量 ─────────────────────────────────────────────────────
REPO_SSH_URL = "git@git.dtsimple.pro:ai-project/fuly-harness.git"
CACHE_DIR = Path.home() / ".fuly-harness"
REQUIRED_FILES = ["meta.json", "system-prompt.md", "settings.json"]

WORKFLOW_MARKER_START = "<!-- fuly-harness:workflow -->"
WORKFLOW_MARKER_END = "<!-- /fuly-harness:workflow -->"


# ── 工具函数 ───────────────────────────────────────────────────

def run_cmd(cmd: list[str], cwd: Optional[Path] = None) -> tuple[bool, str, str]:
    """执行命令并返回 (success, stdout, stderr)"""
    # 关键：必须重定向 stdin，防止子进程在 MCP stdio 环境下继承管道 stdin，
    # 否则子进程等待输入时会与 MCP 服务器的 stdin 读取器竞争，导致死锁。
    try:
        result = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=60,
            stdin=subprocess.DEVNULL,
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "命令执行超时"
    except Exception as e:
        return False, "", str(e)


# ── 仓库定位 ───────────────────────────────────────────────────

def get_meta_root() -> Path:
    """
    定位 fuly-harness 仓库根目录。

    查找顺序：
    1. 通过环境变量 FULY_HARNESS_ROOT
    2. 当前目录
    3. 缓存目录 ~/.fuly-harness
    """
    # 1. 环境变量
    env_root = os.environ.get("FULY_HARNESS_ROOT")
    if env_root:
        root = Path(env_root)
        if _is_valid_repo(root):
            return root

    # 2. 当前目录
    cwd = Path.cwd()
    if _is_valid_repo(cwd):
        return cwd

    # 3. 缓存目录
    if _is_valid_repo(CACHE_DIR):
        return CACHE_DIR

    raise RuntimeError(
        f"未找到 fuly-harness 仓库。\n"
        f"请设置环境变量 FULY_HARNESS_ROOT 指向仓库目录，"
        f"或在 fuly-harness 仓库目录中执行命令。"
    )


def _is_valid_repo(path: Path) -> bool:
    """检查目录是否为有效的 fuly-harness 仓库"""
    if not path.exists():
        return False
    # 至少有一个岗位目录包含 meta.json
    for role_dir in path.iterdir():
        if role_dir.is_dir() and (role_dir / "meta.json").exists():
            return True
    return False


# ── 岗位管理 ───────────────────────────────────────────────────

def list_roles(repo_root: Path) -> list[dict]:
    """列出所有可用岗位"""
    roles = []
    for d in sorted(repo_root.iterdir()):
        meta_path = d / "meta.json"
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                roles.append(json.load(f))
    return roles


def get_role_info(repo_root: Path, role: str) -> dict:
    """
    获取岗位详细信息。

    返回:
        {
            "meta": {...},              # meta.json 内容
            "has_workflow": bool,       # 是否有 init-workflow
            "workflow_files": [...],    # 工作流文件列表
            "template_files": [...]     # 模板文件列表
        }
    """
    role_dir = repo_root / role
    if not role_dir.exists():
        raise ValueError(f"未找到岗位目录: {role}")

    meta_path = role_dir / "meta.json"
    if not meta_path.exists():
        raise ValueError(f"岗位 {role} 缺少 meta.json")

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    # 检查工作流
    workflow_dir = role_dir / "init-workflow"
    has_workflow = workflow_dir.exists()

    workflow_files = []
    template_files = []

    if has_workflow:
        # 列出工作流阶段文件
        for f in sorted(workflow_dir.iterdir()):
            if f.is_file() and f.suffix == ".md" and f.name != "master.md":
                workflow_files.append({
                    "name": f.name,
                    "path": str(f).replace("\\", "/"),
                    "title": _extract_title(f)
                })

        # 列出模板文件
        templates_dir = workflow_dir / "templates"
        if templates_dir.exists():
            for f in sorted(templates_dir.iterdir()):
                if f.is_file() and f.suffix == ".md":
                    template_files.append({
                        "name": f.name,
                        "path": str(f).replace("\\", "/"),
                        "title": _extract_title(f)
                    })

    return {
        "meta": meta,
        "has_workflow": has_workflow,
        "workflow_files": workflow_files,
        "template_files": template_files
    }


def validate_role(repo_root: Path, role: str) -> dict:
    """校验角色目录，返回 meta 字典"""
    role_dir = repo_root / role
    if not role_dir.exists():
        raise ValueError(f"未找到岗位目录: {role}")

    missing = [f for f in REQUIRED_FILES if not (role_dir / f).exists()]
    if missing:
        raise ValueError(f"岗位 {role} 缺少必要文件: {', '.join(missing)}")

    with open(role_dir / "meta.json", "r", encoding="utf-8") as f:
        return json.load(f)


def _extract_title(filepath: Path) -> str:
    """从 Markdown 文件提取标题（第一个 # 开头的行）"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("# "):
                    return line[2:].strip()
    except Exception:
        pass
    return filepath.stem


# ── 工作流管理 ───────────────────────────────────────────────────

def get_workflow_phases(repo_root: Path, role: str) -> list[dict]:
    """
    获取工作流阶段信息。

    返回:
        [
            {
                "phase": "phase1-confirm",
                "title": "Phase 1: 项目确认",
                "file": "/path/to/phase1-confirm.md"
            },
            ...
        ]
    """
    workflow_dir = repo_root / role / "init-workflow"
    if not workflow_dir.exists():
        raise ValueError(f"岗位 {role} 未定义初始化工作流")

    master_path = workflow_dir / "master.md"
    if not master_path.exists():
        raise ValueError(f"缺少工作流入口文件: {master_path}")

    phases = []

    # 读取 master.md 提取阶段信息
    content = master_path.read_text(encoding="utf-8")

    # 查找所有 Phase 定义
    for line in content.split("\n"):
        if line.startswith("## Phase"):
            # 提取阶段标题
            title = line[3:].strip()
            phases.append({
                "title": title,
                "master_file": str(master_path).replace("\\", "/")
            })

    # 补充阶段文件信息
    phase_files = {}
    for f in sorted(workflow_dir.iterdir()):
        if f.is_file() and f.suffix == ".md" and f.name.startswith("phase"):
            phase_num = f.name.split("-")[0].replace("phase", "")
            phase_files[phase_num] = {
                "name": f.name,
                "file": str(f).replace("\\", "/"),
                "title": _extract_title(f)
            }

    # 合并信息
    for i, phase in enumerate(phases, 1):
        if str(i) in phase_files:
            phase.update(phase_files[str(i)])

    return phases


def read_workflow_file(repo_root: Path, role: str, filename: str) -> str:
    """
    读取工作流文件内容。

    支持的文件:
    - master.md
    - phase1-confirm.md, phase2-scan.md, phase3-generate.md
    - templates/01-project-info.md 等
    """
    workflow_dir = repo_root / role / "init-workflow"
    if not workflow_dir.exists():
        raise ValueError(f"岗位 {role} 未定义初始化工作流")

    # 安全检查：防止路径遍历
    if ".." in filename or filename.startswith("/"):
        raise ValueError(f"无效的文件名: {filename}")

    # 尝试在 workflow_dir 和 templates 子目录中查找
    for search_dir in [workflow_dir, workflow_dir / "templates"]:
        filepath = search_dir / filename
        if filepath.exists():
            return filepath.read_text(encoding="utf-8")

    raise ValueError(f"文件不存在: {filename}")


# ── 工作流注入 ───────────────────────────────────────────────────

def inject_workflow_config(
    repo_root: Path,
    role: str,
    target_dir: Path,
    role_name: str = "后端工程师"
) -> dict:
    """
    注入工作流配置到目标项目。

    返回:
        {
            "success": bool,
            "files_written": [...],
            "master_path": "...",
            "warnings": [...]
        }
    """
    result = {
        "success": False,
        "files_written": [],
        "master_path": "",
        "warnings": []
    }

    # 验证目标目录
    if not target_dir.exists():
        raise ValueError(f"目标目录不存在: {target_dir}")

    if not (target_dir / ".git").exists():
        result["warnings"].append("目标目录不是 Git 仓库，建议先执行 git init")

    # 检查工作流定义
    workflow_dir = repo_root / role / "init-workflow"
    if not workflow_dir.exists():
        raise ValueError(f"岗位 {role} 未定义初始化工作流（缺少 init-workflow/ 目录）")

    master_path = workflow_dir / "master.md"
    if not master_path.exists():
        raise ValueError(f"缺少工作流入口文件: {master_path}")

    result["master_path"] = str(master_path).replace("\\", "/")

    # 创建 .claude 目录
    claude_dir = target_dir / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)

    # 写入 CLAUDE.md
    claude_md = target_dir / "CLAUDE.md"

    workflow_block = f"""{WORKFLOW_MARKER_START}
# Harness 初始化工作流

当前项目正在进行{role_name} Harness 初始化。
请查找 fuly-harness 仓库（`~/.fuly-harness` 或环境变量 `FULY_HARNESS_ROOT`），
读取 `{role}/init-workflow/master.md` 并按阶段执行初始化。
{WORKFLOW_MARKER_END}
"""

    if claude_md.exists():
        existing = claude_md.read_text(encoding="utf-8")
        if WORKFLOW_MARKER_START in existing:
            # 替换已有 block
            start_idx = existing.index(WORKFLOW_MARKER_START)
            end_idx = existing.index(WORKFLOW_MARKER_END, start_idx) + len(WORKFLOW_MARKER_END)
            # 消费掉闭合标记后紧跟的一个换行，避免与 workflow_block 末尾的换行叠加产生多余空行
            if end_idx < len(existing) and existing[end_idx] == "\n":
                end_idx += 1
            new_content = existing[:start_idx] + workflow_block + existing[end_idx:]
        else:
            sep = "\n\n" if existing and not existing.endswith("\n\n") else ""
            new_content = existing + sep + workflow_block
    else:
        new_content = workflow_block

    claude_md.write_text(new_content, encoding="utf-8")
    result["files_written"].append("CLAUDE.md")

    # 写入自定义命令
    commands_dir = claude_dir / "commands"
    commands_dir.mkdir(exist_ok=True)

    # /init-harness: 前置通用 → 岗位 init-phase → 岗位 update-phase → 后置通用
    init_cmd = commands_dir / "init-harness.md"
    init_cmd.write_text(
        f"请查找 fuly-harness 仓库（`~/.fuly-harness` 或环境变量 `FULY_HARNESS_ROOT`），"
        f"读取 `{role}/init-workflow/master.md` 中定义的流程，"
        f"为当前项目执行{role_name} Harness 完整初始化。\n"
        f"执行顺序：前置通用 phase → 岗位 init-phase → 岗位 update-phase → 后置通用 phase\n"
        f"从通用 Phase 1 开始，逐步执行。\n",
        encoding="utf-8",
    )
    result["files_written"].append(".claude/commands/init-harness.md")

    # /update-harness: 前置 P0（.mcp.json 检查）→ 前置通用 → 岗位 update-phase → 后置通用
    update_cmd = commands_dir / "update-harness.md"
    update_cmd.write_text(
        f"请查找 fuly-harness 仓库（`~/.fuly-harness` 或环境变量 `FULY_HARNESS_ROOT`），"
        f"读取 `{role}/master.md` 中定义的流程，"
        f"为当前项目执行{role_name} Harness 增量更新。\n"
        f"执行顺序：前置 P0（.mcp.json 检查）→ 前置通用 phase → 岗位 update-phase → 后置通用 phase\n"
        f"前置 P0：校验 .mcp.json 是否存在且包含 fuly-harness MCP Server 配置，缺失则自动创建。\n"
        f"跳过岗位 init-phase（项目扫描和模板生成），只更新 workflow/ 和 templates/。\n",
        encoding="utf-8",
    )
    result["files_written"].append(".claude/commands/update-harness.md")

    # 确保 settings.local.json 在 .gitignore 中（防止凭证泄漏）
    _ensure_gitignore_entry(target_dir, ".claude/settings.local.json")

    result["success"] = True
    return result


def _ensure_gitignore_entry(project_dir: Path, entry: str) -> None:
    """
    确保 .gitignore 中包含指定条目（已有则跳过）。

    entry 为完整相对路径，如 ".mcp.json" 或 ".claude/settings.local.json"。
    """
    gitignore = project_dir / ".gitignore"

    if gitignore.exists():
        content = gitignore.read_text(encoding="utf-8")
        if entry in content:
            return
        sep = "\n" if not content.endswith("\n") else ""
        gitignore.write_text(content + sep + entry + "\n", encoding="utf-8")
    else:
        gitignore.write_text(
            f"# Claude Code\n{entry}\n",
            encoding="utf-8",
        )


def _inject_mcp_env_vars(
    target_dir: Path,
    env_vars: dict,
    skip_key: str,
    credential_name: str,
    fuly_harness_root: Optional[str] = None,
) -> dict:
    """
    把环境变量写入项目根目录 .mcp.json 的 fuly-harness MCP Server。

    幂等行为：
    - 如 .mcp.json 不存在，创建并写入完整 MCP Server 配置
    - 如已存在，合并 env 字段（不覆盖其他环境变量）
    - 如 skip_key 已存在于 env 中，跳过（不覆盖已有凭证）

    Args:
        target_dir: 目标项目目录
        env_vars: 要写入的环境变量字典
        skip_key: 用于幂等检查的环境变量名（如 "KNOWLEDGE_USER"）
        credential_name: 凭证名称（用于返回消息，如 "知识库"）
        fuly_harness_root: fuly-harness 仓库路径

    Returns:
        {"success": True, "action": "created"/"updated"/"skipped", "file_path": "...", "message": "..."}
    """
    import json

    mcp_json_path = target_dir / ".mcp.json"

    # 确定 fuly-harness 仓库路径
    if not fuly_harness_root:
        try:
            fuly_harness_root = str(get_meta_root())
        except RuntimeError:
            fuly_harness_root = "<请设置 FULY_HARNESS_ROOT 环境变量>"

    # 读取或初始化 .mcp.json
    if mcp_json_path.exists():
        with open(mcp_json_path, "r", encoding="utf-8") as f:
            mcp_config = json.load(f)
        action = "updated"
    else:
        mcp_config = {}
        action = "created"

    if "mcpServers" not in mcp_config:
        mcp_config["mcpServers"] = {}

    # 幂等检查
    existing_harness = mcp_config["mcpServers"].get("fuly-harness", {})
    existing_env = existing_harness.get("env", {})
    if skip_key in existing_env:
        return {
            "success": True,
            "action": "skipped",
            "file_path": str(mcp_json_path),
            "message": f"{credential_name}凭证已配置，跳过覆盖。如需更新，请手动编辑 .mcp.json",
        }

    # 确保 fuly-harness MCP Server 基础配置存在
    if "fuly-harness" not in mcp_config["mcpServers"]:
        mcp_config["mcpServers"]["fuly-harness"] = {
            "command": "python",
            "args": ["-m", "mcp_server"],
            "cwd": fuly_harness_root,
            "env": {},
        }

    # 合并环境变量
    if "env" not in mcp_config["mcpServers"]["fuly-harness"]:
        mcp_config["mcpServers"]["fuly-harness"]["env"] = {}
    mcp_config["mcpServers"]["fuly-harness"]["env"].update(env_vars)

    # 确保 FULY_HARNESS_ROOT 也在 env 中
    if "FULY_HARNESS_ROOT" not in mcp_config["mcpServers"]["fuly-harness"]["env"]:
        mcp_config["mcpServers"]["fuly-harness"]["env"]["FULY_HARNESS_ROOT"] = fuly_harness_root

    with open(mcp_json_path, "w", encoding="utf-8") as f:
        json.dump(mcp_config, f, indent=2, ensure_ascii=False)

    # 确保 .mcp.json 在 .gitignore 中（防止凭证泄漏）
    _ensure_gitignore_entry(target_dir, ".mcp.json")

    return {
        "success": True,
        "action": action,
        "file_path": str(mcp_json_path),
        "message": f"{credential_name}凭证已{('创建' if action == 'created' else '更新')}到 {mcp_json_path}",
    }


# ── 禅道 MCP 配置注入 ───────────────────────────────────────────

def inject_zentao_mcp_config(
    target_dir: Path,
    zentao_user: str,
    zentao_password: str,
    zentao_base_url: str = "http://zentao.dtsimple.pro/zentao",
    fuly_harness_root: Optional[str] = None,
) -> dict:
    """
    注入禅道凭证到项目 .mcp.json。

    将禅道凭证写入 fuly-harness MCP Server 的 env 字段，
    使其能通过同一 MCP Server 访问禅道数据。
    """
    return _inject_mcp_env_vars(
        target_dir=target_dir,
        env_vars={
            "ZENTAO_BASE_URL": zentao_base_url,
            "ZENTAO_USER": zentao_user,
            "ZENTAO_PASSWORD": zentao_password,
        },
        skip_key="ZENTAO_USER",
        credential_name="禅道",
        fuly_harness_root=fuly_harness_root,
    )


# ── 知识库 MCP 配置注入 ─────────────────────────────────────────

DEFAULT_KNOWLEDGE_REPO_URL = "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git"


def inject_knowledge_mcp_config(
    target_dir: Path,
    knowledge_user: str,
    knowledge_password: str,
    knowledge_repo_url: str = DEFAULT_KNOWLEDGE_REPO_URL,
    fuly_harness_root: Optional[str] = None,
) -> dict:
    """注入知识库凭证到项目 .mcp.json。"""
    return _inject_mcp_env_vars(
        target_dir=target_dir,
        env_vars={
            "KNOWLEDGE_REPO_URL": knowledge_repo_url,
            "KNOWLEDGE_USER": knowledge_user,
            "KNOWLEDGE_PASSWORD": knowledge_password,
        },
        skip_key="KNOWLEDGE_USER",
        credential_name="知识库",
        fuly_harness_root=fuly_harness_root,
    )


# ── GitLab MCP 配置注入 ─────────────────────────────────────────

DEFAULT_GITLAB_BASE_URL = "http://git.dtsimple.pro"


def inject_gitlab_mcp_config(
    target_dir: Path,
    gitlab_token: str,
    gitlab_base_url: str = DEFAULT_GITLAB_BASE_URL,
    fuly_harness_root: Optional[str] = None,
) -> dict:
    """注入 GitLab 凭证到项目 .mcp.json。"""
    return _inject_mcp_env_vars(
        target_dir=target_dir,
        env_vars={
            "GITLAB_BASE_URL": gitlab_base_url,
            "GITLAB_TOKEN": gitlab_token,
        },
        skip_key="GITLAB_TOKEN",
        credential_name="GitLab",
        fuly_harness_root=fuly_harness_root,
    )


# ── 低代码平台 MCP 配置注入 ─────────────────────────────────

DEFAULT_LOWCODE_BASE_URL = "http://dev.fj.dtsimple.pro:90/api"


def inject_lowcode_mcp_config(
    target_dir: Path,
    lowcode_user: str,
    lowcode_password: str,
    lowcode_base_url: str = DEFAULT_LOWCODE_BASE_URL,
    fuly_harness_root: Optional[str] = None,
) -> dict:
    """
    通过账号密码登录低代码平台获取 Token，注入到项目 .mcp.json。

    流程：
    1. 调用登录接口获取登录 Token
    2. 调用 user-aggregate-info 接口获取 tenantId=1 的通用 Token
    3. 将通用 Token 和 API 基地址写入 .mcp.json
    """
    from .lowcode import api as lowcode_api

    # 临时设置 base_url 供登录使用
    import os
    original_url = os.environ.get("MTS_API_BASE_URL")
    os.environ["MTS_API_BASE_URL"] = lowcode_base_url

    try:
        # 登录获取 Token（内部会调用 user-aggregate-info 获取 tenantId=1 的通用 Token）
        login_data = lowcode_api.login(lowcode_user, lowcode_password)
        token = login_data.get("token", "")

        if not token:
            return {
                "success": False,
                "action": "failed",
                "file_path": "",
                "message": "登录成功但未返回 Token",
            }

        # 注入 Token 到 .mcp.json
        return _inject_mcp_env_vars(
            target_dir=target_dir,
            env_vars={
                "MTS_API_BASE_URL": lowcode_base_url,
                "MTS_AUTH_TOKEN": token,
            },
            skip_key="MTS_AUTH_TOKEN",
            credential_name="低代码平台",
            fuly_harness_root=fuly_harness_root,
        )
    finally:
        # 恢复环境变量
        if original_url:
            os.environ["MTS_API_BASE_URL"] = original_url
        else:
            os.environ.pop("MTS_API_BASE_URL", None)


# ── 模板更新 ───────────────────────────────────────────────────

def update_templates() -> dict:
    """
    更新本地模板缓存。

    返回:
        {
            "success": bool,
            "message": str,
            "cache_dir": str
        }
    """
    if not CACHE_DIR.exists():
        raise RuntimeError("本地尚无缓存，请先克隆 fuly-harness 仓库")

    ok, _, stderr = run_cmd(["git", "pull", "--ff-only"], cwd=CACHE_DIR)
    if ok:
        return {
            "success": True,
            "message": "模板已更新到最新版本",
            "cache_dir": str(CACHE_DIR)
        }
    else:
        return {
            "success": False,
            "message": f"更新失败: {stderr}",
            "cache_dir": str(CACHE_DIR)
        }
