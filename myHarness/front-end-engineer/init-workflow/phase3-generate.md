# Phase 3: 模板生成

> 返回主控: [../master.md](../master.md)
> 前置: Phase 2 完成（项目分析结果已整理）

---

## 目标

基于 Phase 2 的分析结果，按标准模板结构生成 4 个项目专属 Harness 文档，写入目标项目。

---

## 输出规范

### 文件位置

```
{target_project}/
└── .claude/
    └── project-info/
        ├── 01-project-info.md
        ├── 02-tech-stack.md
        ├── 03-git-workflow.md
        └── 04-coding-conventions.md
```

### 内容要求

1. **基于实际项目**: 所有内容必须来自 Phase 2 的真实分析结果，不写通用废话
2. **具体到代码**: 包含真实的组件名、Props 类型、Hook 名称、样式变量
3. **可直接执行**: 模板中的命令、代码片段应可直接使用
4. **占位符标注**: 无法确定的信息用 `{占位符名}` 标注，附说明

---

## 各文件生成指令

### 步骤 0: 生成端类型索引（写入 CLAUDE.md 顶层）

> 数据来源: Phase 1 Step 1.3 用户选择的端类型

根据用户选择的端类型（PC / PAD / PDA），在目标项目的 CLAUDE.md **顶部**（标题之后、其他内容之前）插入端类型索引区块。该索引是前端工程师日常工作的决策基准，所有 workflow 步骤均引用此索引。

**插入内容**:

```markdown
<!-- fuly-harness:device-profile -->
## 端类型配置

| 项 | 值 |
|----|-----|
| 端类型 | {PC / PAD / PDA} |
<!-- /fuly-harness:device-profile -->
```

**不同端类型对应的规范**:

#### PC

```markdown
<!-- fuly-harness:device-profile -->
## 端类型配置

| 项 | 值 |
|----|-----|
| 端类型 | PC |
| 最小宽度 | 1280px |
| 交互模式 | 鼠标 + 键盘 |
| 布局规范 | Grid 多列布局 |
| 组件模式 | 表格 / 复杂表单 / 多面板 |
| 性能重点 | 首屏渲染 / 大数据量表格 |
<!-- /fuly-harness:device-profile -->
```

#### PAD

```markdown
<!-- fuly-harness:device-profile -->
## 端类型配置

| 项 | 值 |
|----|-----|
| 端类型 | PAD |
| 宽度范围 | 768px - 1366px |
| 交互模式 | 触摸 |
| 布局规范 | 响应式布局，支持横竖屏 |
| 组件模式 | 卡片 / 列表 / 中等表单 |
| 性能重点 | 触摸响应 / 横竖屏切换 |
<!-- /fuly-harness:device-profile -->
```

#### PDA

```markdown
<!-- fuly-harness:device-profile -->
## 端类型配置

| 项 | 值 |
|----|-----|
| 端类型 | PDA |
| 宽度范围 | 375px - 768px |
| 交互模式 | 触摸 |
| 布局规范 | 单列流式布局 |
| 组件模式 | 大按钮 / 卡片 / 简单表单 |
| 性能重点 | 包体积 / 触摸响应 / 弱网适配 |
<!-- /fuly-harness:device-profile -->
```

**注意**:
- 如果 CLAUDE.md 中已有 `<!-- fuly-harness:device-profile -->` 区块，替换之
- 如果 CLAUDE.md 不存在，创建文件并写入该区块
- **⚠️ 修改 CLAUDE.md 时必须保留所有已有内容及其格式**：
  - 使用 `sed` 或精确的文本替换操作，只修改目标区块
  - 绝对禁止 Read CLAUDE.md 后用 Write 重写整个文件（会导致格式变化）
  - 不要调整已有内容的表格对齐、引用块格式、空行等
  - 保持 CLAUDE.md 原有的换行符格式（CRLF/LF）

---

### 文件 1: `01-project-info.md` — 项目定义

> 源模板 → `generated/01-project-info.md`

**数据来源**: Phase 2 Step 2.1 + 2.2 + 用户输入

**重要**: 严格参照源模板 `generated/01-project-info.md` 的章节结构填写，不添加模板中没有的章节。

**必填章节**（与源模板一致）:
1. 项目概述（**项目名称固定为 IMS**，端类型从 Phase 1 用户选择填入）
2. 仓库信息（Git 地址）
3. 环境信息（开发/测试/生产地址）— 可留占位符
4. 核心文档清单（生成的模板文件列表）

**禁止添加**: 版本、包管理、页面清单、当前完成度等源模板中没有的章节

---

### 文件 2: `02-tech-stack.md` — 技术栈

> 源模板 → `generated/02-tech-stack.md`

**数据来源**: Phase 2 Step 2.1 + 2.5

**必填章节**:
1. 核心依赖（完整表格：层次、技术、版本、用途、注意事项）
2. 开发依赖（构建工具、代码规范、测试工具）
3. 关键配置（vite.config / webpack.config / tsconfig 核心内容）
4. 环境变量（.env 配置项说明）
5. 构建与运行命令
6. 目录结构

**生成要点**:
- 依赖表从 package.json 解析
- 配置从构建配置文件提取
- 环境变量从 .env.example 或代码中提取

---

### 文件 3: `03-git-workflow.md` — Git 工作流

> 源模板 → `generated/03-git-workflow.md`

**数据来源**: Phase 2 Step 2.6 + **用户确认**

**必填章节**:
1. 仓库地址（SSH + HTTPS）
2. 分支策略（**必须明确区分基础分支和集成分支**）
3. 分支命名规范
4. Commit 消息规范（当前实际格式 + 建议规范）
5. MR 流程（日常开发 MR + 迭代结束 MR）
6. Tag 版本规范（如有）
7. 发布流程

**生成要点**:
- 如果项目已有 Git 规范（从 Commit 历史推断），如实记录
- 如果项目无规范，提供推荐规范（Conventional Commits）
- **重要**：必须明确区分 `{base_branch}`（最源头基础分支）和 `feature/{iteration}/work`（迭代工作分支/集成分支）

**分支策略确认**（必须向用户询问）:

```
═══════════════════════════════════════════════════════
  分支策略确认（必须填写）
═══════════════════════════════════════════════════════

1. 最源头的基础分支（{base_branch}）是哪个？

   说明：所有迭代工作分支从此分支创建，迭代结束后合并回此分支。
   不同项目的基础分支可能不同，请确认本项目使用的是哪个：

   - fj_uat
   - main
   - master
   - develop
   - 其他: ____

   您的选择: ____

2. 是否使用迭代工作分支模式？

   说明：
   - 是 → 研发分支 MR 到 feature/{iteration}/work，迭代结束后 MR 到基础分支
   - 否 → 研发分支直接 MR 到基础分支（不使用迭代工作分支）

   您的选择: 是 / 否

3. 如果使用迭代工作分支模式：
   - 迭代号格式: ____（如 v1.0, 2024Q1, sprint-01 等）

═══════════════════════════════════════════════════════
```

**分支层级结构**（必须包含在输出中）:

```markdown
### 分支层级结构

{base_branch} ────────────────────────────────────── （最源头基础分支）
      │                                                本项目: {实际值}
      │
      └── feature/{iteration}/work ─────────────────── （迭代工作分支/集成分支）
              │
              ├── feature/{iteration}/{req-id}-{user}-{desc}  （研发分支）
              └── ...
```

**MR 流程说明**（必须区分两种 MR）:

```markdown
### MR 流程

#### 日常开发 MR（研发分支 → 迭代工作分支）

研发完成后：
  feature/{iteration}/{req-id}-{user}-{desc} → feature/{iteration}/work

#### 迭代结束 MR（迭代工作分支 → 基础分支）

迭代所有需求完成后：
  feature/{iteration}/work → {base_branch}
```

---

### 文件 4: `04-coding-conventions.md` — 编码约定

> 源模板 → `generated/04-coding-conventions.md`

**数据来源**: Phase 2 Step 2.3 + 2.4

**必填章节**:
1. 组件代码模板（基础组件 / 业务组件 / 页面组件各一个）
2. Hook 代码模板（自定义 Hook 示例）
3. API 请求模板（Service 层封装示例）
4. 类型定义模板（Props 接口、API 响应类型）
5. 硬性规则（必须做 / 禁止做）
6. 新增页面/组件 Checklist

**生成要点**:
- 代码模板从现有代码中选取代表性样例
- 用 `{Xxx}` 标记可变部分，保留固定模式
- 硬性规则从项目 ESLint 配置和实际约定中归纳

---

## 生成后处理

### 1. 注入 CLAUDE.md 引用

在目标项目 CLAUDE.md 末尾添加模板引用：

> **⚠️ 格式保留规则**：
> - 只在 CLAUDE.md 末尾**追加** `<!-- fuly-harness:project-structure -->` 区块
> - 如果已有该区块（通过 `<!-- fuly-harness:project-structure -->` 和 `<!-- /fuly-harness:project-structure -->` 标记识别），替换该区块内容
> - **绝对禁止重写 CLAUDE.md 的其他部分**，不要修改已有内容的格式
> - 使用 `sed`、`cat >>` 或精确的 Edit 操作，不要 Read 后 Write 整个文件
> - 保持 CLAUDE.md 原有的换行符格式（CRLF/LF）

```markdown
<!-- fuly-harness:project-structure -->
## 前端工程师 Harness 配置

本项目已配置前端工程师 Harness，包含以下三个部分：

### 1. 项目基础资料（`.claude/project-info/`）

根据本项目代码扫描生成的专属文档：

| 文件 | 内容 | 何时阅读 |
|------|------|----------|
| [01-项目定义](.claude/project-info/01-project-info.md) | 项目概述/环境/页面 | 了解项目 |
| [02-技术栈](.claude/project-info/02-tech-stack.md) | 依赖/配置/命令 | 开发前 |
| [03-Git 工作流](.claude/project-info/03-git-workflow.md) | 分支/Commit/发布 | 提交代码前 |
| [04-编码约定](.claude/project-info/04-coding-conventions.md) | 代码模板/规则 | 编码时 |
| [LOWCODE 低代码平台指南](.claude/LOWCODE.md) | 模板/区域/配置结构 | Step 2/4 |

### 2. 工作流（`.claude/workflow/`）

日常开发流程（Step 1-8），所有项目统一标准：

| 阶段 | 文件 | 说明 |
|------|------|------|
| Step 1 | [输入+Gap](.claude/workflow/step1-requirement-and-gap-analysis.md) | 需求输入与 Gap 分析（产出上传知识库） |
| Step 2 | [技术文档](.claude/workflow/step2-tech-doc.md) | 输出前端技术方案（产出上传知识库） |
| Step 3 | [任务拆解](.claude/workflow/step3-task-breakdown.md) | 基于技术文档拆解任务（本地草稿，不上传） |
| Step 4 | [低代码平台配置](.claude/workflow/step4-lowcode-config.md) | 在低代码平台创建/更新页面配置 |
| Step 5 | [Coding](.claude/workflow/step5-coding.md) | 按规范编写代码 |
| Step 6 | [Lint & Build](.claude/workflow/step6-lint-build.md) | Lint（ESLint + Stylelint + TSLint）+ 生产构建 |
| Step 7 | [Submit MR](.claude/workflow/step7-submit-mr.md) | 创建合并请求（GitLab MCP） |
| Step 8 | [确认完成](.claude/workflow/step8-requirement-complete.md) | 需求完成 / 调整 / 回退 |

### 3. Spec 模板（`.claude/templates/`）

开发流程中使用的标准模板：

| 模板 | 用途 | 使用阶段 |
|------|------|---------|
| [gap-analysis-front-end.md](.claude/templates/gap-analysis-front-end.md) | Gap 分析报告模板 | Step 1 |
| [tech-doc-front-end.md](.claude/templates/tech-doc-front-end.md) | 技术文档模板 | Step 2 |
| [task-breakdown-front-end.md](.claude/templates/task-breakdown-front-end.md) | 任务拆解模板 | Step 3 |
<!-- /fuly-harness:project-structure -->
```

### 2. 输出初始化报告

```
═══ 前端工程师 Harness 初始化完成 ═══

项目: {project_name}
路径: {target_dir}
端类型: {device_type} (PC/PAD/PDA)

已生成文件:
  ✓ CLAUDE.md（已添加端类型索引区块）
  ✓ .claude/project-info/01-project-info.md
  ✓ .claude/project-info/02-tech-stack.md
  ✓ .claude/project-info/03-git-workflow.md
  ✓ .claude/project-info/04-coding-conventions.md
  ✓ CLAUDE.md（已添加 Harness 配置结构）

待补充项:
  • {占位符1} — 说明
  • {占位符2} — 说明

建议下一步:
  1. 补充环境地址等敏感信息
  2. 根据团队习惯调整编码约定
```

---

## 注意事项

1. **不覆盖已有模板**: 如果 `.claude/templates/` 中已有同名文件，先询问用户是否覆盖
2. **脱敏处理**: API Key、Secret 等敏感信息用 `{待填写}` 占位
3. **保留判断**: 分析结果中的主观判断需标注为建议而非事实
4. **增量更新**: 重新生成时，保留用户手动修改过的部分
5. **⚠️ 禁止格式调整**: 生成 `project-info/` 文件时，严格按照源模板 `generated/` 的格式输出，不要自行调整表格对齐、引用块换行、空行等格式。写入后检查换行符与目标项目一致（CRLF/LF）
6. **⚠️ 禁止重写 CLAUDE.md**: 修改 CLAUDE.md 时只用精确的插入/替换操作（sed、Edit），绝对禁止 Read 后 Write 整个文件
