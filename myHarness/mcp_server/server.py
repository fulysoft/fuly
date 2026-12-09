"""
fuly-harness MCP 服务器

统一的 MCP 服务器，提供：
- fuly-harness 初始化工具（岗位管理、工作流注入等）
- 禅道数据查询工具（需求、任务、Bug 等）
- 知识库工具（文档读写、版本追溯）
- GitLab 工具（MR 创建、项目管理等）

使用 FastMCP 定义 MCP 服务器和工具。
"""

from typing import Optional

from mcp.server.fastmcp import FastMCP

from . import tools
from .zentao import tools as zentao_tools
from .knowledge import tools as knowledge_tools
from .gitlab import tools as gitlab_tools
from .lowcode import tools as lowcode_tools

# 创建 MCP 服务器实例
mcp = FastMCP(
    "fuly-harness",
    instructions="""
fuly-harness 统一工具集。

提供四类工具：

1. Harness 初始化：
   - list_roles: 列出可用岗位
   - get_role_info: 获取岗位详情
   - init_harness: 初始化项目工作流
   - inject_zentao_mcp: 配置禅道 MCP（用于其他项目）
   - inject_knowledge_mcp: 配置知识库 MCP（用于其他项目）
   - inject_gitlab_mcp: 配置 GitLab MCP（用于其他项目）

2. 禅道数据查询：
   - zentao_ping: 测试禅道连接
   - zentao_get_story: 获取需求详情
   - zentao_search_stories: 搜索需求
   - zentao_get_task: 获取任务详情
   - zentao_create_bug: 创建 Bug（关联需求）
   - zentao_get_bug: 获取 Bug 详情
   - zentao_list_bugs_by_story: 根据需求 ID 查询 Bug 列表
   - zentao_update_bug: 更新 Bug 状态（关闭/解决/激活）

3. 知识库：
   - knowledge_ping: 测试知识库连接
   - knowledge_get_doc: 获取文档内容
   - knowledge_list_requirements: 列出迭代下的所有需求
   - knowledge_get_requirement: 获取需求的全部文档
   - knowledge_trace_upstream: 追溯上游依赖
   - knowledge_trace_downstream: 追溯下游引用
   - knowledge_list_versions: 列出文档所有版本
   - knowledge_write_doc: 写入文档（含 git push）

4. GitLab：
   - gitlab_ping: 测试 GitLab 连接
   - gitlab_search_project: 搜索项目
   - gitlab_get_project: 获取项目信息
   - gitlab_search_user: 搜索用户
   - gitlab_create_mr: 创建合并请求
   - gitlab_get_mr: 获取 MR 详情
   - gitlab_list_mrs: 列出 MR

5. 低代码平台（需配置 MTS_AUTH_TOKEN）：
   - lowcode_ping: 测试低代码平台连接
   - lowcode_login: 通过账号密码登录获取 Token
   - lowcode_get_page_config: 按 pageCode 查询页面配置
   - lowcode_get_usable_data_modules: 获取可用业务模块
   - lowcode_list_page_configs: 查询已有页面配置列表（查重）
   - lowcode_get_multi_language: 查询多语言翻译
   - lowcode_save_multi_language: 新增/更新多语言翻译（查重 → 查已有Key → 新建/更新）
   - lowcode_get_dict_options: 获取字典下拉选项
   - lowcode_save_page_config: 新增页面配置
   - lowcode_update_page_config: 更新页面配置
   - lowcode_save_page_area: 新增/更新页面区域
"""
)


# ── Harness 初始化工具 ─────────────────────────────────────────────

@mcp.tool()
def list_roles() -> dict:
    """
    列出所有可用岗位。

    返回 fuly-harness 仓库中所有已定义的岗位信息，包括岗位标识、名称、版本和描述。

    Returns:
        包含岗位列表的字典，格式：
        {
            "success": true,
            "roles": [
                {
                    "nameEn": "back-end-engineer",
                    "name": "后端工程师",
                    "version": "1.0.0",
                    "description": "..."
                }
            ],
            "repo_root": "/path/to/fuly-harness"
        }
    """
    return tools.list_roles()


@mcp.tool()
def get_role_info(role: str) -> dict:
    """
    获取岗位详细信息。

    返回指定岗位的元数据、是否有工作流定义、工作流文件列表和模板文件列表。

    Args:
        role: 岗位标识，如 "back-end-engineer"、"front-end-engineer" 等

    Returns:
        包含岗位详细信息的字典，格式：
        {
            "success": true,
            "role": "back-end-engineer",
            "meta": {...},
            "has_workflow": true,
            "workflow_files": [...],
            "template_files": [...]
        }
    """
    return tools.get_role_info(role)


@mcp.tool()
def get_workflow_phases(role: str) -> dict:
    """
    获取工作流阶段信息。

    返回指定岗位的工作流阶段列表，包括每个阶段的标题和文件路径。

    Args:
        role: 岗位标识，如 "back-end-engineer"

    Returns:
        包含阶段列表的字典，格式：
        {
            "success": true,
            "role": "back-end-engineer",
            "phases": [
                {
                    "title": "Phase 1: 项目确认",
                    "file": "/path/to/phase1-confirm.md",
                    "master_file": "/path/to/master.md"
                }
            ]
        }
    """
    return tools.get_workflow_phases(role)


@mcp.tool()
def read_workflow_file(role: str, filename: str) -> dict:
    """
    读取工作流文件内容。

    读取指定岗位的工作流文件（如 master.md、phase1-confirm.md 或模板文件）的内容。

    Args:
        role: 岗位标识，如 "back-end-engineer"
        filename: 文件名，如 "master.md"、"phase1-confirm.md"、"templates/01-project-info.md"

    Returns:
        包含文件内容的字典，格式：
        {
            "success": true,
            "role": "back-end-engineer",
            "filename": "phase1-confirm.md",
            "content": "..."
        }
    """
    return tools.read_workflow_file(role, filename)


@mcp.tool()
def init_harness(role: str, path: Optional[str] = None) -> dict:
    """
    定位岗位并创建初始化命令。

    在目标项目中写入基础配置，并创建以下两个自定义命令：
    - `/init-harness` — 前置通用 phase → 岗位 init-phase → 岗位 update-phase → 后置通用 phase
    - `/update-harness` — 前置通用 phase → 岗位 update-phase → 后置通用 phase

    注入完成后，启动 Claude Code 输入 `/init-harness` 执行完整初始化。

    Args:
        role: 岗位标识，如 "back-end-engineer"
        path: 目标项目路径，默认为当前工作目录

    Returns:
        包含初始化结果的字典，格式：
        {
            "success": true,
            "role": "back-end-engineer",
            "role_name": "后端工程师",
            "target_dir": "/path/to/project",
            "master_path": "/path/to/master.md",
            "files_written": ["CLAUDE.md", ".claude/commands/init-harness.md", ".claude/commands/update-harness.md"],
            "warnings": [],
            "message": "已为 /path/to/project 定位 后端工程师 岗位"
        }
    """
    return tools.init_harness(role, path)


@mcp.tool()
def update_templates() -> dict:
    """
    更新本地模板缓存。

    从远程仓库拉取最新的 fuly-harness 模板更新。

    Returns:
        包含更新结果的字典，格式：
        {
            "success": true,
            "message": "模板已更新到最新版本",
            "cache_dir": "/path/to/cache"
        }
    """
    return tools.update_templates()


@mcp.tool()
def inject_zentao_mcp(
    zentao_user: str,
    zentao_password: str,
    zentao_base_url: str = "http://zentao.dtsimple.pro/zentao",
    path: Optional[str] = None,
) -> dict:
    """
    配置禅道 MCP 到目标项目。

    将禅道环境变量写入目标项目的 .mcp.json，
    使该项目中的 Claude Code 能够通过本 MCP Server 访问禅道数据。

    幂等行为：
    - 如 .mcp.json 不存在，创建并写入完整配置
    - 如已存在，合并 env 字段（不覆盖其他环境变量）
    - 如 ZENTAO_USER 已存在，跳过（不覆盖用户已有凭证）

    Args:
        zentao_user: 禅道账号
        zentao_password: 禅道密码
        zentao_base_url: 禅道地址，默认 http://zentao.dtsimple.pro/zentao
        path: 目标项目路径，默认为当前工作目录

    Returns:
        包含配置结果的字典，格式：
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    return tools.inject_zentao_mcp(zentao_user, zentao_password, zentao_base_url, path)


@mcp.tool()
def inject_knowledge_mcp(
    knowledge_user: str,
    knowledge_password: str,
    knowledge_repo_url: str = "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git",
    path: Optional[str] = None,
) -> dict:
    """
    配置知识库 MCP 到目标项目。

    将知识库 Git 凭证写入目标项目的 .mcp.json，
    使该项目中的 Claude Code 能够通过本 MCP Server 访问知识库。

    幂等行为：
    - 如 .mcp.json 不存在，创建并写入完整配置
    - 如已存在，合并 env 字段（不覆盖其他环境变量）
    - 如 KNOWLEDGE_USER 已存在，跳过（不覆盖用户已有凭证）

    Args:
        knowledge_user: Git 账号
        knowledge_password: Git 密码
        knowledge_repo_url: 知识库仓库地址，默认 http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git
        path: 目标项目路径，默认为当前工作目录

    Returns:
        包含配置结果的字典，格式：
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    return tools.inject_knowledge_mcp(knowledge_user, knowledge_password, knowledge_repo_url, path)


@mcp.tool()
def inject_gitlab_mcp(
    gitlab_token: str,
    gitlab_base_url: str = "http://git.dtsimple.pro",
    path: Optional[str] = None,
) -> dict:
    """
    配置 GitLab MCP 到目标项目。

    将 GitLab Private Access Token 写入目标项目的 .mcp.json，
    使该项目中的 Claude Code 能够通过本 MCP Server 操作 GitLab（创建 MR 等）。

    幂等行为：
    - 如 .mcp.json 不存在，创建并写入完整配置
    - 如已存在，合并 env 字段（不覆盖其他环境变量）
    - 如 GITLAB_TOKEN 已存在，跳过（不覆盖用户已有凭证）

    Args:
        gitlab_token: GitLab Private Access Token
        gitlab_base_url: GitLab 地址，默认 http://git.dtsimple.pro
        path: 目标项目路径，默认为当前工作目录

    Returns:
        {
            "success": true,
            "action": "created" / "updated" / "skipped",
            "file_path": "/path/to/.mcp.json",
            "message": "..."
        }
    """
    return tools.inject_gitlab_mcp(gitlab_token, gitlab_base_url, path)


# ── 禅道数据查询工具 ─────────────────────────────────────────────

@mcp.tool()
def zentao_ping() -> dict:
    """
    测试禅道连接。

    验证禅道 API 是否可访问，凭证是否正确。

    Returns:
        {
            "success": true,
            "message": "禅道连接正常",
            "zentao_url": "http://zentao.dtsimple.pro/zentao",
            "user": "账号",
            "authenticated": true
        }
    """
    return zentao_tools.ping()


@mcp.tool()
def zentao_get_story(story_id: int, product_id: Optional[int] = None) -> dict:
    """
    获取禅道需求详情。

    根据需求 ID 从禅道拉取完整的需求信息，包括标题、背景、描述、验收标准等。

    Args:
        story_id: 需求 ID（必填），如 123
        product_id: 产品 ID（可选），如不指定则尝试自动查找

    Returns:
        包含需求详情的字典：
        {
            "success": true,
            "story_id": 123,
            "story": {
                "id": 123,
                "title": "需求标题",
                "spec": "需求描述",
                "verify": "验收标准",
                "pri": 1,
                "status": "active",
                ...
            },
            "message": "成功获取需求 #123: 需求标题"
        }
    """
    return zentao_tools.get_story(story_id, product_id)


@mcp.tool()
def zentao_search_stories(keyword: str, product_id: Optional[int] = None, limit: int = 10) -> dict:
    """
    搜索禅道需求。

    根据关键词搜索需求，返回匹配的需求列表。

    Args:
        keyword: 搜索关键词（必填）
        product_id: 产品 ID（可选），限定搜索范围
        limit: 返回结果数量限制，默认 10

    Returns:
        包含搜索结果的字典：
        {
            "success": true,
            "keyword": "关键词",
            "count": 5,
            "stories": [
                {"id": 123, "title": "需求标题", "status": "active", "pri": 1},
                ...
            ]
        }
    """
    return zentao_tools.search_stories(keyword, product_id, limit)


@mcp.tool()
def zentao_get_task(task_id: int) -> dict:
    """
    获取禅道任务详情。

    根据任务 ID 从禅道拉取完整的任务信息。

    Args:
        task_id: 任务 ID（必填）

    Returns:
        包含任务详情的字典
    """
    return zentao_tools.get_task(task_id)


@mcp.tool()
def zentao_create_bug(story_id: int, title: str,
                      product_id: Optional[int] = None,
                      steps: Optional[str] = None,
                      severity: int = 3, pri: int = 3,
                      assigned_to: Optional[str] = None,
                      project: Optional[int] = None,
                      execution: Optional[int] = None) -> dict:
    """
    在禅道创建 Bug，并关联到指定需求。

    根据需求 ID 在禅道中创建一条 Bug 记录，Bug 通过 story 字段与需求关联。
    创建成功后返回 Bug ID，可用于后续查询。
    若不指定 product_id / project / execution，会自动从需求详情中获取。

    Args:
        story_id: 关联的需求 ID（必填），如 123
        title: Bug 标题（必填），简要描述问题现象
        product_id: 产品 ID（可选），不填则从需求自动获取
        steps: 重现步骤（可选），支持 HTML 格式，描述如何重现该问题
        severity: 严重程度 1-4，默认 3（1=致命 2=严重 3=一般 4=轻微）
        pri: 优先级 1-4，默认 3（1=紧急 2=高 3=中 4=低）
        assigned_to: 指派给某人的禅道账号（可选），如 "admin"
        project: 项目 ID（可选），不填则从需求自动获取
        execution: 执行 ID（可选），不填则从需求自动获取

    Returns:
        包含新建 Bug 信息的字典：
        {
            "success": true,
            "bug_id": 456,
            "bug": {...},
            "story_id": 123,
            "message": "成功创建 Bug #456，已关联需求 #123：标题"
        }
    """
    return zentao_tools.create_bug(story_id, title, product_id,
                                   steps, severity, pri, assigned_to,
                                   project, execution)


@mcp.tool()
def zentao_get_bug(bug_id: int, product_id: Optional[int] = None) -> dict:
    """
    获取禅道 Bug 详情。

    根据 Bug ID 从禅道拉取完整的 Bug 信息，包括标题、重现步骤、严重程度、
    状态、关联需求等。

    Args:
        bug_id: Bug ID（必填），如 456
        product_id: 产品 ID（可选），如不指定则尝试直接查询；
                    开源版查询失败时建议补充 product_id 重试

    Returns:
        包含 Bug 详情的字典：
        {
            "success": true,
            "bug_id": 456,
            "bug": {
                "id": 456,
                "title": "Bug 标题",
                "status": "active",
                "severity": 3,
                "pri": 3,
                "story": 123,          # 关联的需求 ID
                "steps": "重现步骤",
                "assignedTo": "admin",
                ...
            },
            "message": "成功获取 Bug #456: Bug 标题"
        }
    """
    return zentao_tools.get_bug(bug_id, product_id)


@mcp.tool()
def zentao_list_bugs_by_story(story_id: int,
                              product_id: Optional[int] = None,
                              limit: int = 50) -> dict:
    """
    根据需求 ID 查询禅道中关联的 Bug 列表。

    查询指定需求下所有关联的 Bug，返回每个 Bug 的 ID、标题、状态、严重程度等摘要信息。
    会依次尝试多种 API 路径（产品 Bug 列表 → 全局 Bug 列表 → 搜索接口），
    确保在开源版限制下尽可能获取数据。建议提供 product_id 以提高成功率。

    Args:
        story_id: 需求 ID（必填），如 123
        product_id: 产品 ID（可选），推荐填写，开源版常需要
        limit: 返回结果数量限制，默认 50

    Returns:
        包含 Bug 列表的字典：
        {
            "success": true,
            "story_id": 123,
            "product_id": 1,
            "count": 3,
            "bugs": [
                {
                    "id": 456,
                    "title": "Bug 标题",
                    "status": "active",
                    "severity": 3,
                    "pri": 3,
                    "type": "codeerror",
                    "assignedTo": "admin",
                    "resolution": "",
                    "openedBy": "admin",
                    "openedDate": "2024-01-01"
                },
                ...
            ],
            "message": "需求 #123 共有 3 个 Bug"
        }
    """
    return zentao_tools.list_bugs_by_story(story_id, product_id, limit)


@mcp.tool()
def zentao_update_bug(bug_id: int, status: str = "",
                      resolution: str = "", comment: str = "",
                      assigned_to: str = "",
                      severity: int = 0, pri: int = 0,
                      product_id: int = 0) -> dict:
    """
    更新禅道 Bug 状态（关闭 / 解决 / 激活）。

    用于回归验证通过后关闭 Bug、开发修复后指派验证、验证不通过重新打开等场景。

    Args:
        bug_id: Bug ID（必填），如 456
        status: 新状态（可选），"resolved" / "closed" / "active"
        resolution: 解决方案（可选），关闭时建议填 "fixed"。
                    可选值: "fixed" / "notrepro" / "duplicate" /
                    "bydesign" / "willnotfix" / "postponed"
        comment: 备注说明（可选），如 "回归验证通过，2026-07-28"
        assigned_to: 重新指派给的禅道账号（可选）
        severity: 修改严重程度 1-4（可选，0 表示不修改）
        pri: 修改优先级 1-4（可选，0 表示不修改）
        product_id: 产品 ID（可选，部分禅道版本需要）

    Returns:
        {
            "success": true,
            "bug_id": 456,
            "bug": {...},
            "message": "Bug #456 已更新：状态→closed, 解决方案→fixed"
        }

    典型用法:
        # 回归验证通过 → 关闭 Bug
        zentao_update_bug(bug_id=456, status="closed", resolution="fixed",
                         comment="回归验证通过，2026-07-28")

        # 开发修复完成 → 标记已解决并指派 QA 验证
        zentao_update_bug(bug_id=456, status="resolved", resolution="fixed",
                         assigned_to="qa_account")

        # 验证不通过 → 重新打开
        zentao_update_bug(bug_id=456, status="active",
                         comment="回归验证失败，需重新修复")
    """
    return zentao_tools.update_bug(bug_id, status, resolution, comment,
                                   assigned_to, severity, pri, product_id)


# ── 知识库工具 ─────────────────────────────────────────────────

@mcp.tool()
def knowledge_ping() -> dict:
    """
    测试知识库仓库连接。

    自动 clone（首次）或 pull（后续）本地仓库，并返回最新 commit 信息。

    Returns:
        {
            "success": true,
            "message": "知识库连接正常",
            "repo_url": "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git",
            "local_path": "~/.fuly-knowledge",
            "up_to_date": true,
            "latest_commit": {"hash": "...", "date": "...", "message": "..."}
        }
    """
    return knowledge_tools.ping()


@mcp.tool()
def knowledge_get_doc(doc_path: str) -> dict:
    """
    获取知识库文档内容（frontmatter 元数据 + 正文）。

    Args:
        doc_path: 文档相对路径（相对于仓库根目录），如
                  "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md"

    Returns:
        {
            "success": true,
            "path": "...",
            "filename": "...",
            "requirement_id": "REQ001",
            "doc_type": "prd",
            "role": "product-manager",
            "version": "v1.0",
            "frontmatter": {...},
            "body": "..."
        }
    """
    return knowledge_tools.get_doc(doc_path)


@mcp.tool()
def knowledge_list_requirements(iteration: str) -> dict:
    """
    列出某个迭代版本下的所有需求。

    Args:
        iteration: 迭代版本号，如 "v1.0"

    Returns:
        {
            "success": true,
            "iteration": "v1.0",
            "count": 2,
            "requirements": [
                {"requirement_id": "REQ001", "title": "用户登录", "doc_count": 3},
                ...
            ]
        }
    """
    return knowledge_tools.list_requirements(iteration)


@mcp.tool()
def knowledge_get_requirement(requirement_id: str, iteration: Optional[str] = None) -> dict:
    """
    获取某个需求的全部文档（PRD、Gap 分析、技术文档等）。

    Args:
        requirement_id: 需求 ID，如 "REQ001"
        iteration: 迭代版本号（可选），不指定则搜索所有迭代

    Returns:
        {
            "success": true,
            "requirement_id": "REQ001",
            "iteration": "v1.0",
            "documents": [
                {
                    "path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
                    "doc_type": "prd",
                    "role": "product-manager",
                    "version": "v1.0",
                    "title": "用户登录功能需求文档",
                    "author": "张三",
                    "status": "approved"
                },
                ...
            ]
        }
    """
    return knowledge_tools.get_requirement(requirement_id, iteration)


@mcp.tool()
def knowledge_trace_upstream(doc_path: str) -> dict:
    """
    追溯某个文档的上游依赖（它基于哪些文档写的）。

    读取文档 frontmatter 中的 input_docs 字段，返回其直接引用的上游文档列表。

    Args:
        doc_path: 文档相对路径，如 "features/v1.0/REQ001/REQ001_tech-doc-back-end_demo-server_v1.0.md"

    Returns:
        {
            "success": true,
            "doc_path": "...",
            "upstream": [
                {"path": "REQ001_prd_用户登录_v1.0.md", "version": "v1.0"}
            ],
            "count": 1
        }
    """
    return knowledge_tools.trace_upstream(doc_path)


@mcp.tool()
def knowledge_trace_downstream(doc_path: str, scope: str = "requirement") -> dict:
    """
    追溯引用了某个文档的下游文档（哪些文档基于它写的）。

    扫描其他文档的 input_docs 字段，找出所有引用了目标文档的下游文档。

    Args:
        doc_path: 文档相对路径
        scope: 搜索范围。"requirement"（仅同需求目录，默认）或 "repo"（全仓库）

    Returns:
        {
            "success": true,
            "doc_path": "...",
            "scope": "requirement",
            "downstream": [
                {
                    "path": "features/v1.0/REQ001/REQ001_tech-doc-back-end_demo-server_v1.0.md",
                    "doc_type": "tech-doc",
                    "role": "back-end-engineer",
                    "version": "v1.0"
                }
            ],
            "count": 1
        }
    """
    return knowledge_tools.trace_downstream(doc_path, scope)


@mcp.tool()
def knowledge_list_versions(requirement_id: str, doc_type: Optional[str] = None) -> dict:
    """
    列出某个需求下指定类型的所有版本文档。

    Args:
        requirement_id: 需求 ID，如 "REQ001"
        doc_type: 文档类型过滤（可选），如 "prd"、"gap-analysis"、"tech-doc"

    Returns:
        {
            "success": true,
            "requirement_id": "REQ001",
            "doc_type": null,
            "versions": [
                {
                    "path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
                    "version": "v1.0",
                    "iteration": "v1.0",
                    "doc_type": "prd",
                    "role": "product-manager",
                    "title": "用户登录功能需求文档",
                    "updated": "2026-07-01"
                },
                ...
            ],
            "count": 3
        }
    """
    return knowledge_tools.list_versions(requirement_id, doc_type)


@mcp.tool()
def knowledge_write_doc(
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
    在知识库中写入一篇文档。

    按同源机制规范自动生成文件名、拼接 frontmatter，写入对应目录，
    执行 git commit + push 推送到远程仓库。

    文件命名规则（主分隔符为 '_'）：
      - 带 desc 的文档（如 PRD）：
          {req_id}_{doc_type}_{desc}_{version}.md
          例: 3908_prd_用户登录_v1.0.md
      - 带 server_name 的文档（如后端 Gap / 技术文档）：
          {req_id}_{doc_type}-{role}_{server_name}_{version}.md
          例: 3908_gap-analysis-back-end_ims-server_v1.0.md
      - 其他（如产品经理 Gap 分析）：
          {req_id}_{doc_type}-{role}_{version}.md
          例: 3908_gap-analysis-product-manager_v1.0.md

    Args:
        requirement_id: 需求 ID，如 "REQ001" 或 "3908"（自动去掉 REQ- 前缀）
        iteration: 迭代版本，如 "3.3.3"
        role: 岗位标识，如 "back-end"、"product-manager"
        doc_type: 文档类型，如 "gap-analysis"、"tech-doc"、"prd"
        version: 文档版本，如 "v1.0"
        content: 文档正文（不含 frontmatter，frontmatter 自动生成）
        input_docs: 引用的上游文档列表，如
                    [{"path": "3908_prd_用户登录_v1.0.md", "version": "v1.0"}]
        commit_message: git commit 信息（为空时自动生成）
        title: 文档标题（写入 frontmatter，为空时自动生成）
        author: 作者（写入 frontmatter）
        server_name: 服务名称，后端文档必填（如 "ims-server"）
        desc: 文档描述，PRD 文档必填（如 "用户登录"）

    Returns:
        {
            "success": true,
            "doc_path": "features/3.3.3/3908/3908_gap-analysis-back-end_ims-server_v1.0.md",
            "filename": "3908_gap-analysis-back-end_ims-server_v1.0.md",
            "commit_hash": "abc123...",
            "message": "已写入并推送文档：..."
        }
    """
    return knowledge_tools.write_doc(
        requirement_id=requirement_id,
        iteration=iteration,
        role=role,
        doc_type=doc_type,
        version=version,
        content=content,
        input_docs=input_docs,
        commit_message=commit_message,
        title=title,
        author=author,
        server_name=server_name,
        desc=desc,
    )


# ── GitLab 工具 ─────────────────────────────────────────────────

@mcp.tool()
def gitlab_ping() -> dict:
    """
    测试 GitLab 连接。

    验证 Token 是否有效，返回当前用户信息。

    Returns:
        {
            "success": true,
            "message": "GitLab 连接正常",
            "gitlab_url": "http://git.dtsimple.pro",
            "user": {"id": 1, "username": "...", "name": "..."}
        }
    """
    return gitlab_tools.ping()


@mcp.tool()
def gitlab_search_project(keyword: str) -> dict:
    """
    搜索 GitLab 项目。

    Args:
        keyword: 搜索关键词

    Returns:
        {
            "success": true,
            "keyword": "...",
            "projects": [{"id": 1, "path_with_namespace": "org/project", "name": "..."}]
        }
    """
    return gitlab_tools.search_project(keyword)


@mcp.tool()
def gitlab_get_project(project_path: str) -> dict:
    """
    通过路径获取 GitLab 项目信息。

    Args:
        project_path: 项目路径（如 "ai-project/fuly-harness"）

    Returns:
        {
            "success": true,
            "project": {"id": 1, "path_with_namespace": "...", "default_branch": "main"}
        }
    """
    return gitlab_tools.get_project(project_path)


@mcp.tool()
def gitlab_search_user(username: str) -> dict:
    """
    搜索 GitLab 用户。

    Args:
        username: 用户名

    Returns:
        {
            "success": true,
            "users": [{"id": 1, "username": "...", "name": "...", "state": "active"}]
        }
    """
    return gitlab_tools.search_user(username)


@mcp.tool()
def gitlab_create_mr(
    project_path: str,
    source_branch: str,
    target_branch: str,
    title: str,
    description: str = "",
    reviewer_usernames: Optional[list[str]] = None,
    labels: Optional[str] = None,
) -> dict:
    """
    在 GitLab 创建合并请求（MR）。

    Args:
        project_path: 项目路径（如 "ai-project/fuly-harness"）
        source_branch: 源分支（研发分支）
        target_branch: 目标分支（迭代工作分支）
        title: MR 标题
        description: MR 描述
        reviewer_usernames: 审查人用户名列表（自动查找用户 ID）
        labels: 逗号分隔的标签（如 "enhancement,bug"）

    Returns:
        {
            "success": true,
            "mr": {"iid": 1, "title": "...", "web_url": "...", "state": "opened"},
            "message": "MR 已创建：..."
        }
    """
    return gitlab_tools.create_mr(
        project_path=project_path,
        source_branch=source_branch,
        target_branch=target_branch,
        title=title,
        description=description,
        reviewer_usernames=reviewer_usernames,
        labels=labels,
    )


@mcp.tool()
def gitlab_get_mr(project_path: str, mr_iid: int) -> dict:
    """
    获取 GitLab MR 详情。

    Args:
        project_path: 项目路径
        mr_iid: MR 的内部 ID（在项目中唯一）

    Returns:
        {
            "success": true,
            "mr": {"iid": 1, "title": "...", "state": "opened", "web_url": "..."}
        }
    """
    return gitlab_tools.get_mr(project_path, mr_iid)


@mcp.tool()
def gitlab_list_mrs(
    project_path: str,
    state: str = "opened",
    target_branch: Optional[str] = None,
) -> dict:
    """
    列出 GitLab 项目的 MR。

    Args:
        project_path: 项目路径
        state: 状态过滤（opened/closed/merged/all）
        target_branch: 目标分支过滤

    Returns:
        {
            "success": true,
            "count": 3,
            "mrs": [{"iid": 1, "title": "...", "state": "opened", "web_url": "..."}]
        }
    """
    return gitlab_tools.list_mrs(project_path, state, target_branch)


# ── 低代码平台工具 ───────────────────────────────────────────

@mcp.tool()
def lowcode_ping() -> dict:
    """
    测试低代码平台 API 连接。

    验证 MTS_AUTH_TOKEN 是否有效，API 是否可访问。

    Returns:
        {
            "success": true,
            "message": "低代码平台连接正常",
            "api_url": "http://dev.fj.dtsimple.pro:90/api",
            "authenticated": true
        }
    """
    return lowcode_tools.ping()


@mcp.tool()
def lowcode_login(username: str, password: str) -> dict:
    """
    通过账号密码登录低代码平台，获取认证 Token 并写入 .mcp.json。

    登录成功后，Token 自动写入当前项目的 .mcp.json（MTS_AUTH_TOKEN 字段），
    后续 lowcode_* 工具调用无需再次登录。

    Args:
        username: 登录账号
        password: 登录密码

    Returns:
        {
            "success": true,
            "token": "xxx",
            "username": "账号",
            "message": "登录成功，Token 已写入 .mcp.json"
        }
    """
    login_result = lowcode_tools.login(username, password)

    if not login_result.get("success"):
        return login_result

    token = login_result.get("token", "")
    user_id = login_result.get("user_id", "")
    if not token:
        return {
            "success": False,
            "error": "登录成功但未返回 Token",
        }

    # Token 和 userId 缓存到当前进程内存，失效时重新调用 lowcode_login
    from .lowcode.api import set_runtime_token
    set_runtime_token(token, user_id if user_id else None)

    # 将账号密码写入 .mcp.json，供 MCP Server 重启后自动登录使用
    import json as _json
    import os as _os
    from pathlib import Path as _Path

    mcp_json_path = _Path.cwd() / ".mcp.json"

    if mcp_json_path.exists():
        with open(mcp_json_path, "r", encoding="utf-8") as f:
            mcp_config = _json.load(f)
    else:
        mcp_config = {}

    if "mcpServers" not in mcp_config:
        mcp_config["mcpServers"] = {}

    if "fuly-harness" not in mcp_config["mcpServers"]:
        mcp_config["mcpServers"]["fuly-harness"] = {
            "command": "python",
            "args": ["-m", "mcp_server"],
            "env": {},
        }

    env = mcp_config["mcpServers"]["fuly-harness"].setdefault("env", {})
    env["MTS_USERNAME"] = username
    env["MTS_PASSWORD"] = password
    env.setdefault("MTS_API_BASE_URL", "http://dev.fj.dtsimple.pro:90/api")
    env["MTS_PROJECT_DIR"] = str(_Path.cwd())
    # 保存 user_id 和 token 供后续进程加载
    if user_id:
        env["MTS_USER_ID"] = user_id
    if token:
        env["MTS_AUTH_TOKEN"] = token

    # 确保 FULY_HARNESS_ROOT 也在 env 中
    try:
        from . import core as _core
        env.setdefault("FULY_HARNESS_ROOT", str(_core.get_meta_root()))
    except Exception:
        pass

    with open(mcp_json_path, "w", encoding="utf-8") as f:
        _json.dump(mcp_config, f, indent=2, ensure_ascii=False)

    # 确保 .mcp.json 在 .gitignore 中
    gitignore = _Path.cwd() / ".gitignore"
    if gitignore.exists():
        content = gitignore.read_text(encoding="utf-8")
        if ".mcp.json" not in content:
            sep = "\n" if not content.endswith("\n") else ""
            gitignore.write_text(content + sep + ".mcp.json\n", encoding="utf-8")
    else:
        gitignore.write_text(f"# Claude Code\n.mcp.json\n", encoding="utf-8")

    login_result["message"] = (
        f"登录成功，账号密码和 Token 已写入 {mcp_json_path}，MCP Server 重启后自动加载"
    )
    return login_result


@mcp.tool()
def lowcode_get_page_config(
    page_code: str,
    version: Optional[int] = None,
    client_type: Optional[str] = None,
) -> dict:
    """
    按 pageCode 查询低代码平台页面完整配置。

    返回页面的组件树（areaDTOList）、标题、模板类型、版本号等。

    Args:
        page_code:   页面编码，格式通常为 CF 开头 + 数字（如 CF260526001）
        version:     可选，指定版本号。不传则使用最新版本
        client_type: 可选，端类型（PC/PAD/PDA），不传则自动从 .claude/project-info/01-project-info.md 读取

    Returns:
        {
            "success": true,
            "page_code": "CF260526001",
            "client_type": "PAD",
            "config": { ... }
        }
    """
    return lowcode_tools.get_page_config(page_code, version, client_type)


@mcp.tool()
def lowcode_get_usable_data_modules() -> dict:
    """
    获取可用的业务模块树。

    新建页面时用于选择 dataModuleId。

    Returns:
        {
            "success": true,
            "modules": [ ... ]
        }
    """
    return lowcode_tools.get_usable_data_modules()


@mcp.tool()
def lowcode_list_page_configs(
    page_code: Optional[str] = None,
    page_title: Optional[str] = None,
    client_type: Optional[str] = None,
    template: Optional[str] = None,
    data_module_id: Optional[str] = None,
) -> dict:
    """
    按条件查询已有页面配置列表。

    用于 step4 创建新页面前查重，避免重复创建。

    Args:
        page_code:      可选，按 FC 编码精确匹配
        page_title:     可选，按页面标题过滤
        client_type:    可选，按端类型过滤（PC / PAD / PDA）
        template:       可选，按模板类型过滤（COMPOSITE_PAGE / LIST_PAGE 等）
        data_module_id: 可选，按业务模块 ID 过滤

    Returns:
        {
            "success": true,
            "count": 5,
            "pages": [
                {"page_code": "CF260526001", "page_title": "xxx", "template": "COMPOSITE_PAGE", ...}
            ]
        }
    """
    return lowcode_tools.list_page_configs(
        page_code=page_code,
        page_title=page_title,
        client_type=client_type,
        template=template,
        data_module_id=data_module_id,
    )


@mcp.tool()
def lowcode_get_multi_language(
    lan_key: Optional[str] = None,
    lang: str = "zh-CN",
    client_type: Optional[str] = None,
) -> dict:
    """
    获取多语言翻译数据。

    指定 lan_key 时查询该 Key 的翻译，不指定时返回全量语言包。
    lang 通过 fuly-lang HTTP Header 传递，不通过请求体传递。

    端类型筛选：
    - client_type 指定时，只返回该端类型 + 全局的翻译记录
    - 不指定时返回所有记录

    Args:
        lan_key: 可选，i18n Key（如 c.25100160）。不传返回全量。
        lang:    可选，语言代码（默认 zh-CN）。
        client_type: 可选，端类型（PC/PAD/PDA），从 01-project-info.md 项目概述中获取。

    Returns:
        {
            "success": true,
            "lan_key": "c.25100160",
            "client_type": "PAD",
            "lang": "zhCn",
            "translation": "衣架修改记录"
        }
    """
    return lowcode_tools.get_multi_language(lan_key, lang, client_type)


@mcp.tool()
def lowcode_save_multi_language(
    lan_key: str,
    zh_cn: str,
    client_type: Optional[str] = None,
    en_us: Optional[str] = None,
) -> dict:
    """
    新增或更新多语言翻译。

    执行逻辑：
    1. 查重：若已有 Key 的中文翻译与 zh_cn 相同，则复用该 Key
    2. 查已有：若 lanKey 已存在（如页面创建时自动生成的占位 Key），则更新其翻译
    3. 新建：若 lanKey 不存在，则创建新记录

    强制规范：
    - client_type 决定记录归属的端类型（PC/PAD/PDA），不指定则自动从 .claude/project-info/01-project-info.md 读取
    - 查重范围：当前端类型 + 全局
    - 全局记录只查看，不新建

    写入操作：调用前必须向用户展示操作摘要并获得确认。

    Args:
        lan_key: i18n Key（如 c.25100160）
        zh_cn:   中文翻译
        client_type: 可选，端类型（PC/PAD/PDA），不传则自动从项目文件读取
        en_us:   可选，英文翻译

    Returns:
        {
            "success": true,
            "action": "reused" / "updated" / "created",
            "lan_key": "c.25100160",
            "client_type": "PAD",
            "zh_cn": "衣架修改记录",
            "message": "..."
        }
    """
    return lowcode_tools.save_multi_language(lan_key, zh_cn, en_us, client_type)


@mcp.tool()
def lowcode_get_dict_options(data_type_code: str) -> dict:
    """
    获取指定字典编码的下拉选项数据。

    Args:
        data_type_code: 字典编码

    Returns:
        {
            "success": true,
            "data_type_code": "...",
            "options": [ ... ]
        }
    """
    return lowcode_tools.get_dict_options(data_type_code)


@mcp.tool()
def lowcode_save_page_config(
    page_title: str,
    data_module_id: str,
    area_param_list: list,
    client_type: Optional[str] = None,
    template: str = "COMPOSITE_PAGE",
    json_schema: Optional[str] = None,
    force: bool = False,
) -> dict:
    """
    新增低代码页面配置。pageCode 由后端自动生成。

    ⚠️ 写入操作：调用前必须向用户展示操作摘要并获得确认。
    dataModuleId 可通过 lowcode_get_usable_data_modules 获取。

    自动查重：默认按 pageTitle + clientType 检查是否已存在同名页面，
    发现重复时拒绝创建并返回已有页面信息（防止后端 TooManyResultsException）。
    传入 force=True 可跳过查重。

    Args:
        page_title:      页面标题
        client_type:     可选，端类型（PC/PAD/PDA），不传则自动从项目文件读取
        data_module_id:  业务模块 ID
        area_param_list: 区域参数列表
        template:        模板类型，默认 COMPOSITE_PAGE
        json_schema:     可选，页面级 JSON Schema
        force:           强制创建，跳过查重（默认 False）

    Returns:
        {
            "success": true,
            "result": { ... },
            "message": "页面配置已新增: ..."
        }
    """
    return lowcode_tools.save_page_config(
        page_title=page_title,
        data_module_id=data_module_id,
        area_param_list=area_param_list,
        client_type=client_type,
        template=template,
        json_schema=json_schema,
        force=force,
    )


@mcp.tool()
def lowcode_update_page_config(
    page_code: str,
    page_title: Optional[str] = None,
    area_param_list: Optional[list] = None,
    json_schema: Optional[str] = None,
) -> dict:
    """
    按 pageCode 更新已有低代码页面配置（部分更新）。

    ⚠️ 写入操作：调用前必须向用户展示修改对比并获得确认。
    template 和 clientType 不可修改。

    Args:
        page_code:       页面编码
        page_title:      可选，新标题
        area_param_list: 可选，新区域列表
        json_schema:     可选，新 JSON Schema

    Returns:
        {
            "success": true,
            "result": { ... },
            "message": "页面配置已更新: CF260526001"
        }
    """
    return lowcode_tools.update_page_config(
        page_code=page_code,
        page_title=page_title,
        area_param_list=area_param_list,
        json_schema=json_schema,
    )


@mcp.tool()
def lowcode_save_page_area(
    page_code: str,
    area_code: str,
    area_param: dict,
) -> dict:
    """
    按 pageCode + areaCode 新增或更新单个页面区域。

    ⚠️ 写入操作：调用前必须向用户展示操作摘要并获得确认。
    areaCode 匹配则更新，不匹配则新增。

    Args:
        page_code:  页面编码
        area_code:  区域编码
        area_param: 区域配置参数

    Returns:
        {
            "success": true,
            "result": { ... },
            "message": "区域已保存: CF260526001 / AREA001"
        }
    """
    return lowcode_tools.save_page_area(
        page_code=page_code,
        area_code=area_code,
        area_param=area_param,
    )


# 启动服务器的入口函数
def run():
    """启动 MCP 服务器（使用 stdio 传输）"""
    mcp.run()
