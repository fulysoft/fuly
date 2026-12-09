---
name: update-harness
description: 更新产品管理工作台模板到最新版本
---

# 更新产品管理工作台

## 触发条件

用户调用 `$.update-harness` 或请求"更新产品管理工作台"。

## 前置条件

- 产品管理工作台已通过 `fuly-harness product-manager --platform codex` 初始化
- `AGENTS.md` 已存在
- `.mcp.json` 已存在且包含 fuly-harness MCP Server 配置

## 执行步骤

### 0. 检查 .mcp.json（自动创建）

检查当前项目根目录下是否存在 `.mcp.json` 文件：

```bash
ls -la .mcp.json 2>/dev/null
```

**判断逻辑**：

- ✅ `.mcp.json` 存在且包含 `mcpServers.fuly-harness` 配置 → 继续步骤 1
- ❌ `.mcp.json` 不存在或缺少 fuly-harness 配置 → **直接写入基础配置**后继续步骤 1

> ⚠️ **不要调用 `init_harness` 工具**——该工具不创建 .mcp.json，必须直接写入文件。

确定 fuly-harness 仓库路径：
```bash
echo "${FULY_HARNESS_ROOT:-}"
ls ~/.fuly-harness/mcp_server/server.py 2>/dev/null && echo "$HOME/.fuly-harness"
```

写入基础配置（与 `_inject_mcp_env_vars()` 结构一致）：
```json
{
  "mcpServers": {
    "fuly-harness": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "<fuly-harness 仓库路径>",
      "env": {
        "FULY_HARNESS_ROOT": "<fuly-harness 仓库路径>"
      }
    }
  }
}
```

同时确保 `.mcp.json` 在 `.gitignore` 中。

### 1. 检查凭证配置

读取 `.mcp.json`，检查 `mcpServers.fuly-harness.env` 中的凭证。

缺失的凭证**逐条询问用户**（一次只问一个，等用户输入后再问下一个），直接编辑 `.mcp.json` 合并写入。所有 URL 使用默认值，不询问用户。

**禅道凭证**（ZENTAO_USER + ZENTAO_PASSWORD）：
- 都有值 → 跳过
- 缺失 → `请输入禅道账号：` → `请输入禅道密码：`

**知识库凭证**（KNOWLEDGE_USER + KNOWLEDGE_PASSWORD）：
- 都有值 → 跳过
- 缺失 → `请输入知识库 Git 账号：` → `请输入知识库 Git 密码：`

> ⚠️ 逐条询问，禁止一次性列出所有字段。不依赖 MCP 工具，直接写文件。

### 2. 定位 fuly-harness 仓库

扫描以下路径：

**Windows:**
- `{home}\fuly-harness`
- `{home}\code\fuly-harness`
- `D:\fuly-harness`
- `D:\code\fuly-harness`
- `D:\document\pd-codex`

**Mac:**
- `{home}/fuly-harness`
- `{home}/code/fuly-harness`

验证：目录中存在 `product-manager/codex/AGENTS.md`

未找到 → 询问用户路径。

### 3. 对比并更新文件

逐个对比以下文件（忽略换行符差异），只更新 `.codex/` 内的文件：

| 源文件 | 目标路径 | 说明 |
|--------|---------|------|
| `{fuly-harness}/product-manager/codex/AGENTS.md` | `./AGENTS.md` | 项目级指令 |
| `{fuly-harness}/product-manager/codex/workflow/*.md` | `./.codex/workflow/` | 步骤定义 |
| `{fuly-harness}/product-manager/codex/templates/*.md` | `./.codex/templates/` | 模板 |
| `{fuly-harness}/product-manager/codex/skills/*/SKILL.md` | `./.codex/skills/` | Skills |

**重要**：不触碰项目根目录的 `workflow/`（产出物目录），只更新 `.codex/` 内的文件。

### 4. 输出更新报告

```
═══ 产品管理工作台更新完成 ═══

文件更新（.codex/ 内）:
  ✅ AGENTS.md              已更新 / — 无变化
  ✅ .codex/workflow/*      已更新 / — 无变化
  ✅ .codex/templates/*     已更新 / — 无变化
  ✅ .codex/skills/*        已更新 / — 无变化

产出物（未触碰）:
  • workflow/{REQ-ID}-gap-analysis.md
  • workflow/{REQ-ID}-prd.md

总计: {n} 个文件已更新
```
