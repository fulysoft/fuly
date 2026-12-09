# 产品经理 — 工作流

> 返回角色主页: [README.md](README.md)

本角色是产品经理的完整工作流入口，覆盖 PRD 初稿输入与 Gap 分析、PRD 输出、审核上传知识库和下游交付。

---

## 命令说明

| 命令 | 执行阶段 | 适用场景 |
|------|---------|---------|
| `/init-harness` | 前置通用 → **岗位 update-phase** → 后置通用 | 首次接入项目，只配置通用能力并同步产品经理 workflow/ 与 templates/ |
| `/update-harness` | **前置 P0（.mcp.json 检查）** → 前置通用 → **岗位 update-phase** → 后置通用 | 已初始化过项目，只需更新 workflow/ 和 templates/ |

> 产品经理初始化不扫描特定项目文件，也不生成 `.claude/project-info/`。产品经理相关规则统一体现在 `workflow/` 和 `templates/` 中。

---

## 流程总览

```text
┌─────────────────────────────────────────────────────────────────┐
│                    产品经理工作流                                  │
├─────────────────────────────────────────────────────────────────┤
│  /update-harness 专属前置检查                                     │
│  ┌──────────┐                                                  │
│  │ 前置 P0  │  ← 仅 /update-harness 执行                        │
│  │ .mcp.json│    校验 .mcp.json 存在且有基础配置                  │
│  │ 前置检查 │    ❌ 缺失则自动创建，不阻塞                        │
│  └──────────┘                                                  │
│        ↓                                                        │
│  前置通用阶段（init-workflow/）                                    │
│  项目确认 → 禅道凭证 → 知识库凭证                                  │
│        ↓                                                        │
│  岗位 update-phase（/init-harness 和 /update-harness 均执行）       │
│  写入 workflow/ → 写入 templates/                                 │
│        ↓                                                        │
│  日常 PRD 工作流                                                   │
│  PRD 初稿输入与 Gap 分析 → PRD 输出 → 审核上传知识库                 │
│        ↓                                                        │
│  后置通用阶段：收尾清理                                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 上下文管理（重要）

每个 PRD / `REQ-ID` 是独立上下文单元。阶段之间只传递结构化摘要，详细内容写入目标项目的 `.claude/workflow/` 目录。

| 阶段 | 必须保留到下一阶段 | 可以清理的中间结果 |
|------|------------------|------------------|
| Step 1: PRD 初稿输入与 Gap 分析 | REQ-ID、迭代、Gap 分析报告路径、初稿来源、projects 基线、P0/P1 Gap、本地审核结论 | 原始初稿内容、禅道原始返回、知识库 projects 原始资料 |
| Step 2: PRD 输出 | PRD 知识库路径、版本、input_docs、下游交付摘要 | PRD 起草过程、审核过程细节、上传日志 |

---

## 前置通用阶段

> **`/update-harness` 执行前置 P0 检查 .mcp.json，缺失时自动创建，不阻塞流程。**

| 阶段 | 文件 | 产出物 | 完成标志 | 适用命令 |
|------|------|--------|---------|---------|
| 前置 P0: .mcp.json 检查 | [../init-workflow/phase0-mcp-check.md](../init-workflow/phase0-mcp-check.md) | 配置校验/自动创建 | .mcp.json 存在且有 fuly-harness 配置 | 仅 /update-harness |
| 前置 P1: 项目确认 | [../init-workflow/phase1-project-confirm.md](../init-workflow/phase1-project-confirm.md) | 项目基本信息 | 已确认目标项目、收集基本信息 | 两者均执行 |
| 前置 P2: 禅道凭证配置 🔒 | [../init-workflow/phase2-zentao-setup.md](../init-workflow/phase2-zentao-setup.md) | 禅道 MCP 配置 | 禅道凭证已写入 .mcp.json | 两者均执行 |
| 前置 P3: 知识库凭证配置 🔒 | [../init-workflow/phase3-knowledge-setup.md](../init-workflow/phase3-knowledge-setup.md) | 知识库 MCP 配置 | 知识库凭证已写入 .mcp.json | 两者均执行 |

---

## 岗位 update-phase（/init-harness 和 /update-harness 均执行）

来源目录：本仓库的 `workflow/` 和 `templates/`  
目标目录：目标项目的 `.claude/workflow/` 和 `.claude/templates/`

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 增量同步 | [phase1-update.md](init-workflow/phase1-update.md) | 同步报告 | workflow/ 和 templates/ 已同步（只更新有真实变化的文件） |

> **重要**：同步时必须逐个文件对比内容（忽略换行符差异），只更新有真实内容变化的文件，避免因换行符差异导致的不必要变更。

### 日常 PRD 工作流

| 阶段 | 文件 | 产出物 | 责任方 |
|------|------|--------|--------|
| Step 1: PRD 初稿输入与 Gap 分析 | [step1-prd-draft-and-gap-analysis.md](workflow/step1-prd-draft-and-gap-analysis.md) | `workflow/{REQ-ID}-gap-analysis.md` | 产品经理 |
| Step 2: PRD 输出 | [step2-prd-output.md](workflow/step2-prd-output.md) | `workflow/{REQ-ID}-prd.md`、知识库 PRD | 产品经理 |

### 规范模板

| 模板 | 用途 | 使用阶段 |
|------|------|---------|
| [gap-analysis-product-manager.md](templates/gap-analysis-product-manager.md) | PRD 初稿与 projects Gap 分析报告模板 | Step 1 |
| [prd-product-manager.md](templates/prd-product-manager.md) | PRD 输出模板 | Step 2 |

---

## 后置通用阶段

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 后置 P1: 收尾清理 | [../init-workflow/phase5-cleanup.md](../init-workflow/phase5-cleanup.md) | 清理报告 | 临时文件已清理、报告已输出 |

---

## 阶段转换规则

1. **前置 P0 → 前置通用**：仅 `/update-harness` 执行，.mcp.json 缺失时自动创建。
2. **前置通用 → 岗位 update-phase**：`/init-harness` 和 `/update-harness` 均执行。
2. **Gap 分析 → PRD 输出**：Step 1 Gap 分析报告已通过本地审核并形成定稿后，进入 Step 2。
3. **PRD 输出 → 上传知识库**：Step 2 PRD 本地草稿经用户审核通过后，调用知识库 MCP 上传。
4. **统一上传规则**：PRD 定稿遵循 [KNOWLEDGE.md](../KNOWLEDGE.md) 的统一上传规则；本地草稿不能替代知识库定稿。
5. **同源原则**：PRD 的 `input_docs` 必须引用 Step 1 Gap 分析定稿。
6. **需求独立性**：Step 2 完成后，必须开启新的对话承接下一个 PRD / REQ-ID。

---

## 产品经理协作边界

- 产品经理负责业务目标、用户价值、功能规则、边界条件和验收标准。
- 不替代 UI 设计师输出视觉设计。
- 不替代前端 / 后端工程师做技术实现决策。
- 不替代 QA 编写完整测试用例，但必须提供可测试的验收标准。
- 知识库 PRD 定稿是下游岗位分析和实现的唯一正式输入。

---

## 进入条件

### 启动前置阶段前

- [ ] 目标项目代码或文档仓库已克隆到本地
- [ ] 已获得项目、禅道和知识库访问权限

### 开始承接新 PRD

- [ ] 产品经理 Harness 已初始化或更新
- [ ] 已明确本次 PRD 初稿来源和知识库 projects 对比基线
- [ ] 已准备好 `REQ-ID` 或确认需要分配新的 `REQ-ID`

---

## 开始工作

- **首次接入项目** → 输入 `/init-harness` 完成通用配置并同步产品经理 workflow/、templates/
- **增量更新** → 输入 `/update-harness` 同步最新 workflow/ 和 templates/
- **承接新 PRD** → 从 [Step 1: PRD 初稿输入与 Gap 分析](workflow/step1-prd-draft-and-gap-analysis.md) 开始
