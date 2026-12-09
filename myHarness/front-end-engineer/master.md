# 前端工程师 — 工作流

> 返回角色主页: [README.md](README.md)

本角色是前端工程师的完整工作流入口。

---

## 命令说明

| 命令 | 执行阶段 | 适用场景 |
|------|---------|---------|
| `/init-harness` | 前置通用 → **岗位 init-phase** → **岗位 update-phase** → 后置通用 | 首次接入项目，需要扫描项目并生成 Harness 模板 |
| `/update-harness` | **前置 P0（.mcp.json 检查）** → 前置通用 → **岗位 update-phase** → 后置通用 | 已初始化过项目，只需更新 workflow/ 和 templates/ |
| `/start-work` | 日常工作流 Step 1 | 承接新需求，从需求输入与 Gap 分析开始 |
| `/continue-work` | 日常工作流（自动检测当前步骤） | 中断恢复，从上次未完成的步骤继续执行 |

---

## 流程总览

```
┌─────────────────────────────────────────────────────────────────┐
│                   前端工程师工作流                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  /update-harness 专属前置检查                                     │
│  ┌──────────┐                                                  │
│  │ 前置 P0  │  ← 仅 /update-harness 执行                        │
│  │ .mcp.json│    校验 .mcp.json 存在且有基础配置                  │
│  │ 前置检查 │    ❌ 缺失则自动创建，不阻塞                        │
│  └──────────┘                                                  │
│        ↓                                                        │
│  前置通用阶段（init-workflow/）— 所有岗位共享                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│  │ 前置 P2  │→ │ 前置 P3  │→ │ 前置 P4  │→ │ 前置 P5  │         │
│  │ 禅道凭证 │  │ 知识库   │  │ GitLab   │  │ 低代码   │         │
│  │ 🔒 门禁  │  │ 🔒 门禁  │  │ 🔒 门禁  │  │ 🔒 门禁  │         │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘         │
│        ↓                                                        │
│  岗位 init-phase（仅 /init-harness 执行）                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐                  │
│  │ 岗位 P1  │ →  │ 岗位 P2  │ →  │ 岗位 P3  │                  │
│  │ 项目确认 │    │ 项目扫描 │    │ 模板生成 │                  │
│  │ +端类型  │    │          │    │          │                  │
│  └──────────┘    └──────────┘    └──────────┘                  │
│  产出: .claude/project-info/01~05（从 init-workflow/generated/） │
│        ↓                                                        │
│  岗位 update-phase（/init-harness 和 /update-harness 均执行）     │
│  ┌──────────────┐    ┌──────────────┐                           │
│  │ 写入 workflow/│ →  │ 写入 templates/│                          │
│  │ 日常工作流   │    │ 规范模板     │                           │
│  └──────────────┘    └──────────────┘                           │
│        ↓                                                        │
│  后置通用阶段（init-workflow/）— 所有岗位共享                      │
│  ┌──────────┐                                                  │
│  │ 后置 P1  │                                                  │
│  │ 收尾清理 │                                                  │
│  └──────────┘                                                  │
│                                                                 │
│  日常工作流（/start-work 或 /continue-work）                      │
│  ┌──────────┐  ┌──────────┐       ┌──────────┐                │
│  │  Step 1  │→ │  Step 2  │→ ... →│  Step 8  │                │
│  │ 需求+Gap │  │ 技术文档 │       │ 确认完成 │                │
│  └──────────┘  └──────────┘       └──────────┘                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 前置通用阶段

**适用场景**: 所有岗位首次接入项目时都要执行的前置阶段。

> **`/update-harness` 执行前置 P0 检查 .mcp.json，缺失时自动创建，不阻塞流程。**

| 阶段 | 文件 | 产出物 | 完成标志 | 适用命令 |
|------|------|--------|---------|---------|
| 前置 P0: .mcp.json 检查 | [../init-workflow/phase0-mcp-check.md](../init-workflow/phase0-mcp-check.md) | 配置校验/自动创建 | .mcp.json 存在且有 fuly-harness 配置 | 仅 /update-harness |
| 前置 P2: 禅道凭证配置 🔒 | [../init-workflow/phase2-zentao-setup.md](../init-workflow/phase2-zentao-setup.md) | 禅道 MCP 配置 | 禅道凭证已写入 .mcp.json | 两者均执行 |
| 前置 P3: 知识库凭证配置 🔒 | [../init-workflow/phase3-knowledge-setup.md](../init-workflow/phase3-knowledge-setup.md) | 知识库 MCP 配置 | 知识库凭证已写入 .mcp.json | 两者均执行 |
| 前置 P4: GitLab 凭证配置 🔒 | [../init-workflow/phase4-gitlab-setup.md](../init-workflow/phase4-gitlab-setup.md) | GitLab MCP 配置 | GitLab 凭证已写入 .mcp.json | 两者均执行 |
| 前置 P5: 低代码平台凭证配置 🔒 | [../init-workflow/phase5-lowcode-setup.md](../init-workflow/phase5-lowcode-setup.md) | 低代码 MCP 配置 | 低代码凭证已写入 .mcp.json | 两者均执行 |

---

## 岗位 init-phase（仅 /init-harness 执行）

**适用场景**: 首次接入前端项目时执行。
**产出目录**: `.claude/project-info/`

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 岗位 P1: 项目确认 + 端类型 | [init-workflow/phase1-confirm.md](init-workflow/phase1-confirm.md) | 项目信息 + 端类型 | 已确认项目、已选择 PC/PAD/PDA |
| 岗位 P2: 项目扫描 | [init-workflow/phase2-scan.md](init-workflow/phase2-scan.md) | 分析结果 | 已扫描技术栈和项目结构 |
| 岗位 P3: 模板生成 | [init-workflow/phase3-generate.md](init-workflow/phase3-generate.md) | Harness 模板 | 模板已写入目标项目 `.claude/project-info/` |

---

## 岗位 update-phase（/init-harness 和 /update-harness 均执行）

**适用场景**: 同步日常工作流和规范模板到目标项目。
**来源目录**: 本仓库的 `workflow/` 和 `templates/`
**目标目录**: 目标项目的 `.claude/workflow/` 和 `.claude/templates/`

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 增量同步 | [phase4-update.md](init-workflow/phase4-update.md) | 同步报告 | workflow/ 和 templates/ 已同步（只更新有真实变化的文件） |

> **⚠️ 重要：同步时禁止格式调整**
>
> 1. **必须用 bash `diff --ignore-all-space` 命令对比**，不允许 Read 文件后视觉对比
> 2. **必须用 `cp` 命令复制文件**，不允许 Read 源文件后 Write 到目标（Write 会重新格式化 Markdown）
> 3. **必须保持目标项目的换行符**（CRLF/LF），复制后如需要须用 `sed` 转换
> 4. **禁止任何格式调整**：表格对齐、引用块换行、空行增删等一律禁止
> 5. 同步完成后必须执行 `git diff --stat` 验证，确保无格式噪音

### 日常工作流（`.claude/workflow/`）

每次承接新需求时执行，从需求输入到需求完成确认的完整链路（共 8 个阶段）。

> 📱 所有步骤均需参考 CLAUDE.md 中的 `<!-- fuly-harness:device-profile -->` 端类型索引。

| 阶段 | 文件 | 产出物 | 责任方 |
|------|------|--------|--------|
| Step 1: 输入与 Gap 分析 | step1-requirement-and-gap-analysis.md | Gap 分析（遵循统一上传规则） | 前端工程师 |
| Step 2: 技术文档 | step2-tech-doc.md | 前端技术方案（遵循统一上传规则） | 前端工程师 |
| Step 3: 任务拆解 | step3-task-breakdown.md | 任务列表（本地草稿，不上传） | 前端工程师 |
| Step 4: 低代码平台配置 | step4-lowcode-config.md | 页面配置（低代码平台） | 前端工程师 |
| Step 5: Coding | step5-coding.md | 可运行的代码 | 前端工程师 |
| Step 6: Lint & Build | step6-lint-build.md | 构建产物（dist/） | 前端工程师 |
| Step 7: Submit MR | step7-submit-mr.md | MR 已创建（GitLab MCP） | 前端工程师 |
| Step 8: 确认完成 | step8-requirement-complete.md | 需求完成 / 调整 / 回退 | 前端工程师 |

### 规范模板（`.claude/templates/`）

| 模板 | 用途 | 使用阶段 |
|------|------|---------|
| gap-analysis-front-end.md | Gap 分析报告模板 | Step 1 |
| tech-doc-front-end.md | 技术文档模板 | Step 2 |
| task-breakdown-front-end.md | 任务拆解模板 | Step 3 |

---

## 后置通用阶段

**适用场景**: 所有岗位初始化完成后都要执行的后置阶段。

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 后置 P1: 收尾清理 | [../init-workflow/phase5-cleanup.md](../init-workflow/phase5-cleanup.md) | 清理报告 | 临时文件已删除、报告已输出 |

---

## 进入条件

### 启动前置阶段前
- [ ] 目标项目代码已克隆到本地
- [ ] 已获得项目访问权限

### 启动岗位 init-phase 前（仅 /init-harness）
- [ ] 前置通用阶段已完成（项目确认 + 禅道凭证）

### 开始承接新需求
- [ ] 岗位 init-phase 已完成（Harness 模板已生成）
- [ ] 岗位 update-phase 已完成（workflow/ 和 templates/ 已同步）
- [ ] 已明确本次承接的需求

---

## 阶段转换规则

1. **前置 P0 → 前置通用**: 仅 `/update-harness` 执行，.mcp.json 缺失时自动创建
2. **前置通用 → 岗位 init-phase**: 仅 `/init-harness` 执行
3. **前置通用 → 岗位 update-phase**: `/init-harness` 和 `/update-harness` 均执行
4. **岗位 init-phase → 岗位 update-phase**: init-phase 完成后自动进入 update-phase
5. **岗位 update-phase → 后置通用**: update-phase 完成后自动进入后置阶段
5. **统一上传规则**: Step 1、Step 2 的产出物遵循 KNOWLEDGE.md 中的统一上传规则（本地草稿 → 人工评审 → 上传知识库定稿）；Step 3 为本地草稿，不上传
6. **回退机制**: Step 5-6 如发现问题，可回退至 Step 2（修订技术文档并重新上传）
7. **人工介入**: Step 7 MR 创建后等待人工介入结果，Step 8 根据结果确认完成、调整或回退
8. **需求独立性**: Step 8 完成后，**必须开启新的对话**承接下一个需求，不能在同一个对话中继续

---

## 日常工作流命令

### `/start-work` — 承接新需求

**触发条件**: 需要开始一个新需求的开发工作。

**执行流程**:
1. 确认前置条件已满足（Harness 已初始化、workflow/ 已同步）
2. 读取 `workflow/step1-requirement-and-gap-analysis.md`
3. 从 Step 1 开始执行日常工作流

**前置条件**:
- `/init-harness` 已执行完成（`.claude/project-info/` 已存在）
- `/update-harness` 已执行完成（`.claude/workflow/` 已存在）

### `/continue-work` — 中断恢复

**触发条件**: 上一次需求开发中断，需要从断点继续。

**执行流程**:
1. 扫描 `workflow/` 目录，查找已有的产出物文件（`{REQ-ID}-*.md`）
2. 根据已有产出物判断当前进度：
   - 有 `gap-analysis` → 从 Step 2 继续
   - 有 `gap-analysis` + `tech-doc` → 从 Step 3 继续
   - 有 `gap-analysis` + `tech-doc` + `task-breakdown` → 从 Step 4 继续
   - 以此类推，找到最后一个未完成的 Step
3. 读取对应 Step 的 `.claude/workflow/stepN-*.md` 文件并继续执行

**异常处理**:
- 如果 `workflow/` 目录为空或不存在 → 提示执行 `/init-harness`
- 如果无法判断进度 → 提示执行 `/start-work` 重新开始

---

## 开始工作

- **首次接入项目** → 输入 `/init-harness` 执行完整初始化
- **增量更新** → 输入 `/update-harness` 同步最新 workflow/ 和 templates/
- **承接新需求** → 输入 `/start-work` 从 Step 1 开始执行日常工作流
- **继续上次进度** → 输入 `/continue-work` 自动检测当前步骤并继续执行
