---
name: prd-workflow
description: 执行 PRD 工作流，从初稿输入到 PRD 输出
---

# PRD 工作流

## 触发条件

用户调用 `$.prd-workflow` 或请求"开始写 PRD"。

## 前置条件

- 产品管理工作台已初始化（`AGENTS.md` 存在）
- 已明确 REQ-ID 或准备分配新的 REQ-ID
- 已通过 `$.init-harness` 配置 MCP（如需要）

## 工作流概述

```
Step 1: PRD 初稿输入与 Gap 分析
    ↓
Step 2: PRD 输出
```

## 执行步骤

### Step 1: PRD 初稿输入与 Gap 分析

读取 `.codex/workflow/step1-prd-draft-and-gap-analysis.md` 并按步骤执行。

**关键步骤**：
1. 确认初稿来源（禅道 / 用户粘贴 / 本地文件 / 口头需求）
2. 确认知识库 projects 对比基线
3. 收集基础信息（REQ-ID、标题、迭代等）
4. 读取 projects 基线并做 Gap 分析
5. 本地审核（展示 → 修改 → 审核请求）
6. 上传知识库（MCP 自动 / 用户手动）

**产出物**：`workflow/{REQ-ID}-gap-analysis.md`（项目根目录的 workflow/）

### Step 2: PRD 输出

读取 `.codex/workflow/step2-prd-output.md` 并按步骤执行。

**关键步骤**：
1. 读取 Gap 分析定稿
2. 起草 PRD（使用 `.codex/templates/prd-product-manager.md`）
3. 本地审核 PRD
4. 上传知识库

**产出物**：`workflow/{REQ-ID}-prd.md`（项目根目录的 workflow/）

## 路径说明

| 类型 | 路径 | 说明 |
|------|------|------|
| 步骤定义 | `.codex/workflow/step*.md` | 来自 fuly-harness，更新时覆盖 |
| 模板 | `.codex/templates/*.md` | 来自 fuly-harness，更新时覆盖 |
| 产出物 | `workflow/{REQ-ID}-*.md` | 用户工作生成，不会被覆盖 |

## 模板引用

| 模板 | 路径 | 用途 |
|------|------|------|
| Gap 分析 | `.codex/templates/gap-analysis-product-manager.md` | Step 1 输出 |
| PRD | `.codex/templates/prd-product-manager.md` | Step 2 输出 |

## 完成标志

- `workflow/{REQ-ID}-gap-analysis.md` 已生成并上传知识库
- `workflow/{REQ-ID}-prd.md` 已生成并上传知识库
- PRD 已声明 Gap 分析定稿作为同源依据
- 下游岗位可基于知识库 PRD 承接

## 注意事项

- 每个 PRD / REQ-ID 是独立上下文单元
- P0 Gap 必须关闭才能进入 Step 2
- 审核请求必须单独发起，不能自行推断审核结论
- PRD 定稿是下游岗位的唯一正式输入
