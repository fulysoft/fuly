# 技能规范索引

> 质量保证工程师工作流中使用的所有测试规范技能，均为内部权威规范文档。

---

## 技能清单

| 技能 | 文件 | 适用步骤 | 说明 |
|------|------|---------|------|
| 需求分析规范 | [requirement-analysis-spec.md](requirement-analysis-spec.md) | Step 1 | 需求分类、文档质量审计、状态机分析、测试数据编目 |
| 测试用例设计规范 | [test-case-design-spec.md](test-case-design-spec.md) | Step 2 | 用例命名、优先级定义、覆盖要求、模板格式 |
| 任务分解规范 | [task-breakdown-spec.md](task-breakdown-spec.md) | Step 3 | 用例聚类、五维依赖模型、工作量评估、Subagent 编排 |
| 环境配置规范 | [environment-config-spec.md](environment-config-spec.md) | Step 4 | 环境选择矩阵、配置继承机制、健康检查、Mock 服务 |
| 测试数据规范 | [test-data-spec.md](test-data-spec.md) | Step 4 | 数据分类体系、数据工厂模式、脱敏规则、生命周期管理 |
| API 测试规范 | [api-test-spec.md](api-test-spec.md) | Step 5 | 请求/响应格式、状态码、认证、超时、性能基线 |
| 自动化测试规范 | [automation-test-spec.md](automation-test-spec.md) | Step 6 | 框架选择、Page Object 模式、数据驱动、IMS 专项 |
| 测试执行规范 | [test-execution-spec.md](test-execution-spec.md) | Step 7 | 测试轮次、冒烟/功能/回归测试、执行环境顺序 |
| 缺陷管理规范 | [defect-management-spec.md](defect-management-spec.md) | Step 7 | 缺陷生命周期、禅道提单、跨阶段去重、回归验证关闭、手工测试跟进 |
| 质量报告规范 | [quality-report-spec.md](quality-report-spec.md) | Step 8 | 质量指标计算、缺陷分析、风险评估、发布建议 |
| IMS 数据发现 | [ims-data-discovery.md](ims-data-discovery.md) | Step 4/5/6 | IMS 平台数据实体识别与发现 |
| IMS 选择器收集 | [ims-selector-collection.md](ims-selector-collection.md) | Step 6 | IMS UI 选择器收集与管理 |
| IMS Token 提取 | [ims-token-extraction.md](ims-token-extraction.md) | Step 5 | IMS 平台多终端 Token 提取 |

---

## 技能与工作流步骤对应关系

```
Step 1: 需求分析         ──→  requirement-analysis-spec.md
    │
Step 2: 测试用例设计     ──→  test-case-design-spec.md
    │
Step 3: 任务分解         ──→  task-breakdown-spec.md
    │
Step 4: 测试准备         ──→  environment-config-spec.md
	    │                       test-data-spec.md
	    │
Step 5: API 测试         ──→  api-test-spec.md
    │
Step 6: 自动化测试       ──→  automation-test-spec.md
    │
Step 7: 测试执行与缺陷   ──→  test-execution-spec.md
    │                        defect-management-spec.md
    │
Step 8: 质量报告         ──→  quality-report-spec.md
    │
Step 9: 需求完成
```
> 📌 Step 4 对应两个技能：环境配置规范 + 测试数据规范。Step 5 可配合 IMS Token 提取。Step 6 可配合 IMS 选择器收集。
> 📌 Step 7 对应两个技能：测试执行规范覆盖测试轮次和流程，缺陷管理规范覆盖缺陷从发现到关闭的完整链路。

---

## 使用说明

1. 每个技能文档包含该领域的**完整规范**和**默认回退规则**
2. 当规范文件不完整时，使用各文档末尾的"规范不可用时的默认规则"章节
3. 工作流步骤通过 `QA SKILL` 引用对应的技能规范文档
4. 技能文档是**声明式规范**，不包含执行流程（执行流程在工作流文档中定义）
