# 03 - Git 工作流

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
   - 否 → 直接使用基础分支作为集成�