"""
知识库 Git 仓库管理

封装本地知识库仓库的 clone / pull / push 操作，以及文档 frontmatter 解析。

环境变量：
  KNOWLEDGE_REPO_URL   — Git 仓库地址
  KNOWLEDGE_USER       — Git 账号
  KNOWLEDGE_PASSWORD   — Git 密码
  KNOWLEDGE_LOCAL_PATH — 本地缓存路径（默认 ~/.fuly-knowledge）
"""

import os
import subprocess
from pathlib import Path
from typing import Optional
from urllib.parse import quote

import yaml


# ── 异常定义 ─────────────────────────────────────────────────────

class KnowledgeError(Exception):
    """知识库错误基类"""
    pass


class ConfigError(KnowledgeError):
    """配置缺失或无效"""
    pass


class RepoError(KnowledgeError):
    """Git 仓库操作失败"""
    pass


# ── 默认值 ───────────────────────────────────────────────────────

DEFAULT_REPO_URL = "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git"
DEFAULT_LOCAL_PATH = Path.home() / ".fuly-knowledge"


# ── 配置读取 ─────────────────────────────────────────────────────

def get_config(require_auth: bool = False) -> dict:
    """
    从环境变量或 .mcp.json 读取知识库配置。

    查找顺序：
    1. 环境变量（KNOWLEDGE_REPO_URL, KNOWLEDGE_USER, KNOWLEDGE_PASSWORD）
    2. 项目 .mcp.json 中 fuly-harness MCP Server 的 env 字段

    Args:
        require_auth: 是否要求提供账号密码（push 操作时需要）

    Returns:
        {
            "repo_url": "...",
            "user": "...",      # require_auth=True 时必然存在
            "password": "...",  # require_auth=True 时必然存在
            "local_path": Path("...")
        }
    """
    from .. import config_checker

    repo_url = config_checker.get_mcp_env("KNOWLEDGE_REPO_URL", "").strip()
    user = config_checker.get_mcp_env("KNOWLEDGE_USER", "").strip()
    password = config_checker.get_mcp_env("KNOWLEDGE_PASSWORD", "").strip()
    local_path_str = config_checker.get_mcp_env("KNOWLEDGE_LOCAL_PATH", "").strip()

    if not repo_url:
        repo_url = DEFAULT_REPO_URL

    local_path = Path(local_path_str) if local_path_str else DEFAULT_LOCAL_PATH

    if require_auth:
        if not user or not password:
            # 配置缺失 — 返回结构化引导信息，让 Claude Code 强制询问用户
            prompt = config_checker.build_knowledge_config_prompt()
            raise ConfigError(prompt)

    return {
        "repo_url": repo_url,
        "user": user,
        "password": password,
        "local_path": local_path,
    }


# ── Git 操作 ─────────────────────────────────────────────────────

def _auth_url(config: dict) -> str:
    """
    生成带认证信息的仓库 URL（用于 clone / push）。

    将 http://git.example.com/repo.git
    转为 http://user:pass@git.example.com/repo.git
    """
    url = config["repo_url"]
    user = quote(config["user"], safe="")
    password = quote(config["password"], safe="")
    return url.replace("http://", f"http://{user}:{password}@")


def _ensure_credentials(config: dict, cwd: Path) -> None:
    """
    在本地仓库中配置 git credential helper，持久化存储知识库账号密码。

    配置后，该仓库的 git pull / push 等操作自动使用存储的凭证，
    无需在 URL 中嵌入密码，用户手动进入仓库操作也无需重复输入凭证。
    """
    if not config.get("user") or not config.get("password"):
        return

    # 1. 配置仓库级 credential helper（文件存储在 .git/ 下，不会被 push）
    _run_git(["config", "credential.helper", "store --file=.git/credentials"], cwd=cwd)

    # 2. 从仓库 URL 提取 protocol 和 host
    url = config["repo_url"]
    if url.startswith("http://"):
        protocol = "http"
        host = url[7:].split("/")[0]
    elif url.startswith("https://"):
        protocol = "https"
        host = url[8:].split("/")[0]
    else:
        return

    # 3. 直接写入凭证文件（git credential-store 格式，跳过 git credential approve 的 stdin 管道）
    credentials_file = cwd / ".git" / "credentials"
    credential_line = f"{protocol}://{config['user']}:{config['password']}@{host}\n"
    credentials_file.write_text(credential_line, encoding="utf-8")


def _run_git(args: list[str], cwd: Path, timeout: int = 120) -> str:
    """执行 git 命令，返回 stdout。失败时抛出 RepoError。"""
    # 关键：必须阻止 git 从 stdin 读取。
    # MCP 服务器通过 stdio 管道与 Claude Code 通信，如果子进程继承 stdin，
    # git 在需要交互输入（凭证、SSL 确认等）时会与 MCP 的 stdin 读取器竞争，
    # 导致进程无限期挂起。同时设置 GIT_TERMINAL_PROMPT=0 彻底禁用交互提示。
    import sys

    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = ""  # 禁用 askpass，避免隐式弹窗
    # Windows 下防止 git 启动 conhost 控制台窗口
    kwargs: dict = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW

    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            env=env,
            **kwargs,
        )
        if result.returncode != 0:
            raise RepoError(f"git {' '.join(args)} 失败：{result.stderr.strip()}")
        return result.stdout
    except subprocess.TimeoutExpired:
        raise RepoError(f"git {' '.join(args)} 执行超时（{timeout}s）")
    except FileNotFoundError:
        raise RepoError("未找到 git 命令，请确认已安装 Git")


def get_repo_path(auto_init: bool = True) -> Path:
    """
    获取本地知识库仓库路径。

    若仓库不存在且 auto_init=True，自动 clone。
    """
    config = get_config()
    local_path = config["local_path"]

    if not local_path.exists():
        if not auto_init:
            raise RepoError(f"知识库本地仓库不存在：{local_path}")
        local_path.parent.mkdir(parents=True, exist_ok=True)
        _run_git(
            ["clone", _auth_url(config), str(local_path)],
            cwd=local_path.parent,
            timeout=300,
        )
        # clone 成功后持久化凭证到仓库级 credential helper
        _ensure_credentials(config, local_path)

    return local_path


def pull_latest() -> dict:
    """
    拉取最新变更。

    使用带认证的 URL 拉取，确保证凭证正确时能正常更新。
    若本地仓库不存在则自动 clone。

    Returns:
        {"up_to_date": True, "output": "..."}
    """
    repo_path = get_repo_path()
    config = get_config()

    # 使用带认证的 URL 拉取（如果配置了凭证）
    if config["user"] and config["password"]:
        auth_url = _auth_url(config)
        output = _run_git(["pull", "--rebase", auth_url, "main"], cwd=repo_path)
    else:
        output = _run_git(["pull", "--rebase"], cwd=repo_path)

    return {
        "up_to_date": "Already up to date" in output or "Already up-to-date" in output,
        "output": output.strip(),
    }


def push_changes(commit_message: str, files: Optional[list[str]] = None) -> dict:
    """
    提交并推送变更。

    Args:
        commit_message: commit 信息
        files: 要 add 的文件列表，None 表示 git add -A

    Returns:
        {"commit_hash": "...", "pushed": True}
    """
    repo_path = get_repo_path()
    config = get_config(require_auth=True)

    # 确保持久化凭证（兼容旧版 clone 的仓库）
    _ensure_credentials(config, repo_path)

    # 配置 git 用户信息（push 需要）
    _run_git(["config", "user.name", config["user"]], cwd=repo_path)
    _run_git(["config", "user.email", f"{config['user']}@fuly.local"], cwd=repo_path)

    # 暂存文件
    if files:
        _run_git(["add"] + files, cwd=repo_path)
    else:
        _run_git(["add", "-A"], cwd=repo_path)

    # 提交
    _run_git(["commit", "-m", commit_message], cwd=repo_path)

    # 推送（使用带认证的 URL）
    _run_git(["push", _auth_url(config), "HEAD:main"], cwd=repo_path)

    # 获取最新 commit hash
    commit_hash = _run_git(["rev-parse", "HEAD"], cwd=repo_path).strip()

    return {
        "commit_hash": commit_hash,
        "pushed": True,
    }


def get_latest_commit() -> dict:
    """
    获取最新一次 commit 信息。

    Returns:
        {"hash": "...", "date": "...", "message": "..."}
    """
    repo_path = get_repo_path(auto_init=False)
    log = _run_git(
        ["log", "-1", "--format=%H|%aI|%s"],
        cwd=repo_path,
    ).strip()
    if not log:
        return {"hash": "", "date": "", "message": ""}
    parts = log.split("|", 2)
    return {
        "hash": parts[0],
        "date": parts[1],
        "message": parts[2],
    }


# ── Frontmatter 解析 ─────────────────────────────────────────────

def parse_frontmatter(content: str) -> dict:
    """
    提取文档头部的 YAML frontmatter。

    文档格式：
        ---
        title: ...
        version: ...
        ---
        （正文）

    返回解析后的字典，无 frontmatter 时返回空字典。
    """
    content = content.lstrip()
    if not content.startswith("---"):
        return {}
    try:
        end = content.index("---", 3)
        yaml_text = content[3:end]
        data = yaml.safe_load(yaml_text)
        return data if isinstance(data, dict) else {}
    except (ValueError, yaml.YAMLError):
        return {}


def build_frontmatter(fields: dict) -> str:
    """
    生成 YAML frontmatter 字符串（含首尾 --- 分隔符）。

    Args:
        fields: 要写入 frontmatter 的字段字典

    Returns:
        格式化的 frontmatter 字符串，以 \n 结尾
    """
    lines = ["---"]
    # 保持字段顺序：title, version, author, created, updated, status, input_docs, 其余
    priority = ["title", "version", "author", "created", "updated", "status", "input_docs"]
    written = set()
    for key in priority:
        if key in fields and fields[key] is not None:
            lines.append(yaml.dump({key: fields[key]}, allow_unicode=True, default_flow_style=False).strip())
            written.add(key)
    for key, value in fields.items():
        if key not in written and value is not None:
            lines.append(yaml.dump({key: value}, allow_unicode=True, default_flow_style=False).strip())
    lines.append("---")
    return "\n".join(lines) + "\n"


# ── 文件命名 ─────────────────────────────────────────────────────

# 不带 role 的文档类型（这类文档用 desc 字段替代 role）
_ROLE_LESS_DOC_TYPES = {"prd"}


def _strip_req_prefix(requirement_id: str) -> str:
    """去掉 requirement_id 中的 'REQ-' 前缀（不区分大小写）。"""
    req_id = requirement_id
    if req_id.upper().startswith("REQ-"):
        req_id = req_id[4:]
    return req_id


def _filename_role(role: str) -> str:
    """
    把系统 role 标识转为文件名中使用的短形式。

    约定：
      - 'back-end-engineer'       → 'back-end'
      - 'front-end-engineer'      → 'front-end'
      - 'quality-assurance-engineer' → 'quality-assurance'
      - 其他（如 'product-manager'）保持不变
    """
    if role.lower().endswith("-engineer"):
        return role[: -len("-engineer")]
    return role


def _split_doc_type_role(middle: str) -> tuple:
    """
    把 'gap-analysis-product-manager' 拆成 ('gap-analysis', 'product-manager')。

    按已知的 doc_type 前缀匹配，未命中时按最后一个 '-' 拆分。
    """
    for dt in ("gap-analysis", "tech-doc"):
        if middle.startswith(dt + "-"):
            return dt, middle[len(dt) + 1:]
    idx = middle.rfind("-")
    if idx < 0:
        return middle, ""
    return middle[:idx], middle[idx + 1:]


def make_filename(
    requirement_id: str,
    doc_type: str,
    role: str,
    version: str,
    server_name: str = "",
    desc: str = "",
) -> str:
    """
    按同源机制规范生成文件名（2026-07 版命名规则）。

    主分隔符为 '_'，段内用 '-' 连接。按角色 / 文档类型区分格式：

      1. 带 desc 的文档（如 PRD）：
         {req_id}_{doc_type}_{desc}_{version}.md
         例: 3908_prd_用户登录_v1.0.md

      2. 带 server_name 的文档（如后端 Gap / 技术文档）：
         {req_id}_{doc_type}-{role}_{server_name}_{version}.md
         例: 3908_gap-analysis-back-end_ims-server_v1.0.md

      3. 其他（如产品经理 Gap 分析）：
         {req_id}_{doc_type}-{role}_{version}.md
         例: 3908_gap-analysis-product-manager_v1.0.md

    自动去掉 requirement_id 中的 "REQ-" 前缀（如 "REQ-3908" → "3908"）。
    自动把系统 role（如 "back-end-engineer"）转为文件名短形式（如 "back-end"）。
    """
    req_id = _strip_req_prefix(requirement_id)
    file_role = _filename_role(role)

    # desc 仅用于 PRD 类文档（doc_type 为 prd）
    # gap-analysis / tech-doc 等使用 server_name 格式
    if desc and doc_type == "prd":
        return f"{req_id}_{doc_type}_{desc}_{version}.md"
    if server_name:
        return f"{req_id}_{doc_type}-{file_role}_{server_name}_{version}.md"
    return f"{req_id}_{doc_type}-{file_role}_{version}.md"


def parse_filename(filename: str) -> Optional[dict]:
    """
    从文件名解析出需求 ID、文档类型、角色、版本，以及可选的 server_name / desc。

    同时兼容新旧两种命名格式：

      新格式（'_' 主分隔符）：
        - 3 段: {req}_{doc_type-role}_{ver}
        - 4 段: {req}_{doc_type}_{desc}_{ver}       （doc_type 为 prd 等无 role 类型）
        - 4 段: {req}_{doc_type-role}_{server}_{ver} （其他）

      旧格式（'-' 主分隔符）：
        - {req}-{doc_type}-{role}-{ver}（role 可含 '-'）

    Returns:
        {
          "requirement_id": "...",
          "doc_type": "...",
          "role": "...",
          "version": "...",
          "server_name": "...",  # 仅新格式后端文档
          "desc": "...",         # 仅新格式 PRD 文档
        }
        解析失败返回 None
    """
    stem = filename.replace(".md", "")

    if "_" in stem:
        return _parse_new_filename(stem)
    return _parse_old_filename(stem)


def _parse_new_filename(stem: str) -> Optional[dict]:
    """解析新格式（'_' 主分隔符）文件名。"""
    parts = stem.split("_")
    if len(parts) < 3:
        return None

    requirement_id = parts[0]
    version = parts[-1]
    if not requirement_id or not version:
        return None

    middle = parts[1]

    if len(parts) == 3:
        # {req}_{doc_type-role}_{ver}
        doc_type, role = _split_doc_type_role(middle)
        if not doc_type or not role:
            return None
        return {
            "requirement_id": requirement_id,
            "doc_type": doc_type,
            "role": role,
            "version": version,
            "server_name": "",
            "desc": "",
        }

    if len(parts) == 4:
        extra = parts[2]
        if middle in _ROLE_LESS_DOC_TYPES:
            # {req}_{doc_type}_{desc}_{ver}
            return {
                "requirement_id": requirement_id,
                "doc_type": middle,
                "role": "",
                "version": version,
                "server_name": "",
                "desc": extra,
            }
        # {req}_{doc_type-role}_{server_name}_{ver}
        doc_type, role = _split_doc_type_role(middle)
        if not doc_type or not role:
            return None
        return {
            "requirement_id": requirement_id,
            "doc_type": doc_type,
            "role": role,
            "version": version,
            "server_name": extra,
            "desc": "",
        }

    return None


def _parse_old_filename(stem: str) -> Optional[dict]:
    """
    解析旧格式（'-' 主分隔符）文件名，用于兼容历史数据。

    旧格式: {req}-{doc_type}-{role}-{version}
    doc_type 可能是多词（如 gap-analysis、tech-doc），需要按已知前缀匹配。
    """
    parts = stem.split("-")
    if len(parts) < 4:
        return None

    requirement_id = parts[0]
    version = parts[-1]

    # 尝试匹配已知的多词 doc_type
    rest = "-".join(parts[1:-1])  # 去掉 req_id 和 version 的部分
    doc_type = ""
    role = ""
    for dt in ("gap-analysis", "tech-doc"):
        if rest.startswith(dt + "-"):
            doc_type = dt
            role = rest[len(dt) + 1:]
            break

    if not doc_type:
        # 未命中已知 doc_type，按第一个 '-' 拆分
        idx = rest.find("-")
        if idx < 0:
            return None
        doc_type = rest[:idx]
        role = rest[idx + 1:]

    if not requirement_id or not version or not doc_type or not role:
        return None

    return {
        "requirement_id": requirement_id,
        "doc_type": doc_type,
        "role": role,
        "version": version,
        "server_name": "",
        "desc": "",
    }


# ── 目录扫描 ─────────────────────────────────────────────────────

def _iter_features_dirs(repo_path: Path) -> list[Path]:
    """返回 features/ 下所有迭代版本目录"""
    features_dir = repo_path / "features"
    if not features_dir.exists():
        return []
    return [d for d in features_dir.iterdir() if d.is_dir()]


def scan_requirement(repo_path: Path, requirement_id: str, iteration: Optional[str] = None) -> dict:
    """
    扫描某个需求目录下的所有文档。

    Args:
        repo_path: 本地仓库路径
        requirement_id: 需求 ID（如 REQ001）
        iteration: 限定迭代版本，None 表示搜索所有迭代

    Returns:
        {
            "requirement_id": "REQ001",
            "iteration": "v1.0",
            "documents": [
                {"path": "...", "role": "...", "doc_type": "...", "version": "...", "title": "...", ...},
            ]
        }

    Raises:
        KnowledgeError: 未找到该需求
    """
    iterations_to_search = []
    if iteration:
        iterations_to_search = [repo_path / "features" / iteration]
    else:
        iterations_to_search = _iter_features_dirs(repo_path)

    for iter_dir in iterations_to_search:
        req_dir = iter_dir / requirement_id
        if not req_dir.exists():
            continue

        documents = _scan_documents_in_dir(req_dir, repo_path)
        return {
            "requirement_id": requirement_id,
            "iteration": iter_dir.name,
            "documents": documents,
        }

    raise KnowledgeError(
        f"未找到需求 {requirement_id}"
        + (f"（迭代 {iteration}）" if iteration else "")
    )


def scan_all_requirements(repo_path: Path, iteration: str) -> list[dict]:
    """
    扫描某个迭代版本下的所有需求。

    Returns:
        [
            {
                "requirement_id": "REQ001",
                "title": "用户登录",
                "documents": [...]
            },
            ...
        ]
    """
    iter_dir = repo_path / "features" / iteration
    if not iter_dir.exists():
        raise KnowledgeError(f"未找到迭代版本：{iteration}")

    results = []
    for req_dir in sorted(iter_dir.iterdir()):
        if not req_dir.is_dir():
            continue
        documents = _scan_documents_in_dir(req_dir, repo_path)
        if documents:
            title = documents[0].get("title", "")
            if title:
                # 尝试从 PRD 文档提取标题
                for doc in documents:
                    if doc.get("doc_type") == "prd":
                        title = doc.get("title", title)
                        break
            results.append({
                "requirement_id": req_dir.name,
                "title": title,
                "documents": documents,
            })

    return results


def _scan_documents_in_dir(req_dir: Path, repo_path: Path) -> list[dict]:
    """扫描目录下的所有 .md 文档（排除 README）"""
    documents = []
    for f in sorted(req_dir.iterdir()):
        if not f.is_file() or not f.name.endswith(".md"):
            continue
        if f.name == "README.md":
            continue

        info = parse_filename(f.name)
        if not info:
            continue

        fm = parse_frontmatter(f.read_text(encoding="utf-8"))
        documents.append({
            "path": str(f.relative_to(repo_path)).replace("\\", "/"),
            "filename": f.name,
            **info,
            "title": fm.get("title", ""),
            "author": fm.get("author", ""),
            "status": fm.get("status", ""),
            "input_docs": fm.get("input_docs", []),
        })

    return documents


def list_doc_versions(repo_path: Path, requirement_id: str, doc_type: Optional[str] = None) -> list[dict]:
    """
    列出某需求下指定类型的所有版本文档。

    扫描所有迭代版本目录，按版本号排序。

    Returns:
        [
            {"path": "...", "version": "v1.0", "iteration": "v1.0", ...},
            {"path": "...", "version": "v1.1", "iteration": "v1.0", ...},
        ]
    """
    versions = []
    for iter_dir in _iter_features_dirs(repo_path):
        req_dir = iter_dir / requirement_id
        if not req_dir.exists():
            continue

        for f in sorted(req_dir.iterdir()):
            if not f.is_file() or not f.name.endswith(".md"):
                continue
            info = parse_filename(f.name)
            if not info:
                continue
            if info["requirement_id"] != requirement_id:
                continue
            if doc_type and info["doc_type"] != doc_type:
                continue

            fm = parse_frontmatter(f.read_text(encoding="utf-8"))
            versions.append({
                "path": str(f.relative_to(repo_path)).replace("\\", "/"),
                "iteration": iter_dir.name,
                **info,
                "title": fm.get("title", ""),
                "author": fm.get("author", ""),
                "updated": fm.get("updated", ""),
            })

    return versions


def read_doc(repo_path: Path, doc_path: str) -> dict:
    """
    读取指定文档的 frontmatter 和正文。

    Args:
        repo_path: 本地仓库路径
        doc_path: 文档相对路径（相对于仓库根目录）

    Returns:
        {
            "path": "...",
            "filename": "...",
            "requirement_id": "...",
            "doc_type": "...",
            "role": "...",
            "version": "...",
            "frontmatter": {...},
            "body": "..."
        }
    """
    full_path = repo_path / doc_path
    if not full_path.exists():
        raise KnowledgeError(f"文档不存在：{doc_path}")

    content = full_path.read_text(encoding="utf-8")
    fm = parse_frontmatter(content)

    # 提取正文（去掉 frontmatter 块）
    body = content
    if content.lstrip().startswith("---"):
        try:
            end = content.index("---", 3)
            body = content[end + 3:].strip()
        except ValueError:
            pass

    info = parse_filename(full_path.name) or {}

    return {
        "path": doc_path,
        "filename": full_path.name,
        **info,
        "frontmatter": fm,
        "body": body,
    }


def find_downstream_docs(repo_path: Path, target_path: str, scope: str = "requirement") -> list[dict]:
    """
    查找引用了目标文档的下游文档。

    Args:
        repo_path: 本地仓库路径
        target_path: 目标文档相对路径
        scope: "requirement"（仅同需求）或 "repo"（全仓库）

    Returns:
        [{"path": "...", "role": "...", "doc_type": "...", "version": "..."}, ...]
    """
    target_filename = Path(target_path).name
    results = []

    if scope == "requirement":
        # 只扫描同一需求目录
        req_dir = repo_path / Path(target_path).parent
        dirs_to_scan = [req_dir] if req_dir.exists() else []
    else:
        # 全仓库扫描
        dirs_to_scan = []
        for iter_dir in _iter_features_dirs(repo_path):
            for req_dir in iter_dir.iterdir():
                if req_dir.is_dir():
                    dirs_to_scan.append(req_dir)

    for d in dirs_to_scan:
        for f in d.iterdir():
            if not f.is_file() or not f.name.endswith(".md") or f.name == "README.md":
                continue
            if f.name == Path(target_path).name:
                continue  # 跳过自身

            fm = parse_frontmatter(f.read_text(encoding="utf-8"))
            input_docs = fm.get("input_docs", []) or []

            for ref in input_docs:
                ref_path = ref.get("path", "") if isinstance(ref, dict) else ""
                if ref_path == target_filename or ref_path == target_path:
                    info = parse_filename(f.name) or {}
                    results.append({
                        "path": str(f.relative_to(repo_path)).replace("\\", "/"),
                        **info,
                        "title": fm.get("title", ""),
                        "version": info.get("version", ""),
                    })
                    break

    return results
