# Step 7: 提交 MR

> 返回主控: [CLAUDE.md](../../CLAUDE.md)
> 前置: [Step 6](step6-code-review.md) 完成（Code Review 报告结论为「✅ 通过」）

---

## 执行追踪与评估

继续更新 `workflow/{REQ-ID}-execution-trace.md` 和 `workflow/{REQ-ID}-evaluation.md`。记录 Review 报告、Git 规范、变更摘要和 CI/MR 信息的有效上下文，以及 GitLab/命令调用的脱敏参数、耗时、重试、结果和人工兜底。

记录 MR 链接、CI 状态、审查人、失败原因和阻塞时长；更新评估报告的门禁合规、可靠性、成本和“交付物 -> MR”可追溯性。

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
|------|------|---------|
| 本地草稿 | Code Review 报告 | `workflow/{REQ-ID}-code-review.md` |
| 项目 Harness | 分支策略 | `.claude/project-info/03-git-workflow.md` |
| GitLab MCP | 创建 MR | `gitlab_create_mr` |

### 本阶段产出

| 产出物 | 位置 | 用途 |
|--------|------|------|
| MR | GitLab | 等待人工合并 |
| MR 描述 | GitLab MR 页面 | 审查依据 |

### 传递给下一阶段的关键信息

```
• REQ-ID: {需求 ID}
• MR 链接: {GitLab MR URL}
• MR 状态: opened / merged / closed
• CI 状态: passed / failed / pending
• 集成分支: {target_branch}
```

> 📌 **上下文清理**：完成本阶段后，可以清理 MR 描述的起草过程、CI 日志。
> 下一阶段只需要 MR 状态和链接。

---

## 目标

通过 GitLab MCP 工具提交合并请求（MR），将研发分支合并到集成分支（模板概念：`feature/{iteration}/work`，实际分支名见 `03-git-workflow.md` 中的映射关系）。

> ⚠️ **所有 MR 必须通过 GitLab MCP 创建，禁止手动在 GitLab Web 页面操作。**

---

## 前置检查清单

提交 MR 前必须确认：

- [ ] 本地构建通过（`mvn clean compile` 或对应命令）
- [ ] 单元测试全部通过（`mvn test`，覆盖率 100%）
- [ ] **Step 6 Code Review 报告结论为「✅ 通过」**（见 `workflow/{REQ-ID}-code-review.md`）
- [ ] 与目标分支无冲突（已 rebase 或 merge 最新代码）
- [ ] commit message 符合规范
- [ ] 无硬编码敏感信息
- [ ] 无调试代码（`System.out.println`、`console.log`、`@Ignore` 等）
- [ ] 无无关改动（不要夹带 private refactor）

---

## 分支规范

> 项目特定分支策略详见 `.claude/project-info/03-git-workflow.md`，包括"分支层级结构"章节。

### 分支层级

| 分支类型 | 说明 | 来源 | 目标 |
|---------|------|------|------|
| `{base_branch}` | 最源头的基础分支 | — | — |
| `feature/{iteration}/work` | 迭代工作分支（集成分支） | `{base_branch}` | `{base_branch}`（迭代结束后） |
| `feature/{iteration}/{req-id}-{user}-{desc}` | 个人研发分支 | `feature/{iteration}/work` | `feature/{iteration}/work` |

### MR 目标分支

| MR 类型 | source_branch | target_branch |
|---------|---------------|---------------|
| 日常开发 MR | `feature/{iteration}/{req-id}-{user}-{desc}` | `feature/{iteration}/work` |
| 迭代结束 MR | `feature/{iteration}/work` | `{base_branch}` |

> 📌 **重要**：日常开发 MR 的 `target_branch` 固定为迭代工作分支（`feature/{iteration}/work`），
> 不是直接合并到基础分支。迭代结束后再通过迭代结束 MR 合并到基础分支。

| 字段 | 来源 | 说明 |
|------|------|------|
| iteration | 知识库同源 | 迭代版本号（如 `v1.0`） |
| req-id | 知识库同源 | 需求 ID（如 `REQ001`） |
| user | Git 账号 | 开发者账号名 |
| desc | 自填 | 简短英文描述（kebab-case，≤ 30 字符，禁止中文） |

> 📌 **分支值来源**：具体的 `{base_branch}` 和 `{iteration}` 格式从 `.claude/project-info/03-git-workflow.md` 中的"本项目配置"章节获取。

---

## MR 描述模板

MR 描述直接按本 Step 内置结构填写，不再依赖独立模板文件。

```markdown
## 基本信息

| 字段 | 内容 |
|------|------|
| 需求名称 | {需求名称} |
| 需求编号 | {REQ-ID} |
| MR 类型 | feat / fix / refactor / chore / hotfix |
| 影响范围 | {影响范围} |

## 背景

{说明为什么要做这个改动，解决什么问题。}

**关联文档**:
- PRD: {知识库 PRD 链接}
- Gap 分析: {知识库 Gap 分析链接}
- 技术文档: {知识库技术文档链接}

## 方案摘要

{简述技术方案，详细内容见技术文档。}

## 改动范围

| 模块 | 改动类型 | 改动说明 |
|------|----------|----------|
| {module} | 新增 / 修改 / 删除 | {description} |

### 数据库变更

- [ ] 无数据库变更
- [ ] 有数据库变更，migration / 回滚 SQL 已提供

### 配置变更

- [ ] 无配置变更
- [ ] 有配置变更，配置项已记录

## 测试情况

```bash
{test_command}
# 结果: {result}
# 覆盖率: {coverage}
```

**自测详情**:
- {self_test_item_1}
- {self_test_item_2}

## 影响面

- 对现有功能的影响: {impact}
- 是否需要协同发布: 是 / 否
- 涉及团队 / 服务: {teams_or_services}

## 回滚方案

### 代码回滚

```bash
git revert <commit-hash>
```

### 数据库回滚

```sql
{rollback_sql_or_none}
```

### 配置回滚

{config_rollback_or_none}

## 审核记录

- Code Review 报告: `workflow/{REQ-ID}-code-review.md`
- Review 结论: ✅ 通过 / 🔄 需修改
- Reviewer: @{reviewer}
```

MR 描述必须包含：

| 必填项 | 说明 |
|--------|------|
| 背景 | 为什么要做这个改动（关联知识库需求 ID） |
| 方案摘要 | 简述技术方案（详细见知识库技术文档链接） |
| 改动范围 | 改了哪些模块、哪些文件 |
| 测试情况 | 单测结果、自测过程 |
| 影响面 | 对现有功能的影响、是否需要协同发布 |
| 回滚方案 | 出问题如何回滚 |
| 审核记录 | 引用 `workflow/{REQ-ID}-code-review.md` 结论 |

---

## 执行步骤

### Step 7.1: 整理提交历史

```bash
# 查看当前分支相对集成分支的改动
# 根据 03-git-workflow.md 中的映射关系，确定实际集成分支名称
git log {集成分支}..HEAD --oneline

# 必要时整理 commit（squash / rebase）
git rebase -i {集成分支}
```

### Step 7.2: 推送研发分支

```bash
# 根据 03-git-workflow.md 中的命名规范
git push origin {研发分支名}
```

### Step 7.3: 通过 GitLab MCP 创建 MR

```
调用工具：gitlab_create_mr(
    project_path="{org}/{project}",
    source_branch="feature/{iteration}/{req-id}-{user}-{desc}",
    target_branch="feature/{iteration}/work",  # 迭代工作分支，见 03-git-workflow.md
    title="{type}({scope}): {subject}",
    description=<按本 Step 内置结构填写的 MR 描述>,
    reviewer_usernames=["{Step 6 审查人的 GitLab 用户名}"],
    labels="{标签，如 enhancement,bug}"
)
```

**MR 创建清单**：

1. 通过 `gitlab_create_mr` 工具创建 MR（**禁止手动在 Web 页面操作**）
2. `target_branch` 固定为迭代工作分支（`feature/{iteration}/work`），不得直接往基础分支提交
3. 分支命名必须与 `03-git-workflow.md` 中的规范一致
4. `reviewer_usernames` 填入 Step 6 Code Review 的审查人 GitLab 用户名
5. 按本 Step 的“MR 描述模板”内置结构填写 MR 描述

> 📌 **若 GitLab MCP 不可用**：先检查 `.mcp.json` 中是否配置了
> `GITLAB_TOKEN`。如未配置，引导用户执行 `inject_gitlab_mcp` 完成配置。

### Step 7.4: CI 检查

MR 创建后自动触发 GitLab CI 流水线，需等待：

- [ ] 构建通过
- [ ] 单元测试通过
- [ ] 代码静态检查通过（SonarQube / Checkstyle 等）
- [ ] 覆盖率达标

CI 失败需修复后重新 push，MR 会自动更新。

### Step 7.5: 等待合并

- 所有检查通过后，由 Reviewer 或有权限的同事合并
- 合并方式优先使用 **Squash Merge**（保持迭代工作分支历史整洁）
- 合并后自动删除研发分支（迭代工作分支保留至迭代结束）

---

## 产出物

- MR 已创建（通过 GitLab MCP）
- CI 全部通过
- MR 已合并到迭代工作分支（`feature/{iteration}/work`）

---

## 完成标志

- [ ] MR 已通过 GitLab MCP 创建，描述完整
- [ ] 所有前置检查项已满足
- [ ] CI 流水线全绿
- [ ] MR 已合并到迭代工作分支（`feature/{iteration}/work`）
- [ ] 研发分支已自动删除

---

## 后续动作（暂不执行，保留供后续参考）

<!--
MR 合并后：

1. **通知干系人**: 产品、测试、前端（如涉及）
2. **更新 JIRA**: 工单状态流转
3. **部署到测试环境**: 配合运维 / QA 验证
4. **关注线上监控**: 上线后 24 小时内关注告警
5. **复盘（可选）**: 复杂需求可以组织复盘，总结经验
-->

---

→ **MR 已合并** → 进入 [Step 8: 需求完成确认](step8-requirement-complete.md)

## 异常处理

### CI 持续失败

**处理**:
1. 本地复现 CI 失败原因
2. 修复后重新 push
3. 如是 CI 配置问题，联系运维

### 合并冲突

**处理**:
1. `git fetch origin`
2. `git rebase feature/{iteration}/work`（迭代工作分支）
3. 解决冲突，确保不破坏对方逻辑
4. push 后等待 CI 重新通过

### GitLab MCP 不可用

**处理**:
1. 调用 `gitlab_ping()` 检查连接
2. 检查 `.mcp.json` 中 `GITLAB_TOKEN` 是否正确
3. 如 Token 过期，引导用户在 GitLab 重新生成 PAT 并更新配置

### 合并后发现问题

**处理**:
1. 评估问题严重程度
2. 小问题：从集成分支创建新的研发分支修复
3. 大问题：触发回滚流程，参考技术文档中的回滚方案

---

🎉 **流程完成** — 返回 [CLAUDE.md](../../CLAUDE.md) 查看下一个需求
