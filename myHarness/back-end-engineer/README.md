# 后端工程师 (Back-end Engineer)

后端工程师岗位 Claude Code Harness 模板。

---

## 工作流入口

本角色包含两套互补的工作流，覆盖从项目初始化到日常需求交付的完整链路：

### 🚀 项目初始化流程

首次将 Claude Code Harness 接入目标项目时执行一次，生成项目专属的 Harness 模板。

**入口**: [master.md](master.md)

| 阶段 | 文件 | 产出 |
|------|------|------|
| Phase 1 | [phase1-confirm.md](init-workflow/phase1-confirm.md) | 项目基本信息 |
| Phase 2 | [phase2-scan.md](init-workflow/phase2-scan.md) | 结构化分析摘要 |
| Phase 3 | [phase3-generate.md](init-workflow/phase3-generate.md) | 5 个 Harness 模板 |

初始化阶段使用的模板存放在 [init-workflow/generated/](init-workflow/generated/)，包括项目信息、技术栈、Git 工作流、架构规范、编码约定。

### 🔄 日常开发流程

每次承接新需求时执行，从需求输入到 PR 合并的完整链路（共 8 个阶段）。

**流程**: `需求+Gap → 技术文档 → 任务拆解 → 编码 → 单测 → Code Review → 提交 MR → 完成确认`

> Step 1、Step 2 的产出物遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)（本地草稿 → 人工评审 → 上传知识库定稿）。
> Step 3 任务列表为本地草稿，不上传知识库。

| 阶段 | 文件 | 产出 |
|------|------|------|
| Step 1 | [step1-requirement-and-gap-analysis.md](workflow/step1-requirement-and-gap-analysis.md) | Gap 分析（上传知识库） |
| Step 2 | [step2-tech-doc.md](workflow/step2-tech-doc.md) | 后端技术方案（上传知识库） |
| Step 3 | [step3-task-breakdown.md](workflow/step3-task-breakdown.md) | 任务列表（本地草稿） |
| Step 4 | [step4-coding.md](workflow/step4-coding.md) | 可运行的代码 |
| Step 5 | [step5-unit-test.md](workflow/step5-unit-test.md) | 单元测试代码 |
| Step 6 | [step6-code-review.md](workflow/step6-code-review.md) | Review 通过的代码 |
| Step 7 | [step7-submit-mr.md](workflow/step7-submit-mr.md) | MR 已创建（GitLab MCP） |
| Step 8 | [step8-requirement-complete.md](workflow/step8-requirement-complete.md) | 需求完成 / 调整 / 回退 |

日常开发使用的文档模板存放在 [templates/](templates/)，包括 Gap 分析、技术文档、任务拆解、Code Review 检查清单。

---

## 目录结构

```
back-end-engineer/
├── README.md                  # 本文件（角色主页）
├── master.md                  # 统一主控入口
├── meta.json                  # 角色元数据
├── settings.json              # 权限配置
├── system-prompt.md           # 角色系统提示词
├── INITIALIZATION-GUIDE.md    # 初始化指南
├── init-workflow/             # 项目初始化流程（按项目生成不同内容）
│   ├── phase1-confirm.md
│   ├── phase2-scan.md
│   ├── phase3-generate.md
│   └── generated/             # Phase 3 生成的产物（注入目标项目）
├── workflow/                  # 日常开发流程（所有项目统一标准）
│   ├── step1-requirement-and-gap-analysis.md
│   ├── step2-tech-doc.md
│   ├── step3-task-breakdown.md
│   ├── step4-coding.md
│   ├── step5-unit-test.md
│   ├── step6-code-review.md
│   ├── step7-submit-mr.md
│   └── step8-requirement-complete.md
└── templates/                 # 日常开发文档模板
    ├── gap-analysis-back-end.md
    ├── tech-doc-back-end.md
    ├── task-breakdown-back-end.md
    └── code-review-back-end.md
```

---

## 快速开始

1. **首次接入项目**: 从 [master.md](master.md) 的 Phase 1 开始
2. **承接新需求**: 从 [workflow/step1-requirement-input.md](workflow/step1-requirement-input.md) 开始

---

## 核心规范

- 数据访问层强制使用 **MyBatis + XML**，禁止使用 `LambdaQueryWrapper` 及直接调用基类内置方法（历史代码保持原样）
- 技术文档必须经人工审核通过才能进入编码阶段
- 所有模板使用中文编写，命名使用 kebab-case
