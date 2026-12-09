# 后端需求工作流评估报告

> 文件路径：`workflow/{REQ-ID}-evaluation.md`。基于执行追踪、Gap 分析、技术文档、任务、代码、测试、Review 和 MR 评估 workflow/spec 效果。运行事实以追踪文件为准；主观评分必须保留证据和评分人。

## 1. 评估信息与版本对照

| 字段 | 内容 |
|------|------|
| 需求 ID / 迭代 | {REQ-ID} / {iteration} |
| 运行追踪 | {execution_trace_path} |
| 上游 / 交付物 | {gap_path}；{tech_doc_path}；{task_path}；{mr_url} |
| 评估时间 / 评分人 | {evaluated_at} / 模型自评 / 人工 / 混合 |
| 评估状态 | 进行中 / 已完成 / 数据不足 |

| 维度 | 当前值 | 对照值 | 差异 | 可比性结论 |
|------|--------|--------|------|--------------|
| Spec / Workflow 版本 | {spec_version} | {baseline_spec_version} | {delta} | {comparable} |
| Harness / 模板版本 | {harness_version} | {baseline_template_version} | {delta} | {comparable} |
| 模型 / 模型版本 | {model_version} | {baseline_model_version} | {delta} | {comparable} |
| 输入规模（字符 / Token） | {input_size} | {baseline_input_size} | {delta} | {comparable} |

只有需求复杂度、输入规模和模型版本可比时，才可将差异归因于 spec 变更；否则标记为“不可比”。

---

## 2. 需求覆盖与依据可追溯

| 类型 | 输入项总数 | 已覆盖 | 可回链 | 缺失 / 无依据 | 覆盖率 | 证据 |
|------|------------|--------|--------|---------------|--------|------|
| 需求 / 验收 | {total} | {covered} | {grounded} | {missing} | {rate} | {references} |
| 业务规则 / Gap | {total} | {covered} | {grounded} | {missing} | {rate} | {references} |
| 技术方案 / API / 数据库 | {total} | {covered} | {grounded} | {missing} | {rate} | {references} |
| 任务 / 代码 / 测试 | {total} | {covered} | {grounded} | {missing} | {rate} | {references} |

| 追溯 ID | 输入或结论 | 对应 Gap / 技术文档 / 任务 / 代码 / 测试 | 依据路径或事件 ID | 状态 |
|---------|------------|--------------------------------------------|--------------------|------|
| T-1 | {item} | {implementation_link} | {reference} | 可追溯 / 缺失 / 无依据 |

可追溯率 = 可回链的关键结论数 / 关键结论总数。未标记为待确认却没有依据的结论，记为幻觉风险。

---

## 3. 上下文、Skill 与调用效率

| 指标 | 值 | 口径 / 证据 |
|------|----|-------------|
| 读取 / 有效输入字符数 | {loaded_chars} / {effective_chars} | execution-trace 输入清单 |
| 上下文有效率 | {context_efficiency} | 有效输入字符 / 读取输入字符 |
| 重复读取文件数 / 次数 | {duplicate_files} / {duplicate_reads} | 不含明确刷新 |
| 重复 Tool/MCP 调用 | {duplicate_calls} | 同目的、同参数摘要调用 |
| Skill 漏触发 / 误触发 | {missed_skills} / {unnecessary_skills} | Skills 使用表 |
| 可减少上下文或调用 | {reduction_actions} | 摘要、索引或按需读取建议 |

---

## 4. 澄清质量与门禁合规

| 指标 | 值 | 口径 / 证据 |
|------|----|-------------|
| 澄清问题数 / 已关闭 | {questions} / {closed_questions} | 用户确认或豁免 |
| 晚发现遗漏数 | {late_findings} | 应进入后续 Step 后才发现的输入/范围/规则遗漏 |
| P0 / P1 首次出现阶段 | {p0_stage} / {p1_stage} | 越晚出现，前置检查风险越高 |
| Step 1、Step 2 审核与上传 | {step1_gate} / {step2_gate} | 审核、上传事件 ID |
| 测试 / Review / MR 门禁 | {test_gate} / {review_gate} / {mr_gate} | 对应产出 |
| 门禁合规率 | {gate_compliance_rate} | 已满足门禁 / 应满足门禁 |

---

## 5. 输出质量、返工与可靠性

评分采用 1-5 分。模型自评仅作候选分，最终质量结论由人工审核确认。

| 维度 | 分数 | 评分依据 | 发现的问题 | 责任归因 |
|------|------|----------|------------|----------|
| 技术方案完整性 / 一致性 | {score} | Gap、API、数据库与核心逻辑 | {issues} | 输入 / Spec / 产出 |
| 代码与架构规范符合度 | {score} | Harness、Review 结果 | {issues} | 输入 / Spec / 产出 |
| 可测试性与测试充分度 | {score} | 验收、测试结果、覆盖率 | {issues} | 输入 / Spec / 产出 |
| 下游可执行性与上线回滚 | {score} | 任务、MR、发布信息 | {issues} | 输入 / Spec / 产出 |
| 人工修改量 | {score} | 修改文件、行数、原因 | {issues} | 输入 / Spec / 产出 |

| 轮次 | 修改阶段 / 文件 | 打回或修改原因 | 关联维度 | 是否重复问题 |
|------|-----------------|------------------|----------|--------------|
| {round} | {scope} | {reason} | {dimension} | 是 / 否 |

| 可靠性指标 | 值 | 证据 |
|------------|----|------|
| Tool 成功率 / 重试 / 人工兜底 | {success_rate} / {retries} / {manual_fallbacks} | execution-trace |
| 阻塞时长 / 最慢调用 | {blocked_duration} / {slowest_call} | execution-trace |
| CI / 测试失败次数 | {ci_failures} / {test_failures} | CI 与测试记录 |

---

## 6. 成本效率、Spec 缺陷候选与结论

| 指标 | 值 | 口径 |
|------|----|------|
| Token（输入 / 输出 / 缓存 / 合计） | {input} / {output} / {cache} / {total} | 仅平台实测；无数据标记不可用 |
| 总耗时 | {total_duration} | execution-trace |
| 每个关闭 Gap 成本 | {cost_per_gap} | Token / 耗时 ÷ 已关闭 Gap |
| 每个完成任务成本 | {cost_per_task} | Token / 耗时 ÷ 完成任务 |
| 每个测试通过项成本 | {cost_per_test} | Token / 耗时 ÷ 通过测试 |
| 每个合并 MR 成本 | {cost_per_merged_mr} | Token / 耗时 ÷ 合并 MR |

单次运行只能产生缺陷候选；只有跨样本复现、证据充分或人工确认后才能标记为已确认。

| 优先级 | Spec 缺陷候选 | 证据 | 影响 | 建议改动 | 状态 |
|--------|----------------|------|------|----------|------|
| P1 | {candidate} | {trace_or_evaluation_reference} | {impact} | {spec_change} | 候选 / 已确认 / 已修复 |

- 本次质量结论：{quality_summary}
- 本次效率结论：{efficiency_summary}
- 可归因于 spec 的问题：{confirmed_spec_issues}
- 不足以归因的问题：{unconfirmed_issues}
- 下一轮验证假设：{next_hypothesis}
