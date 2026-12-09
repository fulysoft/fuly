# 质量保证工程师 (Quality Assurance Engineer)

质量保证工程师岗位 Claude Code Harness 模板。

---

## 工作流入口

本角色包含两套互补的工作流，覆盖从项目初始化到日常测试交付的完整链路：

### 🚀 项目初始化流程

首次将 Claude Code Harness 接入目标项目时执行一次，生成项目专属的 Harness 模板。

**入口**: [master.md](master.md)

| 阶段 | 文件 | 产出 |
|------|------|------|
| Phase 1 | [phase1-generate.md](init-workflow/phase1-generate.md) | 项目确认 + 扫描 + 9 个 Harness 模板 |
| Phase 2 | [phase2-update.md](init-workflow/phase2-update.md) | 技能规范与共享配置同步 |

初始化阶段使用的产出物模板存放在 [templates/](templates/)，包括测试需求分析、任务分解、测试用例、测试数据、API 测试报告、自动化测试报告、缺陷报告、质量报告、Bug 跟踪汇总表。参考规范（测试技术栈、测试架构、测试编码约定、测试环境配置）存放在 [references/](references/)。

### 🔄 日常测试流程

每次承接新需求的测试工作时执行，从需求分析到测试完成确认的完整链路（共 9 个步骤）。

> Step 1、Step 2、Step 6、Step 8 的产出物遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)（本地草稿 → 人工评审 → 上传知识库定稿）。
> Step 3 为本地草稿，Step 5 / Step 7 均为本地文件，均不上传知识库。

| 步骤 | 名称 | 产出物 | 文件 |
|------|------|--------|------|
| Step 1 | 需求分析 | 测试需求分析（上传知识库） | [step1-requirement-analysis.md](workflow/step1-requirement-analysis.md) |
| Step 2 | 测试用例设计 | 测试用例（上传知识库） | [step2-test-case-design.md](workflow/step2-test-case-design.md) |
| Step 3 | 任务分解 | 测试任务列表（本地草稿） | [step3-task-breakdown.md](workflow/step3-task-breakdown.md) |
| Step 4 | 测试准备 | 环境配置 + 健康检查报告 + 测试数据 + 数据工厂 | [step4-test-preparation.md](workflow/step4-test-preparation.md) |
| Step 5 | API 测试 | API 测试报告 + 脚本（本地） | [step5-api-test.md](workflow/step5-api-test.md) |
| Step 6 | 自动化测试 | 自动化测试报告（本地）+ 脚本文件夹（上传知识库） | [step6-automation-test.md](workflow/step6-automation-test.md) |
| Step 7 | 测试执行与缺陷 | 测试执行记录 + Bug跟踪汇总表（含缺陷报告） + 禅道缺陷单 | [step7-test-execution-and-defects.md](workflow/step7-test-execution-and-defects.md) |
| Step 8 | 质量报告 | 质量报告（上传知识库） | [step8-quality-report.md](workflow/step8-quality-report.md) |
| Step 9 | 需求完成 | 测试完成报告 | [step9-requirement-complete.md](workflow/step9-requirement-complete.md) |

---

## 技能规范

| 规范 | 文件 | 使用阶段 |
|------|------|---------|
| 需求分析规范 | [requirement-analysis-spec.md](skills/requirement-analysis-spec.md) | Step 1 |
| 测试用例设计规范 | [test-case-design-spec.md](skills/test-case-design-spec.md) | Step 2 |
| 任务分解规范 | [task-breakdown-spec.md](skills/task-breakdown-spec.md) | Step 3 |
| 环境配置规范 | [environment-config-spec.md](skills/environment-config-spec.md) | Step 4 |
| 测试数据规范 | [test-data-spec.md](skills/test-data-spec.md) | Step 4 |
| API 测试规范 | [api-test-spec.md](skills/api-test-spec.md) | Step 5 |
| 自动化测试规范 | [automation-test-spec.md](skills/automation-test-spec.md) | Step 6 |
| 测试执行规范 | [test-execution-spec.md](skills/test-execution-spec.md) | Step 7 |
| 缺陷管理规范 | [defect-management-spec.md](skills/defect-management-spec.md) | Step 7 |
| 质量报告规范 | [quality-report-spec.md](skills/quality-report-spec.md) | Step 8 |
| IMS 数据发现 | [ims-data-discovery.md](skills/ims-data-discovery.md) | Step 4/5/6（IMS 项目） |
| IMS 选择器收集 | [ims-selector-collection.md](skills/ims-selector-collection.md) | Step 6（IMS 项目） |
| IMS Token 提取 | [ims-token-extraction.md](skills/ims-token-extraction.md) | Step 5（IMS 项目） |
| ims-req-analysis-test | 内置 Skill | Step 1/2（IMS 项目专用） |
| ims-test | 内置 Skill | Step 5/6/7/8（IMS 项目专用） |

---

## IMS 平台测试能力

本工作流针对瑞晟 IMS 智能制造协同平台，各步骤中融入的 IMS 专项能力如下：

| 步骤 | IMS 能力 | 详情位置 |
|------|---------|---------|
| Step 1: 需求分析 | 需求分类、文档审计、状态机分析、测试数据编目 | Step 1.3.1 |
| Step 2: 测试用例设计 | 优先级框架、核心策略、用例前缀、安全测试 | Step 2.2.1 |
| Step 3: 任务分解 | 用例聚类驱动、IMS 专项类型、五维依赖、风险标注、Subagent 编排 | Step 3.2.1 |
| Step 5: API 测试 | REST/MCP 混合测试、核心规则、报告区分 | Step 5.3.1 |
| Step 6: 自动化测试 | 数据驱动框架、Flaky 策略、Test Data Lifecycle、UI 注意事项 | Step 6.3.1 |
| Step 7: 测试执行与缺陷 | 执行环境顺序、通过标准、缺陷区分、趋势可视化 | Step 7.2.1 |
| Step 8: 质量报告 | 趋势分析、质量仪表盘、行业基准对比 | Step 8.3.1 |

---

## 设计原则

| 原则 | 说明 |
|------|------|
| **模式一致** | 沿用 front-end-engineer 的 step 文件结构、上下文交接协议、审核机制 |
| **输入驱动** | 每个步骤明确定义强制输入和产出物，缺失输入则阻断 |
| **知识库集成** | 关键产出物上传知识库定稿，作为下游步骤的前置条件 |
| **技能规范引用** | 测试用例设计、API 测试、自动化测试、测试执行、质量报告等 13 个规范 |
| **人工审核** | 关键步骤设置强制审核门禁，不可跳过 |

---

## 各步骤详细说明

### Step 1: 需求分析

**定位**: 分析测试需求，明确测试范围和重点。

**输入**: PRD 文档 + 开发方案（均来自知识库 MCP）

**执行要点**:
1. 从知识库获取需求信息（知识库单一路径）
2. 分析测试范围（功能、非功能、接口、数据）
3. 分析测试重点（核心流程、高风险模块、变更影响）
4. 分析测试约束（环境、数据、时间、工具）
5. 编写需求分析文档 → 人工审核 → 上传知识库

**产出**: `workflow/{REQ-ID}-test-requirement-analysis.md`（上传知识库）

---

### Step 2: 测试用例设计

**定位**: 按照测试用例设计规范设计测试用例集。

**输入**: Step 1 产出（**文件不存在则阻断**）

**测试用例设计核心规范**:

| 维度 | 要求 |
|------|------|
| 用例 ID 格式 | `{模块代码}-{功能代码}-{序号}`，如 `TC-USER-001` |
| 必填字段 | 用例 ID、所属模块、前置条件、操作步骤、预期结果、优先级 |
| 优先级定义 | P0=冒烟、P1=核心流程、P2=一般功能、P3=低频/边缘 |
| 覆盖要求 | 每个功能点至少 1 个正向 + 1 个反向用例 |
| 边界条件 | 数值边界、字符长度边界、时间边界必须覆盖 |
| 异常场景 | 网络异常、数据异常、权限异常、并发场景 |

**产出**: `workflow/{REQ-ID}-test-cases.md`（上传知识库）

---

### Step 3: 任务分解

**定位**: 基于禅道需求和测试用例，拆解测试任务。

**输入**: Step 1 产出 + Step 2 测试用例 + 禅道开发任务列表

**任务分类**:

| 类型 | 说明 |
|------|------|
| `functional` | 功能测试 — 验证业务流程正确性 |
| `api` | 接口测试 — 验证 API 请求/响应 |
| `automation` | 自动化脚本 — 编写 Playwright/pytest 脚本 |
| `performance` | 性能测试 — 压力/负载测试 |
| `regression` | 回归测试 — 验证已有功能不受影响 |
| `data` | 数据验证 — 数据迁移、一致性 |

**产出**: `workflow/{REQ-ID}-test-task-breakdown.md`（本地草稿，不上传）

---

### Step 4: 测试准备

**定位**: 完成测试执行前的所有准备工作：环境搭建、健康检查、测试数据生成。

**输入**: Step 2 测试用例 + Step 3 测试任务分解 + 项目环境信息

**第一部分 — 测试环境搭建**:
- 交互式选择执行环境 + 目标企业
- 凭证就绪度检查 + 环境健康检查 + 烟雾测试
- 生成多环境配置文件

**第二部分 — 测试数据准备**:
- **基础数据** — 系统运行所需的最小数据集
- **业务数据** — 业务流程测试所需的数据
- **参数化数据** — 数据驱动测试的多组输入/输出
- **边界数据** — 边界值、异常值、极端值

**数据格式**: JSON（结构化数据）、CSV（参数化数据表）、YAML（配置类数据）、SQL（数据库预置数据）

**产出**: `workflow/{REQ-ID}-test-config.yaml` + `workflow/{REQ-ID}-env-health-check.md` + `workflow/{REQ-ID}-test-data/` + 数据工厂脚本

---

### Step 5: API 测试

**定位**: 按照 API 测试规范执行接口测试。

**输入**: Step 1 + Step 2（接口部分）+ Step 4 测试数据 + 环境配置

**API 测试核心规范**:

| 维度 | 要求 |
|------|------|
| 参数校验 | 必填参数、类型校验、长度校验、格式校验 |
| 响应验证 | 状态码、响应体结构、字段类型、业务码 |
| 认证测试 | Token 有效性、权限校验、过期处理 |
| 异常测试 | 参数缺失、参数越界、重复提交、并发请求 |
| 数据一致性 | 接口操作后的数据库状态验证 |

**产出**: `workflow/{REQ-ID}-api-tests/` + `workflow/{REQ-ID}-api-test-report.md`（本地文件，不上传知识库）

---

### Step 6: 自动化测试

**定位**: 按照自动化测试规范，编写和执行端到端自动化测试。

**输入**: Step 2 测试用例 + Step 4 测试数据 + Step 5 API 测试脚本（可复用）

**自动化测试分层**:

| 层次 | 工具 | 覆盖范围 | 执行频率 |
|------|------|---------|---------|
| 单元测试 | Jest / pytest / JUnit | 函数/方法级别 | 每次提交 |
| 接口测试 | pytest + requests | API 级别 | 每次构建 |
| E2E 测试 | Playwright | 业务流程级别 | 每次发布 |

**产出**: `workflow/{REQ-ID}-automation-tests/` + `workflow/{REQ-ID}-automation-test-report.md`（脚本以文件夹形式上传知识库：`{REQ-ID}_qa-automation/`）

---

### Step 7: 测试执行与缺陷

**定位**: 执行完整测试并管理缺陷全生命周期。

**输入**: Step 2 测试用例 + Step 5/6 测试报告

**执行顺序**: 冒烟测试（P0）→ 功能测试（P0-P2）→ 回归测试

**缺陷严重程度**:

| 等级 | 定义 | 示例 |
|------|------|------|
| 致命 | 系统崩溃、数据丢失、核心功能不可用 | 支付后订单未生成 |
| 严重 | 核心功能异常、数据错误 | 金额计算错误 |
| 一般 | 非核心功能异常、体验问题 | 列表排序不正确 |
| 轻微 | UI 瑕疵、文案错误 | 按钮颜色不一致 |

**产出**: `workflow/{REQ-ID}-bug-summary.md`（含缺陷报告）+ 禅道缺陷单

---

### Step 8: 质量报告

**定位**: 输出质量评估报告，给出发布建议。

**输入**: Step 5/6/7 所有测试报告和缺陷数据

**质量核心指标**:

| 指标 | 达标标准 |
|------|---------|
| 用例执行率 | ≥ 95% |
| 用例通过率 | ≥ 90% |
| 缺陷修复率 | ≥ 85% |
| 致命/严重缺陷数 | = 0（发布前） |
| 需求覆盖率 | ≥ 100% |
| 回归通过率 | ≥ 95% |

**产出**: `workflow/{REQ-ID}-quality-report.md`（上传知识库）

---

### Step 9: 需求完成

**定位**: 确认测试完成，输出完成报告。

**强制验证**: 必须确认所有产出物已在知识库定稿：

| 产出物 | 知识库命名 |
|--------|-----------|
| 测试需求分析 | `{REQ-ID}_requirement-analysis-qa_{server_name}_{version}.md` |
| 测试用例文档 | `{REQ-ID}_qa-case_{server_name}_{version}.md` |
| 测试报告（质量报告） | `{REQ-ID}_qa-report_{server_name}_{version}.md` |

**产出**: `workflow/{REQ-ID}-test-complete.md`

---

## 步骤依赖关系

```
step1 ──→ step2 ──→ step3 ──→ step4 ──→ step5 ──→ step6 ──→ step7 ──→ step8 ──→ step9
  │         │         │          │          │           │          │          │          │
  │         │         │          │          │           │          │          │          └── quality-report-spec
  │         │         │          │          │           │          │          └───────────── test-execution-spec
  │         │         │          │          │           │          └──────────────────────── automation-test-spec
  │         │         │          │          │           └─────────────────────────────────── api-test-spec
  │         │         │          │          └─────────────────────────────────────────────── api-test-spec
  │         │         │          └────────────────────────────────────────────────────────── step3（任务分解）
  │         │         └──────────────────────────────────────────────────────────────────── step1 + step2（用例）
  │         └────────────────────────────────────────────────────────────────────────────── test-case-design-spec
  └─────────────────────────────────────────────────────────────────────────────────────── PRD + 开发方案
```

---

## 与 front-end-engineer 的对比

| 维度 | front-end-engineer | quality-assurance-engineer |
|------|-------------------|---------------------------|
| 步骤数 | 8 步 | 9 步 |
| 输入来源 | 禅道 + 知识库 + 口头 | PRD + 开发方案（均来自知识库 MCP） |
| 技能规范 | 无 | requirement-analysis-spec + test-case-design-spec + task-breakdown-spec + environment-config-spec + test-data-spec + api-test-spec + automation-test-spec + test-execution-spec + defect-management-spec + quality-report-spec + IMS 工具技能 |
| 知识库上传 | Step 1-2 产出物 | Step 1/2/6/8 产出物 |
| 本地草稿 | Step 3 | Step 3 |
| 代码产出 | src/ 源代码 | 测试脚本 + 测试数据 |
| 构建验证 | tsc + lint + build | 测试执行 + 覆盖率 |
| 完成确认 | MR 合并 + 知识库验证 | 质量达标 + 知识库验证 |

---

## 目录结构

```
quality-assurance-engineer/
├── README.md                  # 本文件（角色主页）
├── master.md                  # 统一主控入口
├── meta.json                  # 角色元数据
├── system-prompt.md           # 角色系统提示词
├── init-workflow/             # 项目初始化流程（按项目生成不同内容）
│   ├── phase1-generate.md     # Phase 1: 项目确认与模板生成
│   └── phase2-update.md       # Phase 2: 技能规范与共享配置同步
├── workflow/                  # 日常测试流程（所有项目统一标准，共 9 步）
│   ├── step1-requirement-analysis.md
│   ├── step2-test-case-design.md
│   ├── step3-task-breakdown.md
│   ├── step4-test-preparation.md
│   ├── step5-api-test.md
│   ├── step6-automation-test.md
│   ├── step7-test-execution-and-defects.md
│   ├── step8-quality-report.md
│   └── step9-requirement-complete.md
└── templates/                 # 文档模板（9 个产出物模板）
    ├── 01-test-requirement-analysis.md
    ├── 02-test-task-breakdown.md
    ├── 03-test-cases.md
    ├── 04-test-data.md
    ├── 05-api-test-report.md
    ├── 06-automation-test-report.md
    ├── 07-defect-report.md（内容已合并至 bug-summary，模板保留参考）
    ├── 08-quality-report.md
    └── 09-bug-summary-table.md
```

---

## 快速开始

1. **首次接入项目**: 输入 `/init-harness` 执行完整初始化
2. **新成员上手**: 阅读 [QUICKSTART.md](QUICKSTART.md)（15分钟）了解工作流全貌
3. **增量更新**: 输入 `/update-harness` 同步最新 workflow/ 和 templates/
4. **承接新需求**: 从 [Step 1: 需求分析](workflow/step1-requirement-analysis.md) 开始

详细工作流说明请参阅 [master.md](master.md)。
推广方案请参阅 [推广方案](https://github.com/../plans/humming-discovering-creek.md)。

---

## 核心规范

- 关键产出物（Step 1/2/6/8）必须经人工评审后上传知识库定稿，作为下游步骤的强制前置条件
- Step 3 任务分解为本地草稿，不上传知识库
- 每个需求是一个独立的上下文单元，Step 9 完成后必须开启新对话承接下一个需求
- 关键步骤设置强制审核门禁，不可跳过
- 所有模板使用中文编写，命名使用 kebab-case
