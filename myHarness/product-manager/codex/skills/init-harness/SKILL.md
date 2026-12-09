---
name: init-harness
description: 初始化产品管理工作台，配置 MCP 和基础文件
---

# 初始化产品管理工作台

## 触发条件

用户调用 `$.init-harness` 或请求"初始化产品管理工作台"。

## 前置条件

已通过 `fuly-harness product-manager --platform codex` 完成基础初始化：
- `AGENTS.md` 已存在
- `.codex/workflow/` 已存在
- `.codex/templates/` 已存在
- `.codex/skills/` 已存在

## 执行步骤

### 1. 检查当前状态

- 检查 `AGENTS.md` 是否已存在
- 检查 `.codex/workflow/` 和 `.codex/templates/` 是否存在
- 检查 `.mcp.json` 是否已配置

如果基础文件不存在，提示用户先执行：
```
fuly-harness product-manager --platform codex
```

### 2. 定位 fuly-harness 仓库

扫描以下路径查找 fuly-harness 仓库（MCP 服务器位于此）：

**Windows:**
- `{home}\fuly-harness`
- `{home}\code\fuly-harness`
- `D:\fuly-harness`
- `D:\code\fuly-harness`
- `D:\document\pd-codex`

**Mac:**
- `{home}/fuly-harness`
- `{home}/code/fuly-harness`

验证：目录中存在 `mcp_server/server.py`

未找到 → 询问用户 fuly-harness 仓库路径。

### 3. 配置 MCP（如未配置）

> ⛔ **门禁：逐条询问，每条等用户输入后再问下一条。禁止一次性列出所有字段，禁止给用户选项，禁止"跳过"。**
> **所有 URL 使用默认值，不询问用户。**

**依次执行以下交互**（每条单独问，等用户回答后再问下一条）：

**第 1 条**：`请输入禅道账号：` → 记录为 ZENTAO_USER
**第 2 条**：`请输入禅道密码：` → 记录为 ZENTAO_PASSWORD
**第 3 条**：`请输入知识库 Git 账号：` → 记录为 KNOWLEDGE_USER
**第 4 条**：`请输入知识库 Git 密码：` → 记录为 KNOWLEDGE_PASSWORD

写入 `.mcp.json`（指向 fuly-harness 的 Python MCP 服务器）：

```json
{
  "mcpServers": {
    "fuly-harness": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "{fuly-harness-path}",
      "env": {
        "FULY_HARNESS_ROOT": "{fuly-harness-path}",
        "ZENTAO_BASE_URL": "http://zentao.dtsimple.pro/zentao",
        "ZENTAO_USER": "{user-input}",
        "ZENTAO_PASSWORD": "{user-input}",
        "KNOWLEDGE_USER": "{user-input}",
        "KNOWLEDGE_PASSWORD": "{user-input}",
        "KNOWLEDGE_REPO_URL": "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git"
      }
    }
  }
}
```

**重要**：
- `command` 是 `python`（不是 `npx`）
- `args` 是 `["-m", "mcp_server"]`
- `cwd` 是 fuly-harness 仓库路径

### 4. 输出完成报告

```
═══ 产品管理工作台初始化完成 ═══

已配置：
  ✅ AGENTS.md
  ✅ .codex/workflow/
  ✅ .codex/templates/
  ✅ .codex/skills/
  ✅ workflow/（产出物目录）
  ✅ .mcp.json（fuly-harness MCP 服务器）

MCP 服务器：
  • 位置: {fuly-harness-path}
  • 启动命令: python -m mcp_server

⚠️ 重要：请重新加载 Codex 工作区以加载 MCP 配置

下一步：
  1. 重新加载 Codex 工作区
  2. 输入 $.prd-workflow 开始 PRD 工作流
```
