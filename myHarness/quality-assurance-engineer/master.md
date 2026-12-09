# 质量保证工程师 — 工作流

> 返回角色主页: [README.md](README.md)

本角色是质量保证工程师的完整工作流入口。

---

## 命令说明

| 命令 | 执行阶段 | 适用场景 |
|------|---------|---------|
| `/init-harness` | 前置通用 → **岗位 init-phase** → **岗位 update-phase** → 后置通用 | 首次接入项目，需要扫描项目并生成 Harness 模板 |
| `/update-harness` | **前置 P0（.mcp.json 检查）** → 前置通用 → **岗位 update-phase** → 后置通用 | 已初始化过的项目，只需更新 workflow/ 和 templates/ |

---

## 流程总览

```
┌─────────────────────────────────────────────────────────────────┐
│                   质量保证工程师工作流                              │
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
│  ┌──────────┐    ┌──────────┐    ┌──────────┐                   │
│  │ 前置 P1  │ →  │ 前置 P2  │ →  │ 前置 P3  │                   │
│  │ 项目确认 │    │ 禅道凭证 │    │ 知识库凭证│                   │
│  └──────────┘    └──────────┘    └──────────┘                   │
│        ↓                                                        │
│  岗位 init-phase（仅 /init-harness 执行）                         │
│  ┌──────────┐    ┌──────────┐                                   │
│  │ 岗位 P1  │ →  │ 岗位 P2  │                                   │
│  │ 模板生成 │    │ 技能规范 │                                   │
│  └──────────┘    └──────────┘                                   │
│        ↓                                                        │
│  后置通用阶段（init-workflow/）— 所有岗位共享                      │
│  ┌──────────┐                                                  │
│  │ 后置 P1  │                                                  │
│  │ 收尾清理 │                                                  │
│  └──────────┘                                                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 前置通用阶段

**适用场景**: `/init-harness` 和 `/update-harness` 均会执行。

> **`/update-harness` 执行前置 P0 检查 .mcp.json，缺失时自动创建，不阻塞流程。**

| 阶段 | 文件 | 产出物 | 完成标志 | 适用命令 |
|------|------|--------|---------|---------|
| 前置 P0: .mcp.json 检查 | [../../init-workflow/phase0-mcp-check.md](../../init-workflow/phase0-mcp-check.md) | 配置校验/自动创建 | .mcp.json 存在且有 fuly-harness 配置 | 仅 /update-harness |
| 前置 P1: 项目确认 | [../../init-workflow/phase1-project-confirm.md](../../init-workflow/phase1-project-confirm.md) | 项目基本信息 | 已确认目标项目、收集基本信息 | 两者均执行 |
| 前置 P2: 禅道凭证配置 🔒 | [../../init-workflow/phase2-zentao-setup.md](../../init-workflow/phase2-zentao-setup.md) | 禅道 MCP 配置 | 禅道凭证已写入 .mcp.json | 两者均执行 |
| 前置 P3: 知识库凭证配置 🔒 | [../../init-workflow/phase3-knowledge-setup.md](../../init-workflow/phase3-knowledge-setup.md) | 知识库 MCP 配置 | 知识库凭证已写入 .mcp.json | 两者均执行 |

> **与后端工程师的差异**：QA 日常工作流不创建/管理 MR，不需要 GitLab MCP，故跳过前置 P4。

---

## 岗位 init-phase（仅 /init-harness 执行）

**适用场景**: 首次接入测试项目时执行。
**产出目录**: `.claude/project-info/`

| 阶段 | 文件 | 产出物 | 完成标志 |
|------|------|--------|---------|
| 岗位 P1: 模板生成 | [init-workflow/phase1-generate.md](init-workflow/phase1-generate.md) | Harness 模板 | 模板已写入目标项目 `.claude/templates/` |
| 岗位 P2: 技能规范同步 | [init-workflow/phase2-update.md](init-workflow/phase2-update.md) | 技能规范与共享配置 | 规范已同步到项目 |

---

## 日常工作流（`.claude/workflow/`）

每次承接新需求的测试工作时执行，从需求分析到测试完成确认的完整链路（共 9 个阶段）。

### 重复执行检测与路由

> ⚠️ **承接需求前必须先执行检测**：判断是首次执行、同环境重跑、还是不同环境重跑，然后路由到正确的起始步骤。

#### 检测逻辑

```
用户提供 REQ-ID 和 iteration
      │
      ▼
检查 workflow/{REQ-ID}/ 目录是否存在？
      │
  ┌───┴───┐
  不存在     存在
   │         │
   ▼         ▼
首次执行   检查 workflow/{REQ-ID}/{REQ-ID}-run-state.yaml 是否存在？
   │         │
   │     ┌───┴───┐
   │     存在     不存在（部分执行/旧版工作流）
   │      │         │
   │      ▼         ▼
   │   读取 previous_env    查询 KB knowledge_get_requirement
   │   询问用户：          展示给用户选择从哪个步骤恢复
   │   ① 同环境全量重跑
   │   ② 同环境仅重跑测试
   │   ③ 切换不同环境
   │      │
   │  ┌───┼───┐
   │  ①   ②   ③
   │   │   │   │
   │   ▼   ▼   ▼
   │ Step1 Step4 Step4
   │ (全量 (仅测 (跳过1-3,
   │  升级) 试升级) 环境切换)
   │       │       │
   │       ▼       ▼
   │   询问重跑范围（②和③共用）：
   │   ②a. 🔍 仅重跑 API 测试     → Step 5
   │   ②b. 🤖 仅重跑自动化测试    → Step 6
   │   ②c. ✋ 仅执行手工测试       → Step 7
   │   ②d. 📋 全部测试重跑        → Step 4 → Step 5 → Step 6 → Step 7
   │   ②e. 🔄 仅回归测试          → Step 7.3
   │       │
   │       ▼
   │   各 Step 通过自身的 Preflight 独立验证环境和数据
   │
   ▼
 Step 1（首次执行，创建 run-state.yaml，版本 v1.0）
```

> ⚠️ **重跑时的 Step 4 最小执行集**：
> - `same_env_test_only`：仅执行 Step 4.0（环境确认）+ Step 4.2（重新生成 test-config.yaml），跳过三阶段选择
> - `different_env`：完整执行 Step 4.0 三阶段选择 + Step 4.2 + Step 4.4（健康检查）
> - Step 4 的数据准备部分在 rerun 模式下**按需执行**：仅当用户选择"全部重跑(②d)"或各 Step Preflight 检查发现数据缺失时才执行

#### 场景确认话术

检测到已有执行记录时，向用户展示：

```
═══════════════════════════════════════════════════════
  REQ-{REQ-ID} 已有执行记录
═══════════════════════════════════════════════════════

上次执行信息：
  • 执行序号: 第 {run_number} 次
  • 测试环境: {previous_env}
  • KB 文档版本:
    - 需求分析: {requirement_analysis_version}
    - 测试用例: {qa_case_version}
    - 自动化脚本: 已上传
    - 质量报告: {qa_report_version}

请选择本次执行方式：
  1. 🔄 同环境全量重跑 → Step 1 开始，KB 文档版本号升级
  2. ⚡ 同环境仅重跑测试 → Step 4 开始，仅测试脚本和报告升级
  3. 🌐 切换不同环境 → Step 4 开始，复用需求分析和测试用例
```

用户选择 ② 或 ③ 后，展示重跑范围选择：

```
═══════════════════════════════════════════════════════
  选择重跑范围
═══════════════════════════════════════════════════════

当前环境: {env_key} ({env_url})
目标企业: {enterprise_name}

请选择本次重跑范围：
  ②a. 🔍 仅重跑 API 测试       → Step 5（含 Preflight 环境+数据校验）
  ②b. 🤖 仅重跑自动化测试       → Step 6（含 Preflight 环境+数据校验）
  ②c. ✋ 仅执行手工测试         → Step 7（含 Preflight 前置成果汇总）
  ②d. 📋 全部测试重跑          → Step 4 → Step 5 → Step 6 → Step 7
  ②e. 🔄 仅回归测试（Bug修复验证）→ Step 7.3

各 Step 通过自身的 Preflight 独立验证环境和数据。
如 Preflight 检测到数据缺失，将自动引导补充。
```

#### 运行状态文件（run-state.yaml）

路径：`workflow/{REQ-ID}/{REQ-ID}-run-state.yaml`

```yaml
meta:
  req_id: ""                # 需求 ID（纯数字）
  iteration: ""             # 迭代版本
  mode: first_time          # first_time | same_env_full_rerun | same_env_test_only | different_env
  run_number: 1             # 第几次执行
  created_at: ""
  updated_at: ""

environment:
  selected: ""              # 当前环境 key（sit/uat/xinji/jingmen/ajn/kan/hetai）
  previous: null            # 上次环境（rerun 时填写）
  confirmed_at: ""          # 最后环境确认时间
  confirmed_by_preflight:   # 各 Step Preflight 校验记录
    step5:
      checked_at: ""
      status: "skipped"     # passed | failed | skipped
    step6:
      checked_at: ""
      status: "skipped"
    step7:
      checked_at: ""
      status: "skipped"

test_data:                  # 测试数据就绪状态
  prepared_at: ""           # Step 4 首次准备时间
  last_validated_at: ""     # 最后一次 Preflight 验证通过时间
  data_dir: ""              # 测试数据目录路径
  integrity_check: "not_checked"  # passed | failed | not_checked

kb_uploads:
  requirement_analysis:
    doc_type: requirement-analysis-qa
    server_name: ""
    current_version: ""     # 如 v1.0
    filename: ""
    uploaded_at: ""
    status: pending
  qa_case:
    doc_type: qa-case
    server_name: ""
    current_version: ""
    filename: ""
    uploaded_at: ""
    status: pending
  qa_automation:
    doc_type: qa-automation
    folder_name: ""
    uploaded_at: ""
    status: pending
    file_count: 0
  qa_report:
    doc_type: qa-report
    server_name: ""
    current_version: ""
    filename: ""
    uploaded_at: ""
    status: pending

step_completion:            # 各步骤状态: pending | completed | skipped
  step1: { status: pending, completed_at: "" }
  step2: { status: pending, completed_at: "" }
  step3: { status: pending, completed_at: "" }
  step4: { status: pending, completed_at: "" }
  step5: { status: pending, completed_at: "" }
  step6: { status: pending, completed_at: "" }
  step7: { status: pending, completed_at: "" }
  step8: { status: pending, completed_at: "" }
  step9: { status: pending, completed_at: "" }

history: []                 # 历史执行摘要，每次完成后追加一条
```

**生命周期**：首次执行时由 Step 1 创建 → 各 KB 上传步骤更新对应字段 → Step 9 归档到 history → **保留不删除**（供后续重跑检测）

#### 版本升级规则

| 场景 | Step 1 (需求分析) | Step 2 (测试用例) | Step 6 (自动化脚本) | Step 8 (质量报告) |
|------|:---:|:---:|:---:|:---:|
| 首次执行 | v1.0 | v1.0 | 新建文件夹 | v1.0 |
| 同环境全量重跑 | 版本 +1 | 版本 +1 | 原地覆盖 | 版本 +1 |
| 同环境仅重跑测试 | 不变 | 不变 | 原地覆盖 | 版本 +1 |
| 不同环境 | 不变 | 不变 | 原地覆盖 | 版本 +1 |

> `qa-automation/` 为文件夹类型，无版本号，始终原地覆盖。
> 版本升级时询问用户选择次版本（v1.0→v1.1）还是主版本（v1.0→v2.0）。

---

### 步骤列表

| 阶段 | 文件 | 产出物 | 责任方 |
|------|------|--------|--------|
| Step 1: 需求分析 | step1-requirement-analysis.md | 测试需求分析（上传知识库） | QA 工程师 |
| Step 2: 测试用例设计 | step2-test-case-design.md | 测试用例（上传知识库） | QA 工程师 |
| Step 3: 任务分解 | step3-task-breakdown.md | 测试任务列表（本地草稿） | QA 工程师 |
| Step 4: 测试准备 | step4-test-preparation.md | 环境配置 + 健康检查报告 + 测试数据 + 数据工厂 | QA 工程师 |
| Step 5: API 测试 | step5-api-test.md | API 测试报告 + 脚本（本地文件） | QA 工程师 |
| Step 6: 自动化测试 | step6-automation-test.md | 自动化测试报告 + 脚本文件夹（上传知识库） | QA 工程师 |
| Step 7: 测试执行与缺陷 | step7-test-execution-and-defects.md | 测试执行记录 + Bug跟踪汇总表 + 缺陷报告 | QA 工程师 |
| Step 8: 质量报告 | step8-quality-report.md | 质量报告（上传知识库） | QA 工程师 |
| Step 9: 需求完成 | step9-requirement-complete.md | 测试完成报告 | QA 工程师 |

---

## IMS 平台测试能力索引

本工作流针对瑞晟 IMS 智能制造协同平台，各步骤中融入的 IMS 专项能力如下：

| 步骤 | IMS 能力 | 位置 |
|------|---------|------|
| Step 1: 需求分析 | 需求分类、文档审计、状态机分析、测试数据编目 | Step 1.3.1 |
| Step 2: 测试用例设计 | 优先级框架、核心策略、用例前缀、安全测试 | Step 2.2.1 |
| Step 3: 任务分解 | 用例聚类驱动、IMS 专项类型、五维依赖、风险标注、Subagent 编排 | Step 3.2.1 |
| Step 5: API 测试 | REST/MCP 混合测试、核心规则、报告区分 | Step 5.3.1 |
| Step 6: 自动化测试 | 数据驱动框架、Flaky 策略、Test Data Lifecycle、UI 注意事项 | Step 6.3.1 |
| Step 7: 测试执行与缺陷 | 执行环境顺序、通过标准、缺陷区分、趋势可视化、**Bug MCP提交/汇总/回归验证/关闭流程** | Step 7.2.1 & 7.5.2 & 7.6 |
| Step 8: 质量报告 | 趋势分析、质量仪表盘、行业基准对比 | Step 8.3.1 |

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
- [ ] 前置通用阶段已完成（项目确认 + 禅道/知识库凭证）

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
6. **统一上传规则**: Step 1、Step 2、Step 6（自动化脚本文件夹）、Step 8 的产出物遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)（本地草稿 → 人工评审 → 上传知识库定稿）；Step 3、Step 4 为本地文件，Step 5 / Step 7 / Step 9 均为本地文件，不上传
6. **回退机制**: 任何步骤发现上游问题，可回退至对应步骤
7. **人工介入**: 关键步骤设置强制审核门禁，不可跳过
8. **产出物校验**: 每个步骤提交产出物给用户前，必须执行[产出物规范校验方案](references/output-compliance-checklist.md)的阶段 B 自检，全部通过后方可提交
9. **需求独立性**: Step 9 完成后，必须开启新的对话承接下一个需求

---

## 开始工作

- **首次接入项目** → 输入 `/init-harness` 执行完整初始化
- **增量更新** → 输入 `/update-harness` 同步最新 workflow/ 和 templates/
- **承接新需求** → 先执行上方[重复执行检测与路由](#重复执行检测与路由)，然后从对应步骤开始
- **修改 Harness 文档后** → 查阅 [文档关联矩阵](references/document-association-map.md) 检查并同步关联文件
