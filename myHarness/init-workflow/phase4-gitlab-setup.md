# 通用 Phase 4: GitLab 凭证配置（门禁）

> 本阶段为**强制门禁**：必须提供有效凭证才能继续后续流程，不允许跳过。

---

## 目标

配置 GitLab Private Access Token 到 `.mcp.json`，使后续工作流能够通过 MCP 创建和管理 MR。

---

## 默认地址（直接使用，不询问用户）

```
GitLab 地址: http://git.dtsimple.pro
```

---

## 执行步骤

### Step 4.1: 检查是否已配置

读取 `.mcp.json`，检查 `mcpServers.fuly-harness.env` 中是否**同时**存在以下两个非空字段：
- `GITLAB_BASE_URL`
- `GITLAB_TOKEN`

**两个字段都有值** → 直接进入 Step 4.4 验证
**任一字段缺失或为空** → 进入 Step 4.2（**不可跳过**）

### Step 4.2: 收集 GitLab Token（强制）

> ⛔ **门禁：必须收集到 Token 后才能继续。**
> **禁止给用户选项，只让用户输入。**

```
请输入 GitLab Private Access Token：
```
→ 等待用户输入，记录为 `GITLAB_TOKEN`

> ⚠️ 共 1 条，地址使用默认值 `http://git.dtsimple.pro`，不询问用户。

### Step 4.3: 写入 .mcp.json

将收集到的凭证**直接编辑 `.mcp.json` 文件**，合并到 `mcpServers.fuly-harness.env` 中：

```json
{
  "GITLAB_BASE_URL": "http://git.dtsimple.pro",
  "GITLAB_TOKEN": "<用户输入的 Token>"
}
```

同时确保 `.mcp.json` 在 `.gitignore` 中。

### Step 4.4: 验证配置

如果 fuly-harness MCP Server 已启动，调用验证：
```
调用工具：gitlab_ping()
```

**验证结果处理**：
- ✅ 成功 → Phase 4 门禁通过
- ❌ 认证失败 → 提示"Token 无效"，**重新从 Step 4.2 重新收集**
- ⚠️ MCP Server 未启动 → 跳过验证，凭证已写入文件，后续重启后自动生效

---

## 输出

```
✅ 门禁通过：GitLab 凭证已配置
→ 进入下一阶段
```

---

## 交互原则

1. **只问 Token**: 一次性只需输入一个值，不问地址
2. **不问地址**: 使用默认地址，不向用户询问 URL
3. **禁止选项**: 只让用户输入值，不给选项、不给说明
4. **强制门禁**: 不提供凭证不允许进入下一阶段
5. **验证失败重试**: Token 无效时重新收集
