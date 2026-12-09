# 通用 Phase 0: .mcp.json 前置检查与自动创建

> 本阶段目标：确保目标项目已存在有效的 .mcp.json 配置文件。
> 适用范围：`/update-harness` 命令的前置步骤；`/init-harness` 跳过本阶段。

---

## 目标

在执行 `/update-harness` 之前，校验目标项目根目录下存在 `.mcp.json`，且其中包含 `fuly-harness` MCP Server 基础配置。

**缺失时直接自动创建，与 /init-harness 的创建方式保持一致。**

---

## 执行步骤

### Step 0.1: 检查 .mcp.json 是否存在

```bash
ls -la .mcp.json 2>/dev/null
```

- ✅ 存在 → 进入 Step 0.2
- ❌ 不存在 → **执行 Step 0.3 自动创建**

### Step 0.2: 检查 fuly-harness MCP Server 配置

```bash
cat .mcp.json 2>/dev/null | python -c "
import sys, json
config = json.load(sys.stdin)
harness = config.get('mcpServers', {}).get('fuly-harness', {})
print('OK' if harness.get('command') else 'MISSING')
"
```

- ✅ 配置存在 → Phase 0 完成
- ❌ 配置缺失 → **执行 Step 0.3 自动补充**

### Step 0.3: 自动创建/补充 .mcp.json

> ⚠️ **不要调用 `init_harness` 工具**——该工具创建的是 CLAUDE.md 和 commands 文件，不会创建 .mcp.json。
> 必须直接写入文件，确保结构与 `_inject_mcp_env_vars()` 一致。

**确定 fuly-harness 仓库路径**（按顺序尝试）：
```bash
# 1. 环境变量
echo "${FULY_HARNESS_ROOT:-}"
# 2. 缓存目录
ls ~/.fuly-harness/mcp_server/server.py 2>/dev/null && echo "$HOME/.fuly-harness"
```

**直接写入 .mcp.json**（如文件已存在，合并到现有内容中）：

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

> **说明**：此处只写入基础配置（command + args + cwd + FULY_HARNESS_ROOT）。
> 凭证（ZENTAO_*、KNOWLEDGE_*、GITLAB_*）由后续 Phase P2/P3/P4 通过
> `inject_zentao_mcp` / `inject_knowledge_mcp` / `inject_gitlab_mcp` 工具合并写入，
> 与 /init-harness 的创建流程完全一致。

**同时确保 `.mcp.json` 在 `.gitignore` 中**：
```bash
grep -qxF '.mcp.json' .gitignore 2>/dev/null || echo '.mcp.json' >> .gitignore
```

### Step 0.4: 验证

```bash
cat .mcp.json
```

确认 `mcpServers.fuly-harness` 配置存在。

---

## 与 /init-harness 的一致性

| 步骤 | /init-harness | /update-harness |
|------|--------------|----------------|
| Phase P0 | 跳过 | 检查 .mcp.json，缺失则直接写入基础配置 |
| Phase P2 | `inject_zentao_mcp` → `_inject_mcp_env_vars()` → 创建或合并 .mcp.json | 同左 |
| Phase P3 | `inject_knowledge_mcp` → `_inject_mcp_env_vars()` → 合并到 .mcp.json | 同左 |
| Phase P4 | `inject_gitlab_mcp` → `_inject_mcp_env_vars()` → 合并到 .mcp.json | 同左 |

**最终产出的 .mcp.json 结构完全一致**，都经过 `_inject_mcp_env_vars()` 的同一代码路径。

---

## 交互原则

1. **自动创建优先**：缺失时直接写入，不打断用户流程
2. **不验证凭证有效性**：Phase 0 只确保 MCP Server 基础配置存在，凭证由 P2/P3/P4 负责
3. **幂等操作**：已存在则跳过，不覆盖用户已有配置
4. **结构一致**：创建的 .mcp.json 必须与 `_inject_mcp_env_vars()` 的输出结构一致
