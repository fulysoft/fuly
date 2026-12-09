# 产品经理 (Product Manager)

产品经理岗位 Claude Code Harness 模板，用于统一 PRD 初稿 Gap 分析、PRD 输出、知识库定稿上传和下游交付协作流程。

---

## 角色定位

产品经理负责把业务输入转化为可评审、可追溯、可交付给设计 / 前端 / 后端 / QA 的产品需求文档。核心交付物是基于 Gap 分析定稿输出并上传知识库的 PRD 定稿。

---

## 目录结构

```text
product-manager/
├── meta.json                      # 角色元数据
├── system-prompt.md               # 产品经理角色提示词
├── settings.json                  # 产品经理权限配置
├── master.md                      # 工作流总入口
├── workflow/                      # 日常 PRD 工作流，承载产品经理规则
└── templates/                     # Gap 分析和 PRD 输出模板
```

---

## 快速开始

| 场景 | 命令 / 入口 | 说明 |
|------|-------------|------|
| 首次接入项目 | `/init-harness` | 完成通用配置，并同步产品经理 workflow/ 与 templates/ |
| 更新工作流模板 | `/update-harness` | 同步最新 `workflow/` 和 `templates/` |
| 承接新 PRD | `workflow/step1-prd-draft-and-gap-analysis.md` | 从 PRD 初稿输入与 Gap 分析开始 |

---

## 日常 PRD 工作流

```text
PRD 初稿输入与 Gap 分析 → PRD 输出 → 审核上传知识库
```

| 阶段 | 文件 | 产出物 |
|------|------|--------|
| Step 1 | `workflow/step1-prd-draft-and-gap-analysis.md` | Gap 分析报告 |
| Step 2 | `workflow/step2-prd-output.md` | PRD 本地定稿 + 知识库 PRD |

---

## 关键规则

1. **同源原则**：PRD 必须引用 Step 1 Gap 分析定稿作为 `input_docs`。
2. **知识库唯一数据源**：PRD 正式版本以知识库定稿为准，本地文件仅作为草稿和过程记录。
3. **必须人工评审**：PRD 上传前必须由用户明确确认通过。
4. **需求独立性**：每个 `REQ-ID` 是独立上下文，PRD 完成后承接新需求应开启新对话。
5. **协作边界清晰**：产品经理描述业务目标、用户价值、功能规则和验收标准，不替代工程师做技术实现决策。
