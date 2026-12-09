# 任务拆解模板

> 使用说明: 基于 Step 2 已定稿的后端技术文档，拆解为可执行的开发任务。每个任务一行，按依赖顺序排列。
> 本文件仅作为本地草稿，用于用户审核，**不上传知识库**。

---

## 基本信息

| 字段 | 内容 |
|------|------|
| 需求 ID | {REQ-ID} |
| 迭代版本 | {iteration} |
| 同源依据 | 知识库 {REQ-ID}_tech-doc-back-end_{server-name}_{version}.md |
| 作者 | {知识库作者} |
| 拆解人 | ____ |
| 拆解时间 | YYYY-MM-DD |
| 审核状态 | 未审核 / 已通过 \| 审核时间: YYYY-MM-DD |

---

## 任务概览

| # | 任务名称 | 类型 | 依赖 | 优先级 | 工作量 | 状态 |
|---|---------|------|------|--------|--------|------|
| 1 | ____ | db | — | P0 | S/M/L/XL | TODO |
| 2 | ____ | mapper | #1 | P0 | S | TODO |
| 3 | ____ | service | #2 | P0 | M | TODO |
| 4 | ____ | controller | #3 | P0 | S | TODO |
| 5 | ____ | test | #3 | P1 | M | TODO |
| ... | ... | ... | ... | ... | ... | ... |

### 工作量说明

| 级别 | 含义 |
|------|------|
| S | < 1 天 |
| M | 1-3 天 |
| L | 3-7 天 |
| XL | > 7 天（应继续拆分） |

### 任务类型说明

| 类型 | 含义 |
|------|------|
| db | 数据库变更（DDL / migration / 刷数） |
| mapper | Mapper 接口 + XML 文件 |
| service | Service 接口与实现 |
| controller | Controller 接口与参数校验 |
| test | 单元测试 / 集成测试 |
| config | 配置变更（application.yml 等） |
| doc | 文档更新（Swagger / README） |

---

## 任务详情

> 每个任务一段，包含：描述、对应技术文档章节、验收标准、依赖、风险点。

### Task 1: {任务名称}

- **类型**: db / mapper / service / controller / test / config / doc
- **描述**:
  ____
- **对应技术文档章节**: §____
- **验收标准**:
  - [ ] ____
  - [ ] ____
- **依赖**: 无 / #____
- **风险点**: ____

### Task 2: {任务名称}

- **类型**: ____
- **描述**:
  ____
- **对应技术文档章节**: §____
- **验收标准**:
  - [ ] ____
- **依赖**: #____
- **风险点**: ____

---

## 依赖关系图

> 用文字描述任务之间的依赖关系（DAG），确保无循环。

```
Task 1 (db)
   ↓
Task 2 (mapper)
   ↓
Task 3 (service) → Task 5 (test)
   ↓
Task 4 (controller)
```

---

## 待确认项

> 拆解过程中需要与技术负责人 / 产品确认的问题，在审核时逐项排除。

- [ ] {待确认项描述}
- [ ] {待确认项描述}

---

## Git Commit 规范

### 任务与 Commit 对应关系

每个任务完成后，使用以下格式提交：

| 任务 ID | 任务描述 | Commit Message |
|--------|---------|---------------|
| Task 1 | 创建订单表 | `feat(db): add order table` |
| Task 2 | 实现 OrderMapper | `feat(mapper): add order mapper` |
| Task 3 | 实现 OrderService | `feat(service): implement order creation logic` |
| Task 4 | 实现 OrderController | `feat(api): add order endpoint` |
| Task 5 | 编写 OrderService 测试 | `test(service): add unit tests for OrderService` |

### Commit Message 格式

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

### 提交频率

- 每完成一个任务就 commit 一次
- 不要等到所有任务完成才 commit
- 在 MR 前确保所有更改已 push 到远端
- 详细流程参见 `step4-coding.md` 和 `step5-unit-test.md`

---

## 审核记录

> 📌 审核信息已合并至文档头部「审核状态」字段。
