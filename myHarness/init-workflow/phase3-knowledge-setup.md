# 通用 Phase 3: 知识库凭证配置（门禁）

> 本阶段为**强制门禁**：必须提供有效凭证才能继续后续流程，不允许跳过。

---

## 目标

配置知识库 Git 凭证到 `.mcp.json`，使后续工作流能够从知识库读写文档和追溯版本。

---

## 默认地址（直接使用，不询问用户）

```
知识库仓库: http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git
```

---

## 执行步骤

### Step 3.1: 检查是否已配置

读取 `.mcp.json`，检查 `mcpServers.fuly-harness.env` 中是否**同时**存在以下两个非空字段：
- `KNOWLEDGE_USER`
- `KNOWLEDGE_PASSWORD`

**两个字段都有值** → 直接进入 Step 3.4 验证
**任一字段缺失或为空** → 进入 Step 3.2（**不可跳过**）

### Step 3.2: 逐条收集知识库凭证（强制）

> ⛔ **门禁：必须收集到凭证后才能继续。逐条询问，每条等用户输入后再问下一条。**
> **禁止一次性列出所有字段让用户填写，禁止给用户选项。**

**依次执行以下交互**（每条单独问，等用户回答后再问下一条）：

**第 1 条**：
```
请输入知识库 Git 账号：
```
→ 等待用户输入，记录为 `KNOWLEDGE_USER`

**第 2 条**：
```
请输入知识库 Git 密码：
```
→ 等待用户输入，记录为 `KNOWLEDGE_PASSWORD`

> ⚠️ 共 2 条，仓库地址使用默认值，不询问用户。

### Step 3.3: 写入 .mcp.json

将收集到的凭证**直接编辑 `.mcp.json` 文件**，合并到 `mcpServers.fuly-harness.env` 中：

```json
{
  "KNOWLEDGE_REPO_URL": "http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git",
  "KNOWLEDGE_USER": "<用户输入的账号>",
  "KNOWLEDGE_PASSWORD": "<用户输入的密码>"
}
```

同时确保 `.mcp.json` 在 `.gitignore` 中。

### Step 3.4: 验证配置

如果 fuly-harness MCP Server 已启动，调用验证：
```
调用工具：knowledge_ping()
```

**验证结果处理**：
- ✅ 成功 → Phase 3 门禁通过
- ❌ 认证失败 → 提示"账号或密码错误"，**重新从 Step 3.2 第 1 条开始重新收集**
- ⚠️ MCP Server 未启动 → 跳过验证，凭证已写入文件，后续重启后自动生效

---

## 输出

```
✅ 门禁通过：知识库凭证已配置
→ 进入下一阶段
```

---

## 交互原则

1. **逐条询问**: 一次只问一个字段，等用户输入后再问下一个
2. **不问地址**: 使用默认仓库地址，不向用户询问 URL
3. **禁止选项**: 只让用户输入值，不给选项、不给模板
4. **强制门禁**: 不提供凭证不允许进入下一阶段
5. **验证失败重试**: 凭证无效时从头重新逐条收集
