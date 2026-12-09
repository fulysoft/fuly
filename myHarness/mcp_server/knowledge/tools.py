"""
知识库工具函数

提供 knowledge_ping、knowledge_get_doc、knowledge_write_doc 等 MCP 工具的实现。
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from . import repo


# ── 读取工具 ─────────────────────────────────────────────────────

def ping() -> dict:
    """
    测试知识库仓库连接。

    自动 clone（首次）或 pull（后续）本地仓库，并返回最新 commit 信息。
    """
    try:
        config = repo.get_config()
        repo_path = repo.get_repo_path(auto_init=True)
        pull_result = repo.pull_latest()
        commit = repo.get_latest_commit()

        return {
            "success": True,
            "message": "知识库连接正常",
            "repo_url": config["repo_url"],
            "local_path": str(repo_path),
            "up_to_date": pull_result["up_to_date"],
            "latest_commit": commit,
        }

    except repo.ConfigError as e:
        return {
            "success": False,
            "message": str(e),
            "repo_url": config.get("repo_url", "未配置"),
            "authenticated": False,
        }
    except repo.RepoError as e:
        return {
            "success": False,
            "message": str(e),
            "repo_url": config.get("repo_url", "未配置"),
            "authenticated": True,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"未知错误：{e}",
        }


def get_doc(doc_path: str) -> dict:
    """
    获取文档内容（frontmatter + 正文）。

    Args:
        doc_path: 文档相对路径（相对于仓库根目录），如
                  "features/3.3.3/3908/3908_prd_用户登录_v1.0.md"
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        doc = repo.read_doc(repo_path, doc_path)

        return {
            "success": True,
            **doc,
            "message": f"成功读取文档：{doc.get('filename', doc_path)}",
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_requirements(iteration: str) -> dict:
    """
    列出某个迭代版本下的所有需求。

    Args:
        iteration: 迭代版本号，如 "v1.0"
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        requirements = repo.scan_all_requirements(repo_path, iteration)

        return {
            "success": True,
            "iteration": iteration,
            "count": len(requirements),
            "requirements": [
                {
                    "requirement_id": r["requirement_id"],
                    "title": r["title"],
                    "doc_count": len(r["documents"]),
                }
                for r in requirements
            ],
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e), "iteration": iteration}
    except Exception as e:
        return {"success": False, "error": str(e), "iteration": iteration}


def get_requirement(requirement_id: str, iteration: Optional[str] = None) -> dict:
    """
    获取某个需求的全部文档。

    Args:
        requirement_id: 需求 ID，如 "REQ001"
        iteration: 迭代版本号（可选），不指定则搜索所有迭代
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        result = repo.scan_requirement(repo_path, requirement_id, iteration)

        return {
            "success": True,
            "requirement_id": requirement_id,
            "iteration": result["iteration"],
            "documents": [
                {
                    "path": d["path"],
                    "filename": d["filename"],
                    "doc_type": d["doc_type"],
                    "role": d["role"],
                    "version": d["version"],
                    "title": d["title"],
                    "author": d["author"],
                    "status": d["status"],
                }
                for d in result["documents"]
            ],
            "message": f"找到需求 {requirement_id}，共 {len(result['documents'])} 篇文档",
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e), "requirement_id": requirement_id}
    except Exception as e:
        return {"success": False, "error": str(e), "requirement_id": requirement_id}


def trace_upstream(doc_path: str) -> dict:
    """
    追溯某个文档的上游依赖。

    读取文档 frontmatter 中的 input_docs 字段，返回其依赖的上游文档列表。

    Args:
        doc_path: 文档相对路径
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        doc = repo.read_doc(repo_path, doc_path)
        input_docs = doc["frontmatter"].get("input_docs", []) or []

        upstream = []
        for ref in input_docs:
            if isinstance(ref, dict):
                upstream.append({
                    "path": ref.get("path", ""),
                    "version": ref.get("version", ""),
                })

        return {
            "success": True,
            "doc_path": doc_path,
            "upstream": upstream,
            "count": len(upstream),
            "message": f"文档 {Path(doc_path).name} 引用了 {len(upstream)} 篇上游文档",
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e), "doc_path": doc_path}
    except Exception as e:
        return {"success": False, "error": str(e), "doc_path": doc_path}


def trace_downstream(doc_path: str, scope: str = "requirement") -> dict:
    """
    追溯引用了某个文档的下游文档。

    扫描其他文档的 input_docs，找出引用了目标文档的所有下游文档。

    Args:
        doc_path: 文档相对路径
        scope: "requirement"（仅同需求目录，默认）或 "repo"（全仓库）
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        results = repo.find_downstream_docs(repo_path, doc_path, scope)

        return {
            "success": True,
            "doc_path": doc_path,
            "scope": scope,
            "downstream": [
                {
                    "path": d["path"],
                    "filename": Path(d["path"]).name,
                    "doc_type": d.get("doc_type", ""),
                    "role": d.get("role", ""),
                    "version": d.get("version", ""),
                    "title": d.get("title", ""),
                }
                for d in results
            ],
            "count": len(results),
            "message": f"找到 {len(results)} 篇下游文档引用了 {Path(doc_path).name}",
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e), "doc_path": doc_path}
    except Exception as e:
        return {"success": False, "error": str(e), "doc_path": doc_path}


def list_versions(requirement_id: str, doc_type: Optional[str] = None) -> dict:
    """
    列出某个需求下指定类型的所有版本文档。

    Args:
        requirement_id: 需求 ID，如 "REQ001"
        doc_type: 文档类型过滤（可选），如 "prd"、"gap-analysis"
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()
        versions = repo.list_doc_versions(repo_path, requirement_id, doc_type)

        return {
            "success": True,
            "requirement_id": requirement_id,
            "doc_type": doc_type,
            "versions": [
                {
                    "path": v["path"],
                    "version": v["version"],
                    "iteration": v["iteration"],
                    "doc_type": v["doc_type"],
                    "role": v["role"],
                    "title": v.get("title", ""),
                    "author": v.get("author", ""),
                    "updated": v.get("updated", ""),
                }
                for v in versions
            ],
            "count": len(versions),
        }

    except repo.KnowledgeError as e:
        return {"success": False, "error": str(e), "requirement_id": requirement_id}
    except Exception as e:
        return {"success": False, "error": str(e), "requirement_id": requirement_id}


# ── 写入工具 ─────────────────────────────────────────────────────

def write_doc(
    requirement_id: str,
    iteration: str,
    role: str,
    doc_type: str,
    version: str,
    content: str,
    input_docs: Optional[list] = None,
    commit_message: str = "",
    title: str = "",
    author: str = "",
    server_name: str = "",
    desc: str = "",
) -> dict:
    """
    在知识库中写入或更新一篇文档。

    自动生成文件名，拼接 frontmatter，写入对应目录，执行 git commit + push。

    Args:
        requirement_id: 需求 ID，如 "REQ001"
        iteration: 迭代版本，如 "v1.0"
        role: 岗位标识，如 "back-end"、"product-manager"
        doc_type: 文档类型，如 "gap-analysis"、"tech-doc"、"prd"
        version: 文档版本，如 "v1.0"
        content: 文档正文（不含 frontmatter）
        input_docs: 引用的上游文档列表，如 [{"path": "...", "version": "v1.0"}]
        commit_message: git commit 信息（为空时自动生成）
        title: 文档标题（写入 frontmatter）
        author: 作者（写入 frontmatter）
        server_name: 服务名称，后端文档必填（如 "ims-server"）
        desc: 文档描述，PRD 文档必填（如 "用户登录"）

    Returns:
        {
            "success": true,
            "doc_path": "features/v1.0/3908/3908_gap-analysis-back-end_ims-server_v1.0.md",
            "filename": "3908_gap-analysis-back-end_ims-server_v1.0.md",
            "commit_hash": "abc123...",
            "message": "..."
        }
    """
    try:
        repo_path = repo.get_repo_path()
        repo.pull_latest()

        # 需求目录使用去掉 REQ- 前缀的 ID
        req_id_for_dir = repo._strip_req_prefix(requirement_id)
        req_dir = repo_path / "features" / iteration / req_id_for_dir
        req_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        filename = repo.make_filename(
            requirement_id, doc_type, role, version,
            server_name=server_name, desc=desc,
        )
        doc_path = req_dir / filename

        # 单一版本原则：写入前删除同类型旧版本文件（KNOWLEDGE.md §1）
        # 匹配规则：相同 requirement_id + doc_type + role + server_name，不同 version
        superseded = []
        file_role = repo._filename_role(role)
        if req_dir.exists():
            for existing in req_dir.iterdir():
                if existing.is_file() and existing.suffix == ".md":
                    if existing.name == filename:
                        continue
                    info = repo.parse_filename(existing.name)
                    if info and (
                        info.get("doc_type") == doc_type
                        and info.get("role") == file_role
                        and info.get("server_name", "") == (server_name or "")
                    ):
                        superseded.append(existing)

        for old_file in superseded:
            old_file.unlink()

        # 构建 frontmatter
        today = datetime.now().strftime("%Y-%m-%d")
        fm_fields = {
            "title": title or f"{requirement_id} - {doc_type}",
            "version": version,
            "author": author,
            "created": today,
            "updated": today,
            "status": "draft",
        }
        if input_docs:
            fm_fields["input_docs"] = input_docs

        frontmatter_str = repo.build_frontmatter(fm_fields)
        full_content = frontmatter_str + "\n" + content.strip() + "\n"

        # 写入文件
        doc_path.write_text(full_content, encoding="utf-8")

        # git commit + push
        if not commit_message:
            if superseded:
                old_names = ", ".join(f.name for f in superseded)
                commit_message = f"docs({requirement_id}): 更新{doc_type}文档 {version}（替换 {old_names}）"
            else:
                commit_message = f"docs({requirement_id}): 添加{doc_type}文档 {version}"

        # 收集需要 commit 的文件（新文件 + 被删除的旧文件）
        rel_files = [str(doc_path.relative_to(repo_path)).replace("\\", "/")]
        for old_file in superseded:
            rel_files.append(str(old_file.relative_to(repo_path)).replace("\\", "/"))

        push_result = repo.push_changes(commit_message, files=rel_files)

        return {
            "success": True,
            "doc_path": str(doc_path.relative_to(repo_path)).replace("\\", "/"),
            "filename": filename,
            "commit_hash": push_result["commit_hash"],
            "superseded": [f.name for f in superseded],
            "message": f"已写入并推送文档：{filename}" + (f"，替换 {len(superseded)} 个旧版本" if superseded else ""),
        }

    except repo.ConfigError as e:
        return {"success": False, "error": f"配置错误：{e}"}
    except repo.RepoError as e:
        return {"success": False, "error": f"Git 操作失败：{e}"}
    except Exception as e:
        return {"success": False, "error": f"未知错误：{e}"}
