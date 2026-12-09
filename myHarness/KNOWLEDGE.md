# 知识库

公司内部知识同源仓库，基于**同源原则**，确保所有文档来自同一数据源。

仓库地址：`http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git`

---

## 1. 同源原则

| 原则 | 说明 |
| --- | --- |
| **唯一数据源** | 所有正式文档只存在于知识库，不存在多处备份 |
| **单一版本** | 同一时刻每个文档只有一个有效版本 |
| **向上追溯** | 下游文档必须在 frontmatter 中通过 `input_docs` 声明依赖的上游文档版本 |

---

## 2. 目录结构

```
fuly-knowledge-library/
├── README.md
├── sync-mechanism.md            # 同源机制规范定义
├── projects/                    # 项目介绍
│   └── README.md
├── features/                    # 进行中的需求
│   └── {iteration-version}/     # 迭代版本（如 3.3.3）
│       └── {requirement-id}/    # 需求目录（如 3908）
│           │
│           │  # 产品经理输出
│           ├── {REQ-ID}_gap-analysis-product-manager_{version}.md
│           ├── {REQ-ID}_prd_{desc}_{version}.md
│           ├── assets/                          # PRD 原型截图
│           │   ├── {REQ-ID}-{页面名称1}.png
│           │   └── {REQ-ID}-{页面名称2}.png
│           │
│           │  # 后端工程师输出
│           ├── {REQ-ID}_gap-analysis-back-end_{server-name}_{version}.md
│           ├── {REQ-ID}_tech-doc-back-end_{server-name}_{version}.md
│           │
│           │  # 前端工程师输出
│           ├── {REQ-ID}_gap-analysis-front-end_{server-name}_{version}.md
│           ├── {REQ-ID}_tech-doc-front-end_{server-name}_{version}.md
│           │
│           │  # 质量工程师输出
│           ├── {REQ-ID}_requirement-analysis-qa_{server-name}_{version}.md
│           ├── {REQ-ID}_qa-case_{server-name}_{version}.md
│           ├── {REQ-ID}_qa-report_{server-name}_{version}.md
│           └── {REQ-ID}_qa-automation/          # 测试脚本（文件夹）
└── archive/                     # 需求归档
```

---

## 3. 文件命名规范

主分隔符为 `_`，段内用 `-` 连接。按角色 / 文档类型区分格式：

| 角色 | 文件定义 | 命名规则 | 示例 |
| --- | --- | --- | --- |
| 产品经理 | Gap 分析 | `{REQ-ID}_gap-analysis-product-manager_{version}.md` | `3908_gap-analysis-product-manager_v1.0.md` |
| 产品经理 | PRD 文档 | `{REQ-ID}_prd_{desc}_{version}.md` | `3908_prd_用户登录_v1.0.md` |
| 产品经理 | 原型截图（assets） | `assets/{REQ-ID}-{页面名称}.png` | `assets/3908-用户登录页.png` |
| 后端工程师 | Gap 分析 | `{REQ-ID}_gap-analysis-back-end_{server-name}_{version}.md` | `3908_gap-analysis-back-end_ims-server_v1.0.md` |
| 后端工程师 | 技术文档 | `{REQ-ID}_tech-doc-back-end_{server-name}_{version}.md` | `3908_tech-doc-back-end_ims-server_v1.0.md` |
| 前端工程师 | Gap 分析 | `{REQ-ID}_gap-analysis-front-end_{server-name}_{version}.md` | `3908_gap-analysis-front-end_ims-web_v1.0.md` |
| 前端工程师 | 技术文档 | `{REQ-ID}_tech-doc-front-end_{server-name}_{version}.md` | `3908_tech-doc-front-end_ims-web_v1.0.md` |
| 质量工程师 | 测试需求分析 | `{REQ-ID}_requirement-analysis-qa_{server-name}_{version}.md` | `3908_requirement-analysis-qa_ims-web_v1.0.md` |
| 质量工程师 | 测试用例 | `{REQ-ID}_qa-case_{server-name}_{version}.md` | `3908_qa-case_ims-web_v1.0.md` |
| 质量工程师 | 测试报告 | `{REQ-ID}_qa-report_{server-name}_{version}.md` | `3908_qa-report_ims-web_v1.0.md` |
| 质量工程师 | 测试脚本（文件夹） | `{REQ-ID}_qa-automation` | `3908_qa-automation/` |

| 字段 | 说明 | 示例 |
| --- | --- | --- |
| REQ-ID | 需求 ID（纯数字，不含 `REQ-` 前缀） | `3908` |
| doc_type | 文档类型 | `prd`、`gap-analysis`、`tech-doc`、`requirement-analysis-qa`、`qa-case`、`qa-report`、`qa-automation` |
| role | 岗位标识（与 doc_type 用 `-` 连接） | `product-manager`、`back-end` |
| server_name | 服务名称（后端 / 前端 / QA 文档必填，从 `02-tech-stack.md` 获取） | `ims-server`、`ims-web`、`mes-production-sewing` |
| desc | 文档描述（仅 PRD 必填） | `用户登录` |
| version | 文档版本 | `v1.0`、`v1.1` |

> 注：历史文档使用旧格式 `{REQ-ID}-{doc_type}-{role}-{version}.md`（`-` 主分隔符），系统解析时自动兼容。

---

## 4. Frontmatter 规范

每篇文档头部必须包含 YAML frontmatter：

```yaml
---
title: 用户登录功能 - 后端Gap分析
version: v1.0
author: 李四
created: 2026-07-02
updated: 2026-07-02
status: completed
input_docs:
  - path: 3908_prd_用户登录_v1.0.md
    version: v1.0
---
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| title | ✅ | 文档标题 |
| version | ✅ | 文档版本（`v{主版本}.{次版本}`） |
| author | ✅ | 作者 |
| created | ✅ | 创建日期 |
| updated | ✅ | 最后更新日期 |
| status | ✅ | 状态：`draft` / `review` / `completed` / `approved` |
| input_docs | 推荐 | 引用的上游文档列表，每项包含 `path` 和 `version` |

### 版本升级规则

| 版本变更 | 说明 | 示例 |
| --- | --- | --- |
| 主版本 | 重大变更，影响下游理解 | `v1.0` → `v2.0` |
| 次版本 | 内容补充，不影响核心逻辑 | `v1.0` → `v1.1` |

---

## 5. 统一上传规则

> ⚠️ **凡是需要上传到知识库的操作，都必须遵循此规则。各步骤的产出物章节只需声明"遵循统一上传规则"即可，无需重复描述流程。**

### 规则流程

```
┌─────────────────────────────────────────────────────────────┐
│               知识库统一上传规则                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ① 本地起草                                                  │
│     写入本地项目的 workflow/ 目录                             │
│     文件命名: workflow/{REQ-ID}-{doc_type}.md                │
│     例: workflow/3908-gap-analysis.md                        │
│                                                             │
│  ② 人工评审（Loop）                                          │
│     展示文档内容，重点标注所有 {待确认} 项                     │
│     ↓                                                       │
│     有待确认项？                                             │
│       是 → 用户输入调整提示词 → 更新本地草稿 → 重新检查       │
│       否 → 请用户确认是否通过                                │
│     ↓                                                       │
│     用户确认通过 → 文档视为定稿                               │
│                                                             │
│  ③ 上传知识库                                                │
│     调用 knowledge_write_doc MCP 工具                        │
│     自动拼接 frontmatter（title/version/author/input_docs）  │
│     执行 git commit + push                                   │
│     文档正式进入知识库，成为唯一数据源                         │
│                                                             │
│  ④ 本地保留                                                  │
│     本地草稿暂不删除，保留至需求完成后统一清理                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 评审通过标准

采用**分级模式**：

| 级别 | 要求 | 是否阻塞通过 |
|------|------|:-----------:|
| P0 | 必须在当前阶段关闭或明确阻塞原因 | ✅ 阻塞 |
| P1 | 必须有处理建议和确认人，`{待确认}` 集中列出 | ❌ 可带入下一步 |
| P2 | 必须记录，可带入后续评审 | ❌ 可带入下一步 |
| 用户确认 | 用户已明确确认"通过"（含带非阻塞问题通过） | ✅ 必须 |

> ⚠️ `{待确认}` 不必全部排除。P0 级别必须关闭；P1/P2 的 `{待确认}` 可带入下一阶段，但必须在文档中集中列出并标注确认人和是否阻塞。

---

### 5.1 产出物通用审核原则

> ⚠️ **所有产出物都必须经过审核，审核通过后方可进入下一阶段。审核过程必须记录。**

#### 适用范围

| 产出物类型 | 审核要求 | 审核记录要求 |
| --- | --- | --- |
| 上传知识库的文档（Gap 分析、技术文档等） | 必须审核 | 详细记录 |
| 本地草稿（任务列表、Code Review 报告等） | 必须审核 | 简要记录 |
| 代码实现 | Code Review | Review 报告 |

#### 审核流程（通用）

```
┌─────────────────────────────────────────────────────────────┐
│               产出物审核流程                                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ① 产出物生成                                                │
│     按模板生成产出物                                         │
│     自检：格式完整、内容无矛盾                                │
│                                                             │
│  ② 展示给用户                                               │
│     向用户展示产出物内容                                     │
│     重点标注所有 {待确认} 项、关键决策点                      │
│     提供摘要和关键信息                                       │
│                                                             │
│  ③ 用户审核（Loop）                                          │
│     ↓                                                       │
│     用户提出问题/修改意见？                                   │
│       是 → 记录审核意见 → 修改产出物 → 重新展示              │
│       否 → 请用户确认"通过"                                  │
│     ↓                                                       │
│     用户确认"通过" → 审核完成                                 │
│                                                             │
│  ④ 记录审核结果                                              │
│     将审核记录写入产出物或单独记录文件                        │
│     包括：审核时间、审核意见、修改记录、最终结论              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### 审核记录要求

##### 详细审核记录（上传知识库的文档）

对于需要上传知识库的文档（Gap 分析、技术文档等），必须记录以下信息：

```markdown
## 审核记录

### 审核概览

| 字段 | 内容 |
|------|------|
| 产出物名称 | {REQ-ID}-{doc_type} |
| 作者 | Claude Code + {用户名} |
| 审核人 | {用户名} |
| 审核开始时间 | YYYY-MM-DD HH:mm |
| 审核结束时间 | YYYY-MM-DD HH:mm |
| 审核轮次 | N |
| 审核结论 | ✅ 通过 / 🔄 需修改后通过 |

### 审核轮次记录

#### 第 1 轮审核

**时间**: YYYY-MM-DD HH:mm

**用户反馈**:
- {用户提出的具体问题或修改意见 1}
- {用户提出的具体问题或修改意见 2}
- ...

**修改内容**:
- {根据反馈修改的内容 1}
- {根据反馈修改的内容 2}
- ...

**修改后状态**: 重新提交审核 / 审核通过

#### 第 2 轮审核（如有）

...

### 最终结论

- [ ] 所有 {待确认} 项已解决
- [ ] 用户已明确确认"通过"
- [ ] 文档可以定稿上传
```

##### 简要审核记录（本地草稿）

对于本地草稿（任务列表、Code Review 报告等），可以简化记录：

```markdown
## 审核记录

| 字段 | 内容 |
|------|------|
| 产出物名称 | {REQ-ID}-task-breakdown |
| 审核时间 | YYYY-MM-DD HH:mm |
| 审核轮次 | N |
| 主要修改 | {简要描述修改内容} |
| 审核结论 | ✅ 通过 |
```

#### 审核话术规范

##### 展示产出物时

```
{产出物名称} 已生成，文件位于：workflow/{REQ-ID}-{doc_type}.md

核心内容摘要：
• {要点 1}
• {要点 2}
• ...

需要您关注的 {待确认} 项：
1. {待确认项 1} — 建议：{建议选项}
2. {待确认项 2} — 建议：{建议选项}

请审核以上内容，您可以：
  1. 通过 — 确认无误，进入下一阶段
  2. 需要修改 — 请说明需要修改的内容
```

##### 收到修改意见时

```
收到您的修改意见，我将进行以下调整：
1. {修改项 1}
2. {修改项 2}

修改完成后会重新展示给您审核。
```

##### 修改完成后重新展示

```
已根据您的意见修改完成。

修改内容：
• {修改点 1}: {原内容} → {新内容}
• {修改点 2}: {原内容} → {新内容}

请再次审核，是否通过？
```

#### 审核原则

1. **用户主导**: 审核以用户意见为准，Claude 不自行判断"足够好"
2. **完整记录**: 每轮审核的意见和修改都必须记录
3. **明确结论**: 审核必须有明确的"通过"或"需修改"结论
4. **可追溯**: 审核记录应能追溯每个修改的原因
5. **不跳过**: 即使用户说"看起来没问题"，也要明确确认"通过"
6. **区分"回答问题"和"审核通过"**: 用户回答了所有待确认项 **≠** 用户审核通过。回答完待确认项后，必须单独发起一次审核请求（使用标准话术），等待用户明确说"通过"后才能标记审核通过。

   **反模式** ❌：用户确认了 Q1-Q5 → Claude 直接标记"审核通过"并上传
   **正确模式** ✅：用户确认了 Q1-Q5 → Claude 展示最终版 → 显式询问"是否通过" → 用户说"通过" → 标记审核通过

---

### 上传参数来源

| 参数 | 来源 |
| --- | --- |
| `requirement_id` | Step 1 确认的同源依据（REQ-ID） |
| `iteration` | 用户指定的迭代版本 |
| `doc_type` | 当前步骤对应的文档类型 |
| `role` | 当前岗位标识 |
| `server_name` | 服务名称（**后端 / 前端 / QA 文档必填**，从 `02-tech-stack.md` 获取，后端如 `ims-server`，前端如 `ims-web`） |
| `version` | 文档版本（首次为 v1.0） |
| `input_docs` | 上游文档路径和版本（从知识库获取） |
| `content` | 本地定稿文件的正文内容（去掉 frontmatter） |

### 清理时机

需求完成后（PR 合并），统一删除 `workflow/` 中本需求的所有草稿文件：

```bash
rm -f workflow/{REQ-ID}-*.md
```

### 适用范围

| 岗位 | 工作流步骤 | 产出物 | doc_type |
| --- | --- | --- | --- |
| 产品经理 | Step 1: 需求+Gap | Gap 分析 | `gap-analysis-product-manager` |
| 产品经理 | Step 2: PRD 文档 | PRD 文档 | `prd` |
| 产品经理 | Step 2: PRD 附件 | 原型截图（assets/） | — |
| 后端工程师 | Step 1: 需求+Gap | Gap 分析 | `gap-analysis-back-end` |
| 后端工程师 | Step 2: 技术文档 | 技术方案 | `tech-doc-back-end` | 分两次上传：v1.0（API 设计，供前端并行开工）→ v1.1（完整文档） |
| 前端工程师 | Step 1: 输入+Gap | Gap 分析 | `gap-analysis-front-end` |
| 前端工程师 | Step 2: 技术文档 | 技术方案 | `tech-doc-front-end` |
| 质量工程师 | 测试需求分析 | 测试需求分析文档 | `requirement-analysis-qa` |
| 质量工程师 | 测试用例设计 | 测试用例文档 | `qa-case` |
| 质量工程师 | 测试执行与报告 | 测试报告 | `qa-report` |
| 质量工程师 | 自动化测试 | 测试脚本（文件夹） | `qa-automation` |
---

## 5.2 原型截图（assets）上传规则

> 产品经理 PRD 中引用的原型截图，需在 PRD 上传知识库后，同步将图片文件推送到知识库仓库。

### 存放路径

```text
features/{iteration}/{REQ-ID}/assets/
├── {REQ-ID}-{页面名称1}.png
└── {REQ-ID}-{页面名称2}.png
```

- 目录位于需求文件夹下的 `assets/`，与 PRD `.md` 文件同级
- PRD 中使用相对路径引用：`![页面名称](./assets/{REQ-ID}-{页面名称}.png)`
- 文件命名格式：`{REQ-ID}-{页面名称}.png`（与 PRD 命名规范一致）

### 上传方式

`knowledge_write_doc` 仅处理 `.md` 文件，图片需通过 Bash 直接操作知识库本地仓库：

```bash
cd ~/.fuly-knowledge          # 知识库本地路径（KNOWLEDGE_LOCAL_PATH）
git pull --rebase
mkdir -p features/{iteration}/{REQ-ID}/assets
cp {项目本地}/assets/{REQ-ID}-*.png features/{iteration}/{REQ-ID}/assets/
git add features/{iteration}/{REQ-ID}/assets/
git commit -m "assets({REQ-ID}): 添加原型截图"
git push
```

### 注意事项

- 截图上传时机：PRD 审核通过、`knowledge_write_doc` 成功之后
- 若 PRD 无图片引用，无需执行此步骤
- 截图文件必须真实存在于本地 `assets/` 目录（Step 2.2.1 已完成 cp 操作）
- 其他岗位如需上传图片附件，同样适用此规则

---

## 6. 版本追溯链

文档通过 `input_docs` 形成可追溯的依赖链：

```
PRD v1.0（产品经理）
    ↑ input_docs 引用
Gap Analysis v1.0（后端工程师）
Tech Doc v1.0（后端工程师）
    ↑ input_docs 引用
Gap Analysis v1.0（前端工程师）
Tech Doc v1.0（前端工程师）
```

**追溯方向**：

| 方向 | 含义 | 对应工具 |
| --- | --- | --- |
| 向上追溯 | 本依赖了哪些文档 | `knowledge_trace_upstream` |
| 向下追溯 | 哪些文档依赖了本 | `knowledge_trace_downstream` |

**场景示例**：PRD 升级到 v2.0 时，通过 `knowledge_trace_downstream` 找出所有引用了 v1.0 的下游文档，评估影响范围。

---

## 7. 与工作流的集成

在后端工程师日常开发流程中，知识库在以下节点参与：

| 工作流步骤 | 知识库动作 |
| --- | --- |
| Step 1: 需求+Gap | 若来源为知识库，调用 `knowledge_get_requirement` 拉取 PRD；产出物遵循统一上传规则 |
| Step 2: 技术文档 | 产出物遵循统一上传规则 |
| Step 3: 任务拆解 | 从知识库读取已定稿的技术文档作为输入；任务列表本身不上传 |
| Step 7: 提交 PR | PR 合并后删除本地 `workflow/{REQ-ID}-*.md` 草稿 |

---

## 8. MCP 工具

知识库通过 `fuly-harness` 统一 MCP Server 提供以下工具：

| 工具 | 用途 |
| --- | --- |
| `knowledge_ping` | 测试连接，自动 clone / pull |
| `knowledge_get_doc` | 读取文档（frontmatter + 正文） |
| `knowledge_list_requirements` | 列出某迭代下的所有需求 |
| `knowledge_get_requirement` | 获取某需求的全部文档 |
| `knowledge_trace_upstream` | 追溯上游依赖 |
| `knowledge_trace_downstream` | 追溯下游引用 |
| `knowledge_list_versions` | 列出文档所有版本 |
| `knowledge_write_doc` | 写入文档（含 git push） |

详细参数和返回值见：[MCP_TOOLS.md](MCP_TOOLS.md) §4

---

## 9. 配置

通过环境变量配置，写入目标项目的 `.mcp.json`：

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `KNOWLEDGE_REPO_URL` | Git 仓库地址 | `http://git.dtsimple.pro/ai-project/fuly-knowledge-library.git` |
| `KNOWLEDGE_USER` | Git 账号 | 无（必填） |
| `KNOWLEDGE_PASSWORD` | Git 密码 | 无（必填） |
| `KNOWLEDGE_LOCAL_PATH` | 本地缓存路径 | `~/.fuly-knowledge` |

凭证配置通过初始化流程的**前置 P3**完成，详见：[phase3-knowledge-setup.md](init-workflow/phase3-knowledge-setup.md)

---

## 10. Git 操作规范

### 提交格式

```bash
git commit -m "<type>(<requirement-id>): <description>"

# 示例
git commit -m "docs(3908): 需求文档升级到v1.2"
git commit -m "feat(3908): 添加后端技术文档v1.0"
```

### 拉取规范

```bash
# 开始工作前拉取最新文档
git pull --rebase

# 确认文档版本
ls features/{iteration-version}/{requirement-id}/
```
