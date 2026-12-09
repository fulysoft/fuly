# 产品管理工作区

本工作区用于产品管理工作，主要职责包括需求分析、PRD 撰写和用户故事梳理。

## 项目结构

```
./
├── AGENTS.md                    # 本文件：项目级指令
├── .codex/
│   ├── skills/                  # Codex Skills
│   ├── workflow/                # 工作流步骤定义（来自 fuly-harness）
│   └── templates/               # 文档模板（来自 fuly-harness）
└── workflow/                    # PRD 工作流产出物（用户工作生成）
    ├── {REQ-ID}-gap-analysis.md
    └── {REQ-ID}-prd.md
```

## 可用 Skills

| Skill | 调用方式 | 用途 |
|-------|---------|------|
| init-harness | `$.init-harness` | 配置 MCP 和凭证 |
| update-harness | `$.update-harness` | 更新工作台模板 |
| prd-workflow | `$.prd-workflow` | 执行 PRD 工作流（Gap 分析 → PRD 输出） |

## 文档规范

### PRD 文档

- 产出位置：`workflow/{REQ-ID}-prd.md`
- 必须包含：背景、目标、用户故事、功能列表、交互流程、验收标准
- 用户故事格式：`作为 [角色]，我希望 {功能}，以便 {价值}`
- 优先级使用 P0/P1/P2/P3 标注

### Gap 分析报告

- 产出位置：`workflow/{REQ-ID}-gap-analysis.md`
- 对比 PRD 初稿与知识库 projects 基线
- 记录差异、处理建议、待确认项
- P0 Gap 必须关闭才能进入 PRD 输出阶段

### 文件命名

**本地文件**（项目 `workflow/` 目录）：
- `{REQ-ID}` 只使用数字部分（如 REQ-3908 → 3908）
- Gap 分析：`workflow/3908-gap-analysis.md`
- PRD：`workflow/3908-prd.md`

**知识库文件**（上传后，强制命名）：
- Gap 分析：`{REQ-ID}_gap-analysis-product-manager_{version}.md`（如 `3908_gap-analysis-product-manager_v1.0.md`）
- PRD：`{REQ-ID}_prd_{desc}_{version}.md`（如 `3908_prd_用户登录_v1.0.md`）

## MCP 工具（如已配置）

通过 `$.init-harness` 配置后，可使用以下工具：

| 工具 | 用途 |
|------|------|
| `zentao_get_story` | 获取禅道需求详情 |
| `knowledge_get_doc` | 读取知识库文档 |
| `knowledge_write_doc` | 上传文档到知识库 |

## 协作边界

- 输出交互需求给 UI 设计师
- 输出功能需求给前端/后端工程师
- 输出验收标准给 QA
