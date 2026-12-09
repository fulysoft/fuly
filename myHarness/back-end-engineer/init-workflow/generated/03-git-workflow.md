# {序号} - Git 工作流

> 返回主入口: [CLAUDE.md](../../CLAUDE.md)

---

## 仓库地址

```
SSH:   {ssh_url}
HTTPS: {https_url}
```

---

## 分支策略

> ⚠️ **本章节内容需要向用户澄清确认后填写**，以下为参考规范。

### 分支层级结构

```
{base_branch} ────────────────────────────────────────────── （最源头的基础分支）
      │                                                        向用户确认
      │
      └── feature/{iteration}/work ─────────────────────────── （迭代工作分支/集成分支）
              │
              ├── feature/{iteration}/{req-id}-{user}-{desc}  （研发分支 A）
              ├── feature/{iteration}/{req-id}-{user}-{desc}  （研发分支 B）
              └── ...
```

### 分支定义

| 分支类型 | 来源 | 目标 | 生命周期 | 说明 |
|---------|------|------|---------|------|
| `{base_branch}` | — | — | 永久 | **最源头的基础分支**，每个项目不同 |
| `feature/{iteration}/work` | `{base_branch}` | `{base_branch}`（迭代结束后） | 迭代周期 | 迭代工作分支/集成分支 |
| `feature/{iteration}/{req-id}-{user}-{desc}` | `feature/{iteration}/work` | `feature/{iteration}/work` | 需求周期 | 个人研发分支 |

### 向用户确认清单

```
请确认本项目的分支策略：

1. 最源头的基础分支（{base_branch}）是哪个？
   （所有迭代工作分支从此分支创建，迭代结束后合并回此分支）
   - fj_uat
   - main
   - master
   - develop
   - 其他: ____

2. 当前是否使用迭代工作分支模式？
   - 是 → 使用 feature/{iteration}/work 作为集成分支
   - 否 → 直接使用基础分支作为集成分支（所有研发分支直接 MR 到基础分支）

3. 如果使用迭代工作分支模式：
   - 迭代工作分支命名格式: feature/{iteration}/work
   - 迭代号格式: {iteration_format}（如 v1.0, 2024Q1 等）
```

### 本项目配置

> 📌 **以下配置在 init 阶段由用户确认后填写**

```yaml
base_branch: {base_branch}           # 最源头的基础分支
integration_branch: feature/{iteration}/work  # 迭代工作分支（集成分支）
dev_branch_pattern: feature/{iteration}/{req-id}-{user}-{desc}  # 研发分支模式
```

---

## 分支命名规范（强制）

```
feature/{iteration-version}-{requirement-id}-{git-username}-{description}
release/{version}
hotfix/{description}
```

| 字段 | 说明 | 示例 |
|------|------|------|
| iteration-version | 迭代版本号（与知识库同源） | `v1.0` |
| requirement-id | 需求 ID（与知识库同源） | `REQ001` |
| git-username | 开发者 Git 账号 | `zhangsan` |
| description | 简短英文描述（kebab-case，≤ 30 字符） | `add-invoice-api` |

**示例**：

```
feature/v1.0/REQ001-zhangsan-add-invoice-api
feature/v1.0/REQ002-lisi-fix-login-redirect
feature/v1.1-REQ003-wangerup-refactor-order-service
```

> 📌 **description 字段必须使用英文**（kebab-case），不得包含中文。
> 参考知识库同源机制：所有标识符在整条链路中保持一致，分支名中的
> `iteration-version` 和 `requirement-id` 必须与知识库中对应需求的
> 迭代版本和需求 ID 完全一致，确保可追溯。

**向用户确认清单**：

```
请确认分支命名规范：

1. 分支命名格式是否采用：
   feature/{迭代版本}-{需求ID}-{Git账号}-{英文描述}？
   例: feature/v1.0/REQ001-zhangsan-add-invoice-api

2. 当前 Git 账号名称是：____

3. 是否有现有的分支命名习惯需要保留？
   - 有 → 请描述现有规范
   - 无 → 采用上述规范
```

---

## Commit 消息规范

```
{type}({scope}): {subject}

类型:
  feat     新功能
  fix      修复 Bug
  refactor 重构
  docs     文档
  test     测试
  chore    构建/工具
  style    格式调整
  perf     性能优化
```

---

## MR 流程

### 日常开发 MR（研发分支 → 迭代工作分支）

```
1. 从 feature/{iteration}/work 创建个人研发分支
   git checkout -b feature/{iteration}/{req-id}-{user}-{desc}

2. 开发完成后，通过 GitLab MCP 创建 MR：
   研发分支 → feature/{iteration}/work

3. Code Review 通过

4. 合并到 feature/{iteration}/work
```

**GitLab MCP 创建 MR**：

```
调用 GitLab MCP 工具，向项目对应路径创建合并请求：
  - source_branch: feature/{iteration}/{req-id}-{user}-{desc}
  - target_branch: feature/{iteration}/work
  - title: {type}({scope}): {subject}
  - description: 使用下方 MR 描述模板
```

> 📌 **所有 MR 必须通过 GitLab MCP 创建**，不得手动在 GitLab Web 页面操作。
> 迭代号 `{iteration}` 遵循同源机制，必须与知识库中的迭代版本一致。

### 迭代结束 MR（迭代工作分支 → 基础分支）

```
1. 迭代所有需求完成后，通过 GitLab MCP 创建 MR：
   feature/{iteration}/work → {base_branch}

2. 合并后，迭代工作分支可删除或保留

3. 下一个迭代从 {base_branch} 创建新的迭代工作分支
```

> ⚠️ **迭代结束 MR 需要项目负责人审批**，确保所有需求已完成且测试通过。

**PR 描述模板**:

```markdown
## 变更内容
{描述做了什么}

## 变更原因
{描述为什么做}

## 测试方式
{描述如何测试}

## 影响范围
{描述影响面}
```

---

## Tag 版本规范

```
格式: v{major}.{minor}.{patch}

major: 不兼容的 API 变更
minor: 向下兼容的功能新增
patch: 向下兼容的问题修复
```

---

## 发布流程

```bash
# 1. 创建 release 分支
git checkout -b release/{version} develop

# 2. 版本号更新 + 测试
# 3. 合并到 main 并打 Tag
git checkout main
git merge --no-ff release/{version}
git tag -a v{version} -m "Release v{version}"

# 4. 合并回 develop
git checkout develop
git merge --no-ff release/{version}
```
