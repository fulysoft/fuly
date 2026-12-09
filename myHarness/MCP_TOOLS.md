# fuly-harness MCP 工具手册

本文档描述 fuly-harness 统一 MCP Server 提供的所有工具。

该 MCP Server 统一提供三类工具：
1. **Harness 初始化** — 岗位管理、工作流注入、凭证配置
2. **禅道数据查询** — 需求、任务查询
3. **知识库** — 文档读写、版本追溯

---

## 1. 配置

### 1.1 文件职责

初始化后，目标项目的 `.claude/` 目录会生成两个 settings 文件：

| 文件 | 内容 | 是否提交 git |
|------|------|-------------|
| `.claude/settings.json` | 权限配置（Bash、Read 等），来自岗位模板 | ✅ 提交，团队共享 |
| `.mcp.json` | MCP 凭证（密码），由各 `inject_*` 工具写入 | ❌ 私有，自动加入 `.gitignore` |

### 1.2 环境变量

所有工具共用同一个 MCP Server，通过环境变量配置凭证：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `FULY_HARNESS_ROOT` | fuly-harness 仓库路径 | 自动检测 |
| `ZENTAO_BASE_URL` | 禅道地址 | `http://zentao.dtsimple.pro/zentao` |
| `ZENTAO_USER` | 禅道账号 | 无（必填） |
| `ZENTAO_PASSWORD` | 禅道密码 | 无（必填） |
| `KNOWLEDGE_REPO_URL` | 知识库 Git 仓库地址 | `http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git` |
| `KNOWLEDGE_USER` | 知识库 Git 账号 | 无（必填） |
| `KNOWLEDGE_PASSWORD` | 知识库 Git 密码 | 无（必填） |
| `KNOWLEDGE_LOCAL_PATH` | 知识库本地缓存路径 | `~/.fuly-knowledge` |

凭证通过初始化流程（`inject_zentao_mcp` / `inject_knowledge_mcp`）写入目标项目的 `.mcp.json`，不进入 git。

---

## 2. Harness 初始化工具

### `list_roles`

列出所有可用岗位。

**参数**：无

**返回**：
```json
{
  "success": true,
  "roles": [
    {"nameEn": "back-end-engineer", "name": "后端工程师", "version": "1.0.0", "description": "..."},
    {"nameEn": "front-end-engineer", "name": "前端工程师", "version": "1.0.0", "description": "..."}
  ],
  "repo_root": "/path/to/fuly-harness"
}
```

---

### `get_role_info`

获取岗位详细信息。

**参数**：
- `role`（必填）：岗位标识，如 `"back-end-engineer"`

**返回**：
```json
{
  "success": true,
  "role": "back-end-engineer",
  "meta": {"nameEn": "back-end-engineer", "name": "后端工程师", "version": "1.0.0"},
  "has_workflow": true,
  "workflow_files": [{"name": "phase1-confirm.md", "title": "..."}],
  "template_files": [{"name": "01-project-info.md", "title": "..."}]
}
```

---

### `get_workflow_phases`

获取岗位工作流阶段列表。

**参数**：
- `role`（必填）：岗位标识，如 `"back-end-engineer"`

**返回**：
```json
{
  "success": true,
  "role": "back-end-engineer",
  "phases": [
    {"title": "Phase 1: 项目确认", "file": "/path/to/phase1-confirm.md"}
  ]
}
```

---

### `read_workflow_file`

读取工作流文件内容。

**参数**：
- `role`（必填）：岗位标识
- `filename`（必填）：文件名，如 `"master.md"`、`"phase1-confirm.md"`、`"templates/01-project-info.md"`

**返回**：
```json
{
  "success": true,
  "role": "back-end-engineer",
  "filename": "phase1-confirm.md",
  "content": "..."
}
```

---

### `init_harness`

初始化项目工作流配置。将工作流配置注入目标项目，并生成以下文件：
- `CLAUDE.md` — 工作流入口
- `.claude/commands/init-harness.md` — 自定义命令（临时，初始化完成后删除）
- `.claude/settings.json` — 权限配置（从岗位模板复制，**可提交 git，团队共享**）

同时将 `.mcp.json` 追加到 `.gitignore`（防止后续凭证写入时泄漏）。

**参数**：
- `role`（必填）：岗位标识，如 `"back-end-engineer"`
- `path`（可选）：目标项目路径，默认为当前工作目录

**返回**：
```json
{
  "success": true,
  "role": "back-end-engineer",
  "role_name": "后端工程师",
  "target_dir": "/path/to/project",
  "master_path": "/path/to/master.md",
  "files_written": ["CLAUDE.md", ".claude/commands/init-harness.md", ".claude/settings.json"],
  "warnings": [],
  "message": "已为 /path/to/project 注入 后端工程师 工作流配置"
}
```

---

### `update_templates`

更新本地模板缓存，从远程仓库拉取最新的 fuly-harness 模板。

**参数**：无

**返回**：
```json
{
  "success": true,
  "message": "模板已更新到最新版本",
  "cache_dir": "~/.fuly-harness"
}
```

---

### `inject_zentao_mcp`

将禅道凭证写入目标项目的 `.mcp.json`（**私有文件，不提交 git**）。幂等行为：已有凭证时跳过，不覆盖。同时确保 `.mcp.json` 在 `.gitignore` 中。

**参数**：
- `zentao_user`（必填）：禅道账号
- `zentao_password`（必填）：禅道密码
- `zentao_base_url`（可选）：禅道地址，默认 `http://zentao.dtsimple.pro/zentao`
- `path`（可选）：目标项目路径

**返回**：
```json
{
  "success": true,
  "action": "created",
  "file_path": "/path/to/.mcp.json",
  "message": "禅道凭证已创建到 ..."
}
```

---

### `inject_knowledge_mcp`

将知识库 Git 凭证写入目标项目的 `.mcp.json`（**私有文件，不提交 git**）。幂等行为：已有凭证时跳过，不覆盖。同时确保 `.mcp.json` 在 `.gitignore` 中。

**参数**：
- `knowledge_user`（必填）：Git 账号
- `knowledge_password`（必填）：Git 密码
- `knowledge_repo_url`（可选）：知识库仓库地址，默认 `http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git`
- `path`（可选）：目标项目路径

**返回**：
```json
{
  "success": true,
  "action": "created",
  "file_path": "/path/to/.mcp.json",
  "message": "知识库凭证已创建到 ..."
}
```

---

## 3. 禅道数据查询工具

### `zentao_ping`

测试禅道 API 连接，验证凭证是否正确。

**参数**：无

**返回**：
```json
{
  "success": true,
  "message": "禅道连接正常",
  "zentao_url": "http://zentao.dtsimple.pro/zentao",
  "user": "账号",
  "authenticated": true
}
```

---

### `zentao_get_story`

获取禅道需求详情。

**参数**：
- `story_id`（必填）：需求 ID，如 `123`
- `product_id`（可选）：产品 ID，如不指定则尝试自动查找

**返回**：
```json
{
  "success": true,
  "story_id": 123,
  "story": {
    "id": 123,
    "title": "需求标题",
    "spec": "需求描述",
    "verify": "验收标准",
    "pri": 1,
    "status": "active"
  },
  "message": "成功获取需求 #123: 需求标题"
}
```

---

### `zentao_search_stories`

根据关键词搜索禅道需求。

**参数**：
- `keyword`（必填）：搜索关键词
- `product_id`（可选）：产品 ID，限定搜索范围
- `limit`（可选）：返回结果数量，默认 `10`

**返回**：
```json
{
  "success": true,
  "keyword": "登录",
  "count": 3,
  "stories": [
    {"id": 123, "title": "用户登录", "status": "active", "pri": 1}
  ]
}
```

---

### `zentao_get_task`

获取禅道任务详情。

**参数**：
- `task_id`（必填）：任务 ID

**返回**：
```json
{
  "success": true,
  "task_id": 456,
  "task": {"id": 456, "name": "任务名称", "status": "doing", ...},
  "message": "成功获取任务 #456: 任务名称"
}
```

---

### `zentao_create_bug`

在禅道创建 Bug，并关联到指定需求。

**参数**：
- `story_id`（必填）：关联的需求 ID
- `title`（必填）：Bug 标题
- `product_id`（可选）：产品 ID，不填则从需求自动获取
- `steps`（可选）：重现步骤，支持 HTML 格式
- `severity`（可选）：严重程度 1-4，默认 3（1=致命 2=严重 3=一般 4=轻微）
- `pri`（可选）：优先级 1-4，默认 3（1=紧急 2=高 3=中 4=低）
- `assigned_to`（可选）：指派给的禅道账号
- `project`（可选）：项目 ID，不填则从需求自动获取
- `execution`（可选）：执行 ID，不填则从需求自动获取

**返回**：
```json
{
  "success": true,
  "bug_id": 456,
  "bug": {"id": 456, "title": "...", "status": "active", ...},
  "story_id": 123,
  "message": "成功创建 Bug #456，已关联需求 #123：标题"
}
```

---

### `zentao_get_bug`

获取禅道 Bug 详情。

**参数**：
- `bug_id`（必填）：Bug ID
- `product_id`（可选）：产品 ID，开源版查询失败时建议补充

**返回**：
```json
{
  "success": true,
  "bug_id": 456,
  "bug": {
    "id": 456,
    "title": "Bug 标题",
    "status": "active",
    "severity": 3,
    "pri": 3,
    "story": 123,
    "steps": "重现步骤",
    "assignedTo": "admin",
    "resolution": ""
  },
  "message": "成功获取 Bug #456: Bug 标题"
}
```

---

### `zentao_list_bugs_by_story`

根据需求 ID 查询关联的 Bug 列表。

**参数**：
- `story_id`（必填）：需求 ID
- `product_id`（可选）：产品 ID，推荐填写以提高成功率
- `limit`（可选）：返回数量限制，默认 50

**返回**：
```json
{
  "success": true,
  "story_id": 123,
  "product_id": 1,
  "count": 5,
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
    }
  ],
  "message": "需求 #123 共有 5 个 Bug"
}
```

---

### `zentao_update_bug` ⭐ 新增

更新禅道 Bug 状态（关闭 / 解决 / 激活）。

**参数**：
- `bug_id`（必填）：Bug ID
- `status`（可选）：新状态 — `"resolved"` / `"closed"` / `"active"`
- `resolution`（可选）：解决方案 — `"fixed"` / `"notrepro"` / `"duplicate"` / `"bydesign"` / `"willnotfix"` / `"postponed"`
- `comment`（可选）：备注说明，如 `"回归验证通过，2026-07-28"`
- `assigned_to`（可选）：重新指派的禅道账号
- `severity`（可选）：修改严重程度 1-4（0 表示不修改）
- `pri`（可选）：修改优先级 1-4（0 表示不修改）
- `product_id`（可选）：产品 ID，部分禅道版本需要

**返回**：
```json
{
  "success": true,
  "bug_id": 456,
  "bug": {"id": 456, "title": "...", "status": "closed", "resolution": "fixed"},
  "message": "Bug #456 已更新：状态→closed, 解决方案→fixed"
}
```

**典型用法**：
```
# 回归验证通过 → 关闭 Bug
zentao_update_bug(bug_id=456, status="closed", resolution="fixed",
                 comment="回归验证通过，2026-07-28")

# 开发修复完成 → 标记已解决，指派 QA 验证
zentao_update_bug(bug_id=456, status="resolved", resolution="fixed",
                 assigned_to="qa_account")

# 验证不通过 → 重新打开
zentao_update_bug(bug_id=456, status="active",
                 comment="回归验证失败，需重新修复")
```

---

## 4. 知识库工具

### `knowledge_ping`

测试知识库仓库连接。自动 clone（首次）或 pull（后续）本地仓库。

**参数**：无

**返回**：
```json
{
  "success": true,
  "message": "知识库连接正常",
  "repo_url": "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git",
  "local_path": "~/.fuly-knowledge",
  "up_to_date": true,
  "latest_commit": {"hash": "abc...", "date": "2026-07-03T10:00:00", "message": "..."}
}
```

---

### `knowledge_get_doc`

获取知识库文档内容（frontmatter 元数据 + 正文）。

**参数**：
- `doc_path`（必填）：文档相对路径，如 `"features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md"`

**返回**：
```json
{
  "success": true,
  "path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
  "filename": "REQ001_prd_用户登录_v1.0.md",
  "requirement_id": "REQ001",
  "doc_type": "prd",
  "role": "product-manager",
  "version": "v1.0",
  "frontmatter": {"title": "用户登录功能需求文档", "version": "v1.0", "author": "张三", "status": "approved"},
  "body": "# 正文内容..."
}
```

---

### `knowledge_list_requirements`

列出某个迭代版本下的所有需求。

**参数**：
- `iteration`（必填）：迭代版本号，如 `"v1.0"`

**返回**：
```json
{
  "success": true,
  "iteration": "v1.0",
  "count": 2,
  "requirements": [
    {"requirement_id": "REQ001", "title": "用户登录", "doc_count": 3},
    {"requirement_id": "REQ002", "title": "用户注册", "doc_count": 2}
  ]
}
```

---

### `knowledge_get_requirement`

获取某个需求的全部文档（PRD、Gap 分析、技术文档等）。

**参数**：
- `requirement_id`（必填）：需求 ID，如 `"REQ001"`
- `iteration`（可选）：迭代版本，不指定则搜索所有迭代

**返回**：
```json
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
    {
      "path": "features/v1.0/REQ001/REQ001_gap-analysis-back-end_demo-server_v1.0.md",
      "doc_type": "gap-analysis",
      "role": "back-end-engineer",
      "version": "v1.0",
      "title": "用户登录功能 - 后端Gap分析",
      "author": "李四",
      "status": "completed"
    }
  ],
  "message": "找到需求 REQ001，共 2 篇文档"
}
```

---

### `knowledge_trace_upstream`

追溯某个文档的上游依赖（它基于哪些文档写的）。读取文档 frontmatter 中的 `input_docs` 字段。

**参数**：
- `doc_path`（必填）：文档相对路径

**返回**：
```json
{
  "success": true,
  "doc_path": "features/v1.0/REQ001/REQ001_tech-doc-back-end_demo-server_v1.0.md",
  "upstream": [
    {"path": "REQ001_prd_用户登录_v1.0.md", "version": "v1.0"}
  ],
  "count": 1,
  "message": "文档 REQ001_tech-doc-back-end_demo-server_v1.0.md 引用了 1 篇上游文档"
}
```

---

### `knowledge_trace_downstream`

追溯引用了某个文档的下游文档（哪些文档基于它写的）。扫描其他文档的 `input_docs` 字段。

**参数**：
- `doc_path`（必填）：文档相对路径
- `scope`（可选）：搜索范围。`"requirement"`（默认，仅同需求目录）或 `"repo"`（全仓库）

**返回**：
```json
{
  "success": true,
  "doc_path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
  "scope": "requirement",
  "downstream": [
    {
      "path": "features/v1.0/REQ001/REQ001_gap-analysis-back-end_demo-server_v1.0.md",
      "doc_type": "gap-analysis",
      "role": "back-end-engineer",
      "version": "v1.0",
      "title": "用户登录功能 - 后端Gap分析"
    },
    {
      "path": "features/v1.0/REQ001/REQ001_tech-doc-back-end_demo-server_v1.0.md",
      "doc_type": "tech-doc",
      "role": "back-end-engineer",
      "version": "v1.0",
      "title": "用户登录功能 - 后端技术文档"
    }
  ],
  "count": 2,
  "message": "找到 2 篇下游文档引用了 REQ001_prd_用户登录_v1.0.md"
}
```

---

### `knowledge_list_versions`

列出某个需求下指定类型的所有版本文档，跨迭代版本搜索。

**参数**：
- `requirement_id`（必填）：需求 ID，如 `"REQ001"`
- `doc_type`（可选）：文档类型过滤，如 `"prd"`、`"gap-analysis"`、`"tech-doc"`

**返回**：
```json
{
  "success": true,
  "requirement_id": "REQ001",
  "doc_type": "prd",
  "versions": [
    {
      "path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
      "version": "v1.0",
      "iteration": "v1.0",
      "doc_type": "prd",
      "role": "product-manager",
      "title": "用户登录功能需求文档",
      "author": "张三",
      "updated": "2026-07-01"
    },
    {
      "path": "features/v1.0/REQ001/REQ001_prd_用户登录_v1.1.md",
      "version": "v1.1",
      "iteration": "v1.0",
      "doc_type": "prd",
      "role": "product-manager",
      "title": "用户登录功能需求文档",
      "author": "张三",
      "updated": "2026-07-05"
    }
  ],
  "count": 2
}
```

---

### `knowledge_write_doc`

在知识库中写入一篇文档。自动按同源机制规范生成文件名、拼接 frontmatter，写入对应目录，并执行 git commit + push。

**参数**：
- `requirement_id`（必填）：需求 ID，如 `"REQ001"` 或 `"3908"`（自动去掉 `REQ-` 前缀）
- `iteration`（必填）：迭代版本，如 `"3.3.3"`
- `role`（必填）：岗位标识，如 `"back-end"`、`"product-manager"`
- `doc_type`（必填）：文档类型，如 `"gap-analysis"`、`"tech-doc"`、`"prd"`
- `version`（必填）：文档版本，如 `"v1.0"`
- `content`（必填）：文档正文（不含 frontmatter，frontmatter 自动生成）
- `input_docs`（可选）：引用的上游文档，如 `[{"path": "3908_prd_用户登录_v1.0.md", "version": "v1.0"}]`
- `commit_message`（可选）：git commit 信息，为空时自动生成
- `title`（可选）：文档标题，写入 frontmatter
- `author`（可选）：作者，写入 frontmatter
- `server_name`（后端文档必填）：服务名称，如 `"mes-production-sewing"`、`"ims-server"`。非后端文档无需传。
- `desc`（PRD 文档必填）：文档描述，如 `"用户登录"`。非 PRD 文档无需传。

**行为**：
1. 拉取最新仓库（pull）
2. 确保需求目录 `features/{iteration}/{requirement_id}/` 存在（REQ- 前缀已去除）
3. 按角色 / 文档类型生成文件名（详见下方命名规范）
4. **单一版本原则**：删除同类型旧版本文件（相同 `doc_type` + `role` + `server_name`，不同 `version`）
5. 拼接 frontmatter（title / version / author / created / updated / status / input_docs）
6. 写入文件
7. `git add` → `git commit` → `git push`

**返回**：
```json
{
  "success": true,
  "doc_path": "features/3.3.3/3908/3908_gap-analysis-back-end_ims-server_v1.0.md",
  "filename": "3908_gap-analysis-back-end_ims-server_v1.0.md",
  "commit_hash": "abc123...",
  "superseded": ["3908_gap-analysis-back-end_ims-server_v0.9.md"],
  "message": "已写入并推送文档：3908_gap-analysis-back-end_ims-server_v1.0.md，替换 1 个旧版本"
}
```

**文件命名规范**（主分隔符为 `_`，段内用 `-` 连接）：

| 角色 | 文件定义 | 命名规则 | 示例 |
|------|----------|----------|------|
| 产品经理 | Gap 分析 | `{REQ-ID}_gap-analysis-product-manager_{version}.md` | `3908_gap-analysis-product-manager_v1.0.md` |
| 产品经理 | PRD 文档 | `{REQ-ID}_prd_{desc}_{version}.md` | `3908_prd_用户登录_v1.0.md` |
| 后端工程师 | Gap 分析 | `{REQ-ID}_gap-analysis-back-end_{server-name}_{version}.md` | `3908_gap-analysis-back-end_ims-server_v1.0.md` |
| 后端工程师 | 技术文档 | `{REQ-ID}_tech-doc-back-end_{server-name}_{version}.md` | `3908_tech-doc-back-end_ims-server_v1.0.md` |

---

## 5. GitLab 工具

### 配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `GITLAB_BASE_URL` | GitLab 地址 | `http://git.dtsimple.pro` |
| `GITLAB_TOKEN` | GitLab Private Access Token | 无（必填） |

凭证通过初始化流程的 `inject_gitlab_mcp` 工具写入 `.mcp.json`。

---

### `gitlab_ping`

测试 GitLab 连接，验证 Token 是否有效。

**参数**：无

**返回**：
```json
{
  "success": true,
  "message": "GitLab 连接正常",
  "gitlab_url": "http://git.dtsimple.pro",
  "user": {"id": 1, "username": "zhangsan", "name": "张三", "email": "..."}
}
```

---

### `gitlab_search_project`

搜索 GitLab 项目。

**参数**：
- `keyword`（必填）：搜索关键词

**返回**：
```json
{
  "success": true,
  "keyword": "fuly-harness",
  "count": 1,
  "projects": [
    {"id": 123, "path_with_namespace": "ai-project/fuly-harness", "name": "fuly-harness", "web_url": "..."}
  ]
}
```

---

### `gitlab_get_project`

通过路径获取 GitLab 项目信息。

**参数**：
- `project_path`（必填）：项目路径，如 `"ai-project/fuly-harness"`

**返回**：
```json
{
  "success": true,
  "project_path": "ai-project/fuly-harness",
  "project": {"id": 123, "path_with_namespace": "...", "default_branch": "main", "web_url": "..."}
}
```

---

### `gitlab_search_user`

搜索 GitLab 用户。

**参数**：
- `username`（必填）：用户名

**返回**：
```json
{
  "success": true,
  "username": "zhangsan",
  "count": 1,
  "users": [
    {"id": 42, "username": "zhangsan", "name": "张三", "state": "active"}
  ]
}
```

---

### `gitlab_create_mr`

在 GitLab 创建合并请求（MR）。

**参数**：
- `project_path`（必填）：项目路径，如 `"ai-project/fuly-harness"`
- `source_branch`（必填）：源分支（研发分支）
- `target_branch`（必填）：目标分支（迭代工作分支）
- `title`（必填）：MR 标题
- `description`（可选）：MR 描述
- `reviewer_usernames`（可选）：审查人用户名列表，如 `["zhangsan", "lisi"]`
- `labels`（可选）：逗号分隔的标签，如 `"enhancement,bug"`

**返回**：
```json
{
  "success": true,
  "project_path": "ai-project/fuly-harness",
  "mr": {
    "iid": 42,
    "title": "feat(order): add order creation endpoint",
    "state": "opened",
    "web_url": "http://git.dtsimple.pro/ai-project/fuly-harness/-/merge_requests/42",
    "source_branch": "feature/v1.0/REQ001-zhangsan-add-invoice",
    "target_branch": "feature/v1.0/work"
  },
  "message": "MR 已创建：http://..."
}
```

---

### `gitlab_get_mr`

获取 MR 详情。

**参数**：
- `project_path`（必填）：项目路径
- `mr_iid`（必填）：MR 的内部 ID（在项目中唯一）

**返回**：
```json
{
  "success": true,
  "mr": {
    "iid": 42,
    "title": "...",
    "state": "opened",
    "web_url": "...",
    "source_branch": "...",
    "target_branch": "...",
    "author": "zhangsan",
    "reviewers": ["lisi"],
    "created_at": "...",
    "updated_at": "..."
  }
}
```

---

### `gitlab_list_mrs`

列出 GitLab 项目的 MR。

**参数**：
- `project_path`（必填）：项目路径
- `state`（可选）：状态过滤，`"opened"` / `"closed"` / `"merged"` / `"all"`，默认 `"opened"`
- `target_branch`（可选）：目标分支过滤

**返回**：
```json
{
  "success": true,
  "project_path": "ai-project/fuly-harness",
  "state": "opened",
  "count": 3,
  "mrs": [
    {"iid": 42, "title": "...", "state": "opened", "web_url": "..."}
  ]
}
```

---

## 6. 典型使用场景

### 场景 1：初始化项目

```
list_roles()                          → 查看有哪些岗位
init_harness(role="back-end-engineer") → 注入工作流到当前项目
inject_zentao_mcp(...)                 → 配置禅道凭证
inject_knowledge_mcp(...)              → 配置知识库凭证
```

### 场景 2：后端工程师接到需求后查阅知识库

```
knowledge_get_requirement("REQ001", "v1.0")
  → 获取 PRD、Gap 分析、技术文档列表

knowledge_get_doc("features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md")
  → 阅读 PRD 全文

knowledge_trace_upstream("features/v1.0/REQ001/REQ001_tech-doc-back-end_demo-server_v1.0.md")
  → 查看技术文档依赖了哪版 PRD
```

### 场景 3：写完文档后提交到知识库

```
knowledge_write_doc(
    requirement_id="REQ001",
    iteration="v1.0",
    role="back-end-engineer",
    doc_type="gap-analysis",
    server_name="ims-server",
    version="v1.0",
    title="用户登录功能 - 后端Gap分析",
    author="李四",
    input_docs=[{"path": "REQ001_prd_用户登录_v1.0.md", "version": "v1.0"}],
    content="# Gap 分析\n..."
)
```

### 场景 4：PRD 升级版本后检查影响范围

```
knowledge_trace_downstream(
    "features/v1.0/REQ001/REQ001_prd_用户登录_v1.0.md",
    scope="requirement"
)
  → 查看所有引用了这版 PRD 的下游文档，评估版本升级影响
```

### 场景 5：Code Review 通过后提交 MR

```
# 1. 确认 GitLab 连接正常
gitlab_ping()

# 2. 查找审查人的 GitLab 用户 ID
gitlab_search_user(username="lisi")

# 3. 通过 GitLab MCP 创建 MR
gitlab_create_mr(
    project_path="ai-project/fuly-wms",
    source_branch="feature/v1.0/REQ001-zhangsan-add-invoice",
    target_branch="feature/v1.0/work",
    title="feat(invoice): add invoice creation endpoint",
    description="...",
    reviewer_usernames=["lisi"],
    labels="enhancement"
)

# 4. 跟踪 MR 状态
gitlab_get_mr(project_path="ai-project/fuly-wms", mr_iid=42)
```
