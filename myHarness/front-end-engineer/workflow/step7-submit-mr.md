# Step 7: Submit MR

> 返回主控: [master.md](../master.md) 前置: [Step 6: Lint & Build](step6-lint-build.md) 通过 📱 端类型: 查阅 CLAUDE.md `<!-- fuly-harness:device-profile -->` 区块

---

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
| --- | --- | --- |
| Step 6 产出 | 构建通过确认 | Step 6 完成标志 |
| Step 5 产出 | 变更文件清单 | Step 5 上下文交接信息 |
| Git 工作流 | 分支策略、MR 规范 | `03-git-workflow.md` |
| GitLab MCP | 创建 MR | `gitlab_create_mr` |
| 端类型配置 | 用于 MR 描述中的适配说明 | CLAUDE.md `<!-- fuly-harness:device-profile -->` |

### 本阶段产出

| 产物 | 路径 | 用途 |
| --- | --- | --- |
| MR | GitLab 上创建的 Merge Request | 代码合并请求 |

### 传递给下一阶段的关键信息

- MR 链接
- 合并状态
- 是否有合并冲突

### 📌 上下文清理

进入 Step 7 时，可释放：
- MR 的详细讨论（保留合并结果）

---

## 目标

推送代码并通过 GitLab MCP 创建 Merge Request，将研发分支合并到迭代工作分支。

---

## 分支规范

> 项目特定分支策略详见 `.claude/project-info/03-git-workflow.md`，包括"分支层级结构"章节。

### 分支层级

| 分支类型 | 说明 | 来源 | 目标 |
| --- | --- | --- | --- |
| `{base_branch}` | 最源头的基础分支 | — | — |
| `feature/{iteration}/work` | 迭代工作分支（集成分支） | `{base_branch}` | `{base_branch}`（迭代结束后） |
| `feature/{iteration}/{req-id}-{user}-{desc}` | 个人研发分支 | `feature/{iteration}/work` | `feature/{iteration}/work` |

### MR 目标分支

| MR 类型 | source_branch | target_branch |
| --- | --- | --- |
| 日常开发 MR | `feature/{iteration}/{req-id}-{user}-{desc}` | `feature/{iteration}/work` |
| 迭代结束 MR | `feature/{iteration}/work` | `{base_branch}` |

> 📌 **重要**：日常开发 MR 的 `target_branch` 固定为迭代工作分支（`feature/{iteration}/work`）， 不是直接合并到基础分支。迭代结束后再通过迭代结束 MR 合并到基础分支。

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| iteration | 知识库同源 | 迭代版本号（如 `v1.0`） |
| req-id | 知识库同源 | 需求 ID（如 `REQ001`） |
| user | Git 账号 | 开发者账号名 |
| desc | 自填 | 简短英文描述（kebab-case，≤ 30 字符，禁止中文） |

> 📌 **分支值来源**：具体的 `{base_branch}` 和 `{iteration}` 格式从 `.claude/project-info/03-git-workflow.md` 中的"本项目配置"章节获取。

---

## 输入

1. Step 6 构建通过的确认
2. Git 工作流规范（`03-git-workflow.md`）
3. 端类型配置

---

## 执行步骤

### Step 7.1: 提交前检查（强制）

> ️ **以下检查项必须全部通过，才能创建 MR。**

| # | 检查项 | 验证方式 |
| --- | --- | --- |
| 1 | Step 6 构建通过（`npm run build` 成功） | 确认 dist/ 产物完整 |
| 2 | 无 TypeScript 编译错误 | `npx tsc --noEmit` |
| 3 | 无 ESLint 错误 | `npm run lint` |
| 4 | 无调试代码（`console.log`、`debugger`、注释掉的代码块） | `grep -rn "console.log\ | debugger" src/` |
| 5 | 无 secrets 或凭证硬编码 | `grep -rn "password\ | secret\ | token" src/` |
| 6 | 无与本需求无关的文件变更 | `git diff --name-only` 检查文件列表 |
| 7 | Commit message 符合规范 | 参照 `03-git-workflow.md` |
| 8 | 端类型适配已验证 | 在目标端类型的视口下确认布局和交互正常 |

```
检查未通过项：
  • {检查项 N}: {具体问题}

处理：修复后重新检查，不得跳过。
```

### Step 7.2: 推送代码到远程

```bash
# 确保本地分支是最新的
git fetch origin

# 推送当前分支
git push origin {current_branch}
```

### Step 7.3: 通过 GitLab MCP 创建 MR

> ️ **所有 MR 必须通过 GitLab MCP 创建，禁止手动在 GitLab Web 页面操作。**

```
调用工具：gitlab_create_mr(
    project_path="{org}/{project}",
    source_branch="feature/{iteration}/{req-id}-{user}-{desc}",
    target_branch="feature/{iteration}/work",  # 迭代工作分支，见 03-git-workflow.md
    title="{type}({scope}): {description} — {REQ-ID}",
    description=<按下方 MR 描述模板填写>,
    reviewer_usernames=["{审查者的 GitLab 用户名}"],
    labels="{标签，如 enhancement,bug}"
)
```

**MR 创建清单**：

1. 通过 `gitlab_create_mr` 工具创建 MR（**禁止手动在 Web 页面操作**）
2. `target_branch` 固定为迭代工作分支（`feature/{iteration}/work`），不得直接往基础分支提交
3. 分支命名必须与 `03-git-workflow.md` 中的规范一致
4. `reviewer_usernames` 填入审查者的 GitLab 用户名
5. 按下方"MR 描述模板"填写 MR 描述

**MR 标题格式**:
```
{type}({scope}): {description} — {REQ-ID}
```

**MR 描述模板**:
```markdown
## 需求信息
- 需求 ID: {REQ-ID}
- 需求标题: {title}
- 端类型: {PC / PAD / PDA}

## 关联文档
- PRD: {知识库 PRD 链接}
- Gap 分析: {知识库 Gap 分析链接}
- 技术方案: {知识库技术文档链接}

## 变更内容
{本次变更的简要说明}

## 变更文件
- {文件1} — {说明}
- {文件2} — {说明}

## 适配说明
- 端类型: {PC / PAD / PDA}
- {布局/交互/性能适配说明}

## 影响面
- 对现有功能的影响: {impact}
- 是否需要协同发布: 是 / 否
- 涉及团队 / 服务: {teams_or_services}

## 构建情况
- TypeScript 编译: 通过
- ESLint 检查: 通过
- 生产构建: 通过

## 回滚方案
- 代码回滚: `git revert {merge_commit}` 即可回滚
- 配置变更: {如有配置变更，说明回滚方式}
- 数据影响: {是否涉及数据变更，如何回滚}

## Checklist
- [ ] 提交前检查全部通过（Step 7.1）
- [ ] 端类型适配已验证
- [ ] 无 TypeScript 编译错误
- [ ] 无 ESLint 错误
- [ ] 生产构建成功
- [ ] 无调试代码和凭证泄漏
- [ ] 回滚方案已明确
```

> 📌 **若 GitLab MCP 不可用**：先检查 `.mcp.json` 中是否配置了 `GITLAB_TOKEN`。如未配置，引导用户执行 `inject_gitlab_mcp` 完成配置。

### Step 7.4: CI 检查

MR 创建后自动触发 GitLab CI 流水线，需等待：

- [ ] 构建通过
- [ ] Lint 检查通过
- [ ] 代码静态检查通过（如有 SonarQube 等）
- [ ] 产物体积在合理范围

CI 失败需修复后重新 push，MR 会自动更新。

### Step 7.5: 等待合并

```
MR 已创建：{MR_URL}

信息：
  • 标题: {MR 标题}
  • 源分支: {source_branch}
  • 目标分支: {target_branch}
  • 端类型: {device_type}
  • 审查者: {reviewers}

请审查者审阅。
```

合并方式优先使用 **Squash Merge**（保持迭代工作分支历史整洁）。

---

## 产出物

| 产物 | 说明 |
| --- | --- |
| Merge Request | GitLab 上的 MR |

---

## 完成标志

- [ ] **提交前检查全部通过**（Step 7.1 的 8 项检查）
- [ ] 代码已推送到远程
- [ ] MR 已通过 GitLab MCP 创建，描述完整
- [ ] `target_branch` 为迭代工作分支（`feature/{iteration}/work`）
- [ ] CI 流水线通过
- [ ] 无合并冲突（或冲突已解决）
- [ ] 审查者已通知

---

## 注意事项

1. **端类型说明**: MR 描述中必须包含端类型信息，方便审查者关注适配问题
2. **原子 MR**: 一个 MR 对应一个需求，不混合多个需求的变更
3. **及时响应**: MR 创建后关注审查反馈，及时修改
4. **target_branch 校验**: 创建 MR 前务必确认目标分支为迭代工作分支，不是基础分支

---

## 异常处理

### MR 审查被拒

```
MR 审查反馈：
  • {审查意见1}
  • {审查意见2}

处理：
  1. 返回 Step 5 修改代码
  2. 重新执行 Step 6 构建验证
  3. 更新 MR
```

### 合并冲突

```
处理：
  1. git fetch origin
  2. git rebase feature/{iteration}/work（迭代工作分支）
  3. 解决冲突，确保不破坏对方逻辑
  4. 重新执行 Step 6 构建验证
  5. push 后等待 CI 重新通过
```

### CI 持续失败

```
处理：
  1. 本地复现 CI 失败原因
  2. 修复后重新 push
  3. 如是 CI 配置问题，联系运维
```

### GitLab MCP 不可用

```
处理：
  1. 调用 gitlab_ping() 检查连接
  2. 检查 .mcp.json 中 GITLAB_TOKEN 是否正确
  3. 如 Token 过期，引导用户在 GitLab 重新生成 PAT 并更新配置
  4. 如未配置，引导用户执行 inject_gitlab_mcp 完成配置
```

---

→ **Step 7 已完成** → 进入 [Step 8: 确认完成](step8-requirement-complete.md)
