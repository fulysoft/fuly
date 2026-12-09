# Phase 3: 模板生成

> 返回主控: [../master.md](../master.md)
> 前置: Phase 2 完成（项目分析结果已整理）

---

## 目标

基于 Phase 2 的分析结果，按标准模板结构生成 5 个项目专属 Harness 文档，写入目标项目。

---

## 输出规范

### 文件位置

```
{target_project}/
└── .claude/
    └── templates/
        ├── 01-project-info.md
        ├── 02-tech-stack.md
        ├── 03-git-workflow.md
        ├── 04-architecture.md
        └── 05-coding-conventions.md
```

### 内容要求

1. **基于实际项目**: 所有内容必须来自 Phase 2 的真实分析结果，不写通用废话
2. **具体到代码**: 包含真实的类名、包名、API 路径、配置示例
3. **可直接执行**: 模板中的命令、代码片段应可直接使用
4. **占位符标注**: 无法确定的信息用 `{占位符名}` 标注，附说明

### 每个文件的格式要求

每个模板文件遵循统一格式:
- 文件头包含导航链接和前置阅读说明
- 使用 Markdown 表格展示结构化信息
- 代码示例使用项目实际技术栈的语法
- 每个章节末尾有分隔线

文件头模板:

```markdown
# {序号} - {标题}

> 返回主入口: [CLAUDE.md](../CLAUDE.md)
> 前置阅读: `generated/04-architecture.md`（如适用）

---
```

---

## 各文件生成指令

### 文件 1: `01-project-info.md` — 项目定义

> 输出模板 → `generated/01-project-info.md`

**数据来源**: Phase 2 Step 2.1 + 2.2 + 用户输入

**必填章节**:
1. 项目概述（名称、定位、核心价值）
2. 仓库信息（Git 地址）
3. 服务信息（端口、API 文档地址、认证方式）
4. 环境地址（数据库、缓存、中间件地址）— 可留占位符
5. 核心文档清单（生成的模板文件列表）
6. 业务实体关系（从代码中提取的实体和关联）
7. 当前完成度（已有模块/功能清单）

**生成要点**:
- 项目概述从 README、package.json、pom.xml 等提取
- 实体关系从 Model/Entity/DO 文件中分析外键和关联
- 完成度通过扫描 Controller/Handler 统计 API 数量

---

### 文件 2: `02-tech-stack.md` — 技术栈

> 输出模板 → `generated/02-tech-stack.md`

**数据来源**: Phase 2 Step 2.1 + 2.5 + **用户确认主服务名称**

**必填章节**:
1. 项目服务信息（主服务名称 — **必须向用户确认**）
2. 核心依赖（完整表格：层次、技术、版本、用途、注意事项）
3. 关键配置（application.yml / .env / config 的核心内容）
4. 模块结构（目录树）
5. 中间件用途（缓存 Key 规范、MQ Topic、定时任务等）
6. 构建与运行命令

**生成要点**:
- **主服务名称**：向用户确认本项目的主服务名称（如 `ims-server`、`mes-production-sewing`），写入"项目服务信息"章节。该名称用于知识库文件命名（`{REQ-ID}_gap-analysis-back-end_{server_name}_v1.0.md`）
- 依赖表从 pom.xml / package.json 等解析
- 配置从 application.yml / .env 等提取（脱敏处理）
- 模块结构从实际目录树生成

---

### 文件 3: `03-git-workflow.md` — Git 工作流

> 输出模板 → `generated/03-git-workflow.md`

**数据来源**: Phase 2 Step 2.6 + **用户确认**

**必填章节**:
1. 仓库地址（SSH + HTTPS）
2. 分支策略（**必须明确区分基础分支和集成分支**）
3. 分支命名规范
4. Commit 消息规范
5. MR 流程（日常开发 MR + 迭代结束 MR）
6. Tag 版本规范（如有）
7. 发布流程

**生成要点**:
- 如果项目已有 Git 规范（从 Commit 历史推断），如实记录
- 如果项目无规范，提供推荐规范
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

### 文件 4: `04-architecture.md` — 架构规范

> 输出模板 → `generated/04-architecture.md`
> **核心文件** — 编码前必读

**数据来源**: Phase 2 Step 2.3 + 2.4

**必填章节**:
1. 分层架构图（ASCII 图 + 每层职责）
2. 数据流向（请求入/响应出/事件流）
3. 层间调用规则（允许/禁止）
4. 对象模型（各层使用的对象类型 + 转换方式）
5. 命名规范（完整表格：每层的类名、方法名规则）
6. API 路径规范（URL 命名规则 + 已有 API 列表）
7. 统一响应格式
8. 异常处理规范
9. 认证规范（如适用）

**生成要点**:
- 架构图必须基于项目实际分层，不是理想架构
- 命名规范从现有代码中归纳，不是凭空制定
- API 列表从 Controller 扫描中提取

---

### 文件 5: `05-coding-conventions.md` — 编码约定

> 输出模板 → `generated/05-coding-conventions.md`

**数据来源**: Phase 2 Step 2.3 + 2.4

**必填章节**:
1. 各层代码模板（从 Controller 到 DAL，每层一个代码模板）
2. 硬性规则（必须做 / 禁止做）
3. 公共组件使用方式（工具类、常量、枚举）
4. 新增模块 Checklist

**生成要点**:
- 代码模板从现有代码中选取代表性样例，抽象为模板
- 用 `{Xxx}` 标记可变部分，保留固定模式
- 硬性规则从项目实际约定中归纳

---

## 生成后处理

### 1. 注入 CLAUDE.md 引用

在目标项目 CLAUDE.md 末尾添加完整的项目结构说明：

```markdown
<!-- fuly-harness:project-structure -->
## 后端工程师 Harness 配置

本项目已配置后端工程师 Harness，包含以下三个部分：

### 1. 项目基础资料（`.claude/project-info/`）

根据本项目代码扫描生成的专属文档：

| 文件 | 内容 | 何时阅读 |
|------|------|----------|
| [01-项目定义](.claude/project-info/01-project-info.md) | 项目概述/仓库/环境/实体 | 了解项目 |
| [02-技术栈](.claude/project-info/02-tech-stack.md) | 依赖/配置/模块结构 | 开发前 |
| [03-Git 工作流](.claude/project-info/03-git-workflow.md) | 分支/Commit/发布 | 提交代码前 |
| [04-架构规范](.claude/project-info/04-architecture.md) | 分层/命名/API/异常 | **编码前必读** |
| [05-编码约定](.claude/project-info/05-coding-conventions.md) | 代码模板/规则 | 编码时 |

### 2. 工作流（`.claude/workflow/`）

日常开发流程（Step 1-8），所有项目统一标准：

| 阶段 | 文件 | 说明 |
|------|------|------|
| Step 1 | [需求+Gap](.claude/workflow/step1-requirement-and-gap-analysis.md) | 需求输入与 Gap 分析（产出上传知识库） |
| Step 2 | [技术文档](.claude/workflow/step2-tech-doc.md) | 输出后端技术方案（产出上传知识库） |
| Step 3 | [任务拆解](.claude/workflow/step3-task-breakdown.md) | 基于技术文档拆解任务（本地草稿，不上传） |
| Step 4 | [编码实现](.claude/workflow/step4-coding.md) | 按规范编写代码 |
| Step 5 | [单元测试](.claude/workflow/step5-unit-test.md) | 编写单元测试 |
| Step 6 | [Code Review](.claude/workflow/step6-code-review.md) | 代码审查 |
| Step 7 | [提交 MR](.claude/workflow/step7-submit-mr.md) | 创建合并请求（GitLab MCP） |
| Step 8 | [完成确认](.claude/workflow/step8-requirement-complete.md) | 需求完成 / 调整 / 回退 |

### 3. Spec 模板（`.claude/templates/`）

开发流程中使用的标准模板：

| 模板 | 用途 | 使用阶段 |
|------|------|---------|
| [gap-analysis-back-end.md](.claude/templates/gap-analysis-back-end.md) | Gap 分析报告模板 | Step 1 |
| [tech-doc-back-end.md](.claude/templates/tech-doc-back-end.md) | 技术文档模板 | Step 2 |
| [task-breakdown-back-end.md](.claude/templates/task-breakdown-back-end.md) | 任务拆解模板 | Step 3 |
| [code-review-back-end.md](.claude/templates/code-review-back-end.md) | Code Review 检查清单 | Step 6 |
| [execution-trace-back-end.md](.claude/templates/execution-trace-back-end.md) | 后端需求工作流执行追踪模板 | Step 1-8 |
| [evaluation-back-end.md](.claude/templates/evaluation-back-end.md) | 后端需求工作流评估模板 | Step 1-8 |
<!-- /fuly-harness:project-structure -->
```

### 2. 输出初始化报告

```
═══ 后端工程师 Harness 初始化完成 ═══

项目: {project_name}
路径: {target_dir}

已生成文件:
  ✓ .claude/project-info/01-project-info.md
  ✓ .claude/project-info/02-tech-stack.md
  ✓ .claude/project-info/03-git-workflow.md
  ✓ .claude/project-info/04-architecture.md
  ✓ .claude/project-info/05-coding-conventions.md
  ✓ CLAUDE.md（已添加完整项目结构说明）

待补充项:
  • {占位符1} — 说明
  • {占位符2} — 说明

建议下一步:
  1. 检查 04-architecture.md 是否准确反映项目架构
  2. 补充环境地址等敏感信息
  3. 根据团队习惯调整编码约定
```

---

## 注意事项

1. **不覆盖已有模板**: 如果 `.claude/project-info/` 中已有同名文件，先询问用户是否覆盖
2. **脱敏处理**: 数据库密码、API Key 等敏感信息用 `{待填写}` 占位，不写入实际值
3. **约束强度**: 架构规范（04-architecture）中的分层约束、对象模型约束、数据访问规范必须使用"必须/应当/禁止"等强制措辞，不得使用"建议/推荐"。不得从历史代码的违反行为推断约束强度——即使历史代码存在违规，也必须按架构文档的强制约束来记录
4. **增量更新**: 重新生成时，保留用户手动修改过的部分（如有标记）
