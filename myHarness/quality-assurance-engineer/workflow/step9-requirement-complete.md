# Step 9: 需求完成

> 📋 返回导航: [工作流总览](../references/README.md)
> 前置: [Step 8: 质量报告](step8-quality-report.md) 完成
> 📋 测试角色: 质量保证工程师

---

## 上下文交接

### 本阶段输入

> ⚠️ 以下均为**强制依赖**，缺一不可，否则不得进入需求完成阶段。

| 来源 | 内容 | 获取方式 |
|------|------|----------|
| **Step 1 产出** | 测试需求分析文档 | `workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md` |
| **Step 2 产出** | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` |
| **Step 3 产出** | 测试任务分解文档 | `workflow/{REQ-ID}/{REQ-ID}-test-task-breakdown.md` |
| **Step 4 产出** | 测试准备（环境配置 + 健康检查报告 + 测试数据） | `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml`, `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md`, `workflow/{REQ-ID}/{REQ-ID}-test-data/` |
| **Step 5 产出** | API 测试报告 | `workflow/{REQ-ID}/{REQ-ID}-api-test-report.md` |
| **Step 6 产出** | 自动化测试报告 | `workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md` |
| **Step 7 产出** | Bug 跟踪汇总表（含缺陷报告）+ 测试执行记录 | `workflow/{REQ-ID}/{REQ-ID}-bug-summary.md`, `workflow/{REQ-ID}/{REQ-ID}-execution-log.md` |
| **Step 8 产出** | 质量报告 | `workflow/{REQ-ID}/{REQ-ID}-quality-report.md` |

### 本阶段产出

| 产物 | 路径 | 用途 |
|------|------|------|
| 测试完成报告 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-test-complete.md` | 测试工作总结 |

### 传递给下一阶段的关键信息

- 测试工作已完成
- 所有产出物已归档
- 知识库已更新

---

## 目标

确认测试工作全部完成，汇总所有产出物，更新知识库，输出测试完成报告。

---

## 输入

> ⚠️ 以下均为**强制依赖**，缺一不可。

1. **测试需求分析文档**（`workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md`）
2. **测试用例文档**（`workflow/{REQ-ID}/{REQ-ID}-test-cases.md`）
3. **API 测试报告**（`workflow/{REQ-ID}/{REQ-ID}-api-test-report.md`）
4. **自动化测试报告**（`workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md`）
5. **Bug 跟踪汇总表（含缺陷报告）**（`workflow/{REQ-ID}/{REQ-ID}-bug-summary.md`）
6. **质量报告**（`workflow/{REQ-ID}/{REQ-ID}-quality-report.md`）

---

## ⛓️ 前置步骤完成确认（强制）

> ⚠️ **阻断规则**：本步骤开始执行前，必须先确认 Step 1 至 Step 8 已全部完成。任一条件不满足则**阻断**，必须先完成前置步骤。

### 前置步骤产出物检查

| 前置步骤 | 必检产出物 | 检查方式 | 状态 |
|---------|-----------|---------|:----:|
| Step 1 | 测试需求分析文档 | `workflow/{REQ-ID}/{REQ-ID}-test-requirement-analysis.md` **文件存在** | ⬜ |
| Step 1 | 知识库定稿 | `knowledge_get_requirement` 确认已上传 | ⬜ |
| Step 2 | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` **文件存在** | ⬜ |
| Step 2 | 知识库定稿 | `knowledge_get_requirement` 确认 `{REQ-ID}_qa-case_{server_name}_{version}.md` 已上传 | ⬜ |
| Step 5 | API 测试报告 | `workflow/{REQ-ID}/{REQ-ID}-api-test-report.md` **文件存在** | ⬜ |
| Step 6 | 自动化测试报告 | `workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md` **文件存在** | ⬜ |
| Step 6 | 知识库定稿 | `knowledge_get_requirement` 确认 `{REQ-ID}_qa-automation/` 文件夹已上传 | ⬜ |
| Step 7 | Bug 跟踪汇总表（含缺陷报告） | `workflow/{REQ-ID}/{REQ-ID}-bug-summary.md` **文件存在且含全部章节** | ⬜ |
| Step 7 | 测试执行记录 | `workflow/{REQ-ID}/{REQ-ID}-execution-log.md` **文件存在** | ⬜ |
| Step 8 | 质量报告 | `workflow/{REQ-ID}/{REQ-ID}-quality-report.md` **文件存在** | ⬜ |
| Step 8 | 知识库定稿 | `knowledge_get_requirement` 确认 `{REQ-ID}_qa-report_{server_name}_{version}.md` 已上传 | ⬜ |
| Step 8 | 审核记录 | 质量报告末尾审核记录，结论为"✅ 通过" | ⬜ |

### 通过标准

- [ ] Step 1~2 产出物已定稿（本地 + 知识库）
- [ ] Step 5~6 测试报告已生成
- [ ] Step 6 自动化测试脚本已上传知识库定稿
- [ ] Step 7 Bug 跟踪汇总表（含缺陷报告）已生成，阻塞性 Bug 已关闭
- [ ] Step 8 质量报告已审核通过并上传知识库定稿
- [ ] 全流程无遗漏步骤

### 阻断处理

如果上述检查未通过：
1. **立即停止**本步骤执行
2. 输出缺失的产出物清单及对应的前置步骤
3. 给出明确的返回指引（指向未完成步骤的文档）
4. 所有前置步骤完成后，重新执行本检查

> 📋 **全流程确认清单**：Step 9 执行前，应能从 Step 1 到 Step 8 逐一遍历，每个步骤都有对应的产出物文件且审核通过。

### 🔐 人工确认门禁（强制）

> ⚠️ **必须人工确认，不得自动跳过。** 用户未明确确认前，不得执行本步骤的任何操作。

在执行本步骤之前，必须向用户提交确认请求：

```
═══════════════════════════════════════════════════════
  Step 9: 需求完成 — 执行确认
═══════════════════════════════════════════════════════

前置步骤完成情况：
  ✅ / ❌ Step 1~2: 需求分析 + 测试用例 — 已定稿（本地 + 知识库）
  ✅ / ❌ Step 5~6: API + 自动化测试报告 — 已生成
  ✅ / ❌ Step 7: 缺陷报告 — 已生成，阻塞性 Bug 已关闭
  ✅ / ❌ Step 8: 质量报告 — 已审核通过并上传知识库定稿

本步骤将执行：
  • 确认所有步骤完成状态
  • 知识库同步验证（所有需上传产出物已定稿）
  • 确认缺陷状态（遗留缺陷处理）
  • 最终风险评估 + 发布建议确认
  • 编写测试完成报告
  • 工作流文件处理（保留/归档/删除）

请确认是否开始执行 Step 9：
  1. ✅ 确认开始 → 进入需求完成
  2. ❌ 暂不执行 → 保留当前状态
  3. ↩️ 返回 Step 8 → 完善质量报告
```

**确认规则**：
- 用户未明确回复"确认"/"开始"/"✅"/"yes"/"y"前，**不得执行本步骤的任何操作**
- 用户选择"暂不执行"时，保留所有产出物，等待用户后续指令
- 用户选择"返回 Step 8"时，跳转到 [Step 8: 质量报告](step8-quality-report.md)

---

## 执行步骤

### Step 9.1: 确认测试完成

#### 1. 检查所有步骤完成状态

```markdown
### 步骤完成检查清单

| 步骤 | 状态 | 产出物 | 知识库状态 |
|------|------|--------|-----------|
| Step 1: 需求分析 | ✅ 完成 | test-requirement-analysis.md | ✅ 已上传 |
| Step 2: 测试用例设计 | ✅ 完成 | test-cases.md | ✅ 已上传 |
| Step 3: 任务分解 | ✅ 完成 | test-task-breakdown.md | ⬜ 本地草稿 |
| Step 4: 测试准备 | ✅ 完成 | test-config.yaml + test-data/ | ⬜ 本地文件 |
| Step 5: API 测试 | ✅ 完成 | api-test-report.md | ✅ 已上传 |
| Step 6: 自动化测试 | ✅ 完成 | automation-test-report.md | ⬜ 本地文件 |
| Step 7: 测试执行与缺陷 | ✅ 完成 | bug-summary.md（含缺陷报告） | ⬜ 本地文件 |
| Step 8: 质量报告 | ✅ 完成 | quality-report.md | ✅ 已上传 |
```

#### 2. 确认质量达标

```markdown
### 质量达标确认

| 检查项 | 状态 | 说明 |
|--------|------|------|
| 用例执行率 ≥ 95% | ✅/❌ | {百分比} |
| 用例通过率 ≥ 90% | ✅/❌ | {百分比} |
| 致命/严重缺陷数 = 0 | ✅/❌ | {数量} |
| 缺陷修复率 ≥ 85% | ✅/❌ | {百分比} |
| 质量报告已审核 | ✅/❌ | - |
```

---

### Step 9.2: 知识库同步验证（强制）

> ⚠️ **必须确认本需求所有产出物已在知识库定稿，否则不得标记完成。**

#### 1. 检查知识库文档

```
调用工具：knowledge_get_requirement(requirement_id={REQ-ID}, iteration={iteration})
```

检查返回的文档列表中是否包含以下文件：

| 产出物 | 知识库命名 | 状态 |
|--------|-----------|------|
| 测试需求分析 | `{REQ-ID}_requirement-analysis-qa_{server_name}_{version}.md` | ✅/❌ |
| 测试用例文档 | `{REQ-ID}_qa-case_{server_name}_{version}.md` | ✅/❌ |
| 测试报告（质量报告） | `{REQ-ID}_qa-report_{server_name}_{version}.md` | ✅/❌ |
| 自动化测试脚本（文件夹） | `{REQ-ID}_qa-automation/` | ✅/❌ |

#### 2. 缺失处理

```
以下产出物尚未上传知识库定稿：
  • {缺失文件1}
  • {缺失文件2}

处理：返回对应步骤重新执行审核 + 上传流程，不得跳过。
```

---

### Step 9.3: 确认缺陷状态

#### 1. 检查缺陷关闭状态

```markdown
### 缺陷状态确认

| 缺陷 ID | 标题 | 严重程度 | 状态 | 是否关闭 |
|---------|------|---------|------|---------|
| BUG-001 | {标题} | 严重 | 已验证 | ✅ |
| BUG-002 | {标题} | 一般 | 已验证 | ✅ |
| BUG-003 | {标题} | 严重 | 已关闭 | ✅ |
```

#### 2. 遗留缺陷处理

```markdown
### 遗留缺陷处理

| 缺陷 ID | 标题 | 严重程度 | 处理方式 | 说明 |
|---------|------|---------|---------|------|
| BUG-004 | {标题} | 轻微 | 延期修复 | 影响较小，下个版本修复 |
| BUG-005 | {标题} | 一般 | 已知问题 | 已告知产品，接受风险 |
```

---

### Step 9.4: 评估发布风险

#### 1. 最终风险评估

```markdown
### 最终风险评估

| 风险项 | 风险等级 | 处理状态 | 说明 |
|--------|---------|---------|------|
| 遗留轻微缺陷 | 低 | 已接受 | 产品已确认 |
| 性能略低于预期 | 低 | 已优化 | 满足最低要求 |
```

#### 2. 发布建议确认

```markdown
### 发布建议

**最终建议**: {✅ 可以发布 / ⚠️ 有条件发布 / ❌ 不建议发布}

**发布条件**:
- [x] 所有测试步骤已完成
- [x] 质量指标达标
- [x] 致命/严重缺陷已关闭
- [x] 质量报告已审核
- [x] 知识库已更新

**遗留问题**:
1. {问题1} — 影响: {影响说明} — 处理: {处理方式}
2. {问题2} — 影响: {影响说明} — 处理: {处理方式}
```

---

### Step 9.5: 编写测试完成报告

写入：

```
{项目根}/workflow/{REQ-ID}/{REQ-ID}-test-complete.md
```

**文档结构**：

```markdown
# {REQ-ID} 测试完成报告

## 1. 基本信息

| 字段 | 内容 |
|------|------|
| 需求 ID | {REQ-ID} |
| 需求标题 | {title} |
| 测试周期 | {开始日期} ~ {结束日期} |
| 测试负责人 | {姓名} |
| 完成日期 | {日期} |

## 2. 测试工作汇总

### 2.1 步骤完成情况

| 步骤 | 完成时间 | 产出物 | 知识库状态 |
|------|---------|--------|-----------|
| Step 1: 需求分析 | {日期} | test-requirement-analysis.md | ✅ 已上传 |
| Step 2: 测试用例设计 | {日期} | test-cases.md | ✅ 已上传 |
| Step 3: 任务分解 | {日期} | test-task-breakdown.md | ⬜ 本地草稿 |
| Step 4: 测试数据准备 | {日期} | test-data/ | ⬜ 本地文件 |
| Step 5: API 测试 | {日期} | api-test-report.md | ✅ 已上传 |
| Step 6: 自动化测试 | {日期} | automation-test-report.md | ⬜ 本地文件 |
| Step 7: 测试执行与缺陷 | {日期} | bug-summary.md（含缺陷报告） | ⬜ 本地文件 |
| Step 8: 质量报告 | {日期} | quality-report.md | ✅ 已上传 |

### 2.2 测试执行统计

| 测试类型 | 用例数 | 通过 | 失败 | 通过率 |
|----------|--------|------|------|--------|
| 功能测试 | {数量} | {数量} | {数量} | {百分比} |
| API 测试 | {数量} | {数量} | {数量} | {百分比} |
| 自动化测试 | {数量} | {数量} | {数量} | {百分比} |
| **总计** | **{总数}** | **{总数}** | **{总数}** | **{百分比}** |

### 2.3 缺陷统计

| 严重程度 | 总数 | 已修复 | 已关闭 | 遗留 |
|---------|------|--------|--------|------|
| 致命 | {数量} | {数量} | {数量} | {数量} |
| 严重 | {数量} | {数量} | {数量} | {数量} |
| 一般 | {数量} | {数量} | {数量} | {数量} |
| 轻微 | {数量} | {数量} | {数量} | {数量} |
| **总计** | **{总数}** | **{总数}** | **{总数}** | **{数量}** |

## 3. 质量指标

| 指标 | 目标值 | 实际值 | 是否达标 |
|------|--------|--------|---------|
| 用例执行率 | ≥ 95% | {百分比} | ✅/❌ |
| 用例通过率 | ≥ 90% | {百分比} | ✅/❌ |
| 缺陷修复率 | ≥ 85% | {百分比} | ✅/❌ |
| 致命/严重缺陷数 | = 0 | {数量} | ✅/❌ |
| 需求覆盖率 | ≥ 100% | {百分比} | ✅/❌ |

## 4. 知识库产出物

| 产出物 | 知识库命名 | 上传状态 |
|--------|-----------|---------|
| 测试需求分析 | `{REQ-ID}_requirement-analysis-qa_{server_name}_{version}.md` | ✅ |
| 测试用例文档 | `{REQ-ID}_qa-case_{server_name}_{version}.md` | ✅ |
| 质量报告 | `{REQ-ID}_qa-report_{server_name}_{version}.md` | ✅ |
| 自动化测试脚本 | `{REQ-ID}_qa-automation/`（文件夹） | ✅ |

## 5. 遗留问题

### 5.1 遗留缺陷

| 缺陷 ID | 标题 | 严重程度 | 处理方式 | 计划修复时间 |
|---------|------|---------|---------|-------------|
| BUG-004 | {标题} | 轻微 | 延期修复 | {日期} |
| BUG-005 | {标题} | 一般 | 已知问题 | - |

### 5.2 遗留风险

| 风险项 | 风险等级 | 影响范围 | 应对措施 |
|--------|---------|---------|---------|
| {风险1} | 低 | {范围} | {措施} |

## 6. 发布建议

**最终建议**: {✅ 可以发布 / ⚠️ 有条件发布 / ❌ 不建议发布}

**发布条件检查**:
- [x] 所有测试步骤已完成
- [x] 质量指标达标
- [x] 致命/严重缺陷已关闭
- [x] 质量报告已审核
- [x] 知识库已更新

**发布后关注**:
1. {关注点1}
2. {关注点2}

## 7. 经验总结

### 7.1 做得好的地方

1. {总结1}
2. {总结2}

### 7.2 需要改进的地方

1. {改进1}
2. {改进2}

### 7.3 后续建议

1. {建议1}
2. {建议2}

## 8. 工作流文件处理

需求 {REQ-ID} 测试工作已完成。

工作流文件位于 workflow/ 目录：
- {REQ-ID}-test-requirement-analysis.md
- {REQ-ID}-test-task-breakdown.md
- {REQ-ID}-test-cases.md
- {REQ-ID}-test-data/
- {REQ-ID}-test-config.yaml
- {REQ-ID}-env-health-check.md
- {REQ-ID}-api-test-report.md
- {REQ-ID}-automation-test-report.md
- {REQ-ID}-bug-summary.md（含缺陷报告）
- {REQ-ID}-quality-report.md
- {REQ-ID}-test-complete.md

建议：
1. 保留 — 作为测试记录
2. 归档 — 移动到 archive/ 目录
3. 删除 — 如不需要记录

---

### Step 9.6: 运行状态归档

> 📌 将本次执行摘要写入 run-state.yaml 的 `history[]`，作为后续重跑检测的权威依据。

#### 1. 读取当前状态

读取 `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml`，获取：
- `meta.mode` / `meta.run_number`
- `environment.selected`
- `kb_uploads.*.current_version`

#### 2. 追加历史记录

在 `history[]` 中追加一条本次执行摘要：

```yaml
history:
  - run_number: {run_number}
    mode: {mode}
    environment: {environment.selected}
    completed_at: "{当前时间}"
    kb_versions:
      requirement_analysis: {kb_uploads.requirement_analysis.current_version 或 "-"}
      qa_case: {kb_uploads.qa_case.current_version 或 "-"}
      qa_automation: "-"
      qa_report: {kb_uploads.qa_report.current_version 或 "-"}
```

#### 3. 更新 meta

```yaml
meta:
  updated_at: "{当前时间}"
```

#### 4. 输出摘要

向用户展示本次执行摘要：

```
═══════════════════════════════════════════════════════
  REQ-{REQ-ID} 执行摘要已归档
═══════════════════════════════════════════════════════

执行序号: 第 {run_number} 次
运行模式: {mode}
测试环境: {environment.selected}
完成时间: {当前时间}

KB 文档版本:
  • 需求分析: {version}
  • 测试用例: {version}
  • 自动化脚本: 已上传
  • 质量报告: {version}

历史执行记录:
  • 第 1 次: {env} ({date})
  • 第 2 次: {env} ({date})
  ...

run-state.yaml 已更新，下次执行时将自动检测。
```

---

### Step 9.7: 审核请求（强制）

> ⚠️ **必须人工审核，不可跳过。本步骤为需求测试工作的最终确认。**

向用户提交审核：

```
═══════════════════════════════════════════════════════
  REQ-{REQ-ID} 需求完成 — 最终确认
═══════════════════════════════════════════════════════

全流程完成情况：
  ✅ / ❌ Step 1: 需求分析 — 已定稿上传知识库
  ✅ / ❌ Step 2: 测试用例设计 — 已定稿上传知识库
  ✅ / ❌ Step 3: 任务分解 — 本地草稿已审核
  ✅ / ❌ Step 4: 测试准备 — 环境就绪，数据就绪
  ✅ / ❌ Step 5: API 测试 — 报告已生成
  ✅ / ❌ Step 6: 自动化测试 — 脚本已上传知识库
  ✅ / ❌ Step 7: 测试执行与缺陷 — 阻塞性Bug已关闭
  ✅ / ❌ Step 8: 质量报告 — 已定稿上传知识库

知识库同步验证：
  ✅ / ❌ 测试需求分析: {REQ-ID}_requirement-analysis-qa_{server}_v{version}.md
  ✅ / ❌ 测试用例文档: {REQ-ID}_qa-case_{server}_v{version}.md
  ✅ / ❌ 质量报告: {REQ-ID}_qa-report_{server}_v{version}.md
  ✅ / ❌ 自动化测试脚本: {REQ-ID}_qa-automation/（文件夹）

质量指标：
  • 用例执行率: {pct}%（目标 ≥ 95%）
  • 用例通过率: {pct}%（目标 ≥ 90%）
  • 缺陷修复率: {pct}%（目标 ≥ 85%）
  • 致命/严重缺陷: {n} 个（目标 = 0）

遗留问题：
  {如有遗留缺陷或风险，列出}

发布建议: {✅ 可以发布 / ⚠️ 有条件发布 / ❌ 不建议发布}

请确认需求测试工作是否完成：
  1. ✅ 确认完成 → 归档运行状态，需求测试工作结束
  2. ❌ 暂不完成 → 保留当前状态，等待后续指令
  3. ↩️ 返回指定步骤 → 请说明需要补充的步骤编号
```

**确认规则**：
- 用户未明确回复"确认"/"完成"/"✅"/"yes"/"y"前，**需求不得标记为完成**
- 全流程所有步骤均已完成，才可提交此确认请求
- 确认完成后，执行 Step 9.6 运行状态归档（如尚未执行）

---

## 产出物

| 产物 | 路径 | 说明 |
|------|------|------|
| 测试完成报告 | `workflow/{REQ-ID}/{REQ-ID}-test-complete.md` | 测试工作总结 |

> 🔄 **重跑行为**: 同一需求同一环境重跑时，测试完成报告为**原地覆盖更新**。需求关闭后，历史版本产出物按 [archive-rules.yaml](../../config/archive-rules.yaml) 归档到 `archive/` 子目录。
>
> 📦 **归档时机**: 当需求禅道状态变更为 `closed/done` 时，将不再需要的报告类文件移入 `workflow/{REQ-ID}/archive/v{version}/`。

---

## 完成标志

- [ ] 所有测试步骤已完成
- [ ] 质量指标达标
- [ ] 知识库同步验证通过
- [ ] 致命/严重缺陷已关闭
- [ ] 遗留问题已记录
- [ ] 发布建议已明确
- [ ] 测试完成报告已生成
- [ ] 已执行审核请求（Step 9.7），用户已明确确认"完成"
- [ ] 运行状态已归档（run-state.yaml history[]）
- [ ] 工作流文件已处理（保留/归档/删除）

---

## 注意事项

1. **知识库验证**: 必须确认所有需上传的产出物已定稿
2. **缺陷关闭**: 致命/严重缺陷必须关闭后才能标记完成
3. **遗留记录**: 遗留问题和风险必须明确记录
4. **发布谨慎**: 发布建议必须基于质量报告结论
5. **经验总结**: 总结测试过程中的经验和改进点
6. **运行状态保留**: `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml` 不删除，供后续重跑检测使用

---

## 异常处理

### 知识库文档缺失

```
以下产出物尚未上传知识库定稿：
  • {缺失文件1}
  • {缺失文件2}

处理：返回对应步骤重新执行审核 + 上传流程，不得跳过。
```

### 存在未关闭的严重缺陷

```
存在 {数量} 个未关闭的严重缺陷：
  • BUG-{ID1}: {标题}
  • BUG-{ID2}: {标题}

处理：
  1. 不建议标记完成
  2. 优先修复并验证缺陷
  3. 缺陷关闭后重新执行本步骤
```

---

→ **需求 {REQ-ID} 测试工作已完成** → [返回工作流总览](../references/README.md)
