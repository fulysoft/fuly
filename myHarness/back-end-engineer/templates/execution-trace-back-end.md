# 后端需求工作流执行追踪

> 文件路径：`workflow/{REQ-ID}-execution-trace.md`。记录本次需求从 Gap 分析到 MR/完成确认的运行事实，用于定位上下文、Skill、工具、耗时、token、质量门禁和异常。
>
> 不记录密码、Token、Cookie、完整请求体、完整业务原文或工具原始响应；只记录路径、规模、脱敏摘要和错误信息。

## 1. 运行信息

| 字段 | 内容 |
|------|------|
| 运行 ID | {run_id} |
| 需求 ID / 迭代 | {REQ-ID} / {iteration} |
| 需求标题 | {title} |
| 发起 / 结束时间 | {started_at} / {finished_at} |
| 总耗时 | {total_duration} |
| 最终状态 / 停止位置 | 进行中 / 成功 / 阻塞 / 失败；Step {n} / 无 |
| 评估报告 | `workflow/{REQ-ID}-evaluation.md` |

---

## 2. 阶段总览

| 阶段 | 状态 | 开始 / 结束 | 耗时 | 输入文件数 / 字符数 | 输入 Token（实测 / 估算） | 输出 Token（实测） | 缓存 / 合计 Token（实测） | 产出 / 关键结论 |
|------|------|-------------|------|---------------------|----------------------------|-------------------|---------------------------|-----------------|
| Step 1: 需求与 Gap | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 2: 技术文档 | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 3: 任务拆解 | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 4: 编码实现 | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 5: 单元测试 | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 6: Code Review | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 7: MR | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |
| Step 8: 完成确认 | {status} | {started_at} / {finished_at} | {duration} | {count} / {chars} | {actual} / {estimated} | {output_actual} | {cache_actual} / {total_actual} | {summary} |

`实测`只能填写模型平台或 API 返回的 usage；无法取得时填写`不可用`。估算只用于输入规模比较，优先使用 tokenizer；不可用时记录字符数，并以英文/代码字符数除以 4、CJK 字符数除以 1.5 的粗略值标记为“估算”。

---

## 3. 输入与上下文清单

| 阶段 | 输入 ID | 类型 | 来源 / 路径 | 加载方式 | 使用范围 | 字符数 | Token 估算 | 敏感性 | 摘要 / 作用 | 是否有效 |
|------|---------|------|-------------|----------|----------|--------|-----------|--------|-------------|----------|
| Step {n} | I-{n} | 用户输入 / 文件 / MCP 返回 / 阶段摘要 | {source} | 全量 / 摘要 / 按需片段 | {sections} | {chars} | {estimated_tokens} | 公开 / 内部 / 脱敏 | {purpose} | 是 / 否 / 待确认 |

`是否有效`表示该输入最终是否被引用、进入关键决策或正式产出；摘要传递只记录摘要本身，不重复计入原始文件。

---

## 4. Skills 使用

| 阶段 | Skill | 版本 | 触发原因 | 开始 / 结束 | 耗时 | 状态 | 产出 / 结论 |
|------|-------|------|----------|-------------|------|------|-------------|
| Step {n} | {skill_name} | {version_or_unknown} | {trigger_reason} | {started_at} / {finished_at} | {duration} | 成功 / 失败 / 跳过 | {summary} |

| 指标 | 值 |
|------|----|
| 应触发 / 实际触发 Skill | {expected_skills} / {activated_skills} |
| 漏触发 / 误触发 | {missed_count} / {unnecessary_count} |
| 路由结论 | 正确 / 需优化 |

---

## 5. Tools 与外部调用

| 阶段 | 事件 ID | 工具 / 操作 | 调用目的 | 参数摘要（脱敏） | 开始 / 结束 | 耗时 | 状态 | 返回规模 | 结果摘要 / 错误（脱敏） | 重试 | 是否有效 |
|------|---------|-------------|----------|------------------|-------------|------|------|----------|-------------------------|------|----------|
| Step {n} | E-{n} | {tool_or_operation} | {purpose} | {sanitized_params} | {started_at} / {finished_at} | {duration} | 成功 / 失败 / 跳过 | {result_count_or_chars} | {summary_or_error} | 0 | 是 / 否 / 待确认 |

| 指标 | 值 |
|------|----|
| 调用总数 / 成功 / 失败 / 重试 | {total} / {success} / {failed} / {retries} |
| 总耗时 / 最慢调用 | {duration} / {operation} ({operation_duration}) |
| 有效 / 无效 / 重复调用 | {effective} / {ineffective} / {duplicate} |
| 可靠性结论 | {reliability_summary} |

---

## 6. 关键决策、质量门禁与核心数据

| 阶段 | 决策 / 门禁 | 输入依据 | 结论 | 责任方 | 是否阻塞 | 关联产出 / Gap / 任务 |
|------|-------------|----------|------|--------|----------|------------------------|
| Step {n} | {decision} | {evidence} | {outcome} | {owner} | 是 / 否 | {reference} |

| 指标 | 值 |
|------|----|
| Gap（P0 / P1 / P2）与未关闭项 | {p0} / {p1} / {p2}；{open_gaps} |
| 技术文档 / API / 数据库变更 | {tech_doc_path}；{api_count}；{db_changes} |
| 任务（总数 / 完成 / 阻塞） | {tasks_total} / {tasks_done} / {tasks_blocked} |
| 代码变更（模块 / 文件 / commit） | {modules} / {files} / {commits} |
| 测试（新增 / 通过 / 失败 / 覆盖） | {tests_added} / {tests_passed} / {tests_failed} / {coverage} |
| Review（结论 / 阻塞问题） | {review_result} / {blocking_issues} |
| MR / CI / 合并状态 | {mr_url} / {ci_status} / {merge_status} |

---

## 7. 异常、重试与最终复盘

| 时间 | 阶段 | 现象 | 影响 | 处理 / 重试 | 最终结果 |
|------|------|------|------|-------------|----------|
| {timestamp} | Step {n} | {issue} | {impact} | {action} | {outcome} |

- 最慢环节：{slowest_step}，耗时 {duration}，原因：{reason}
- 最大上下文输入：{largest_input}，{chars} 字符 / {estimated_tokens} 估算 Token；可优化方式：{reduction_action}
- Skill 路由：漏触发 {missed_count} 个、误触发 {unnecessary_count} 个；后续：{skill_follow_up}
- 工具效率：有效 / 无效 / 重复调用 {effective} / {ineffective} / {duplicate}；后续：{tool_follow_up}
- 交付结论：{delivery_summary}
