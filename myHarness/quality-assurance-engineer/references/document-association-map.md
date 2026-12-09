# 文档关联矩阵

> 修改任意 Harness 文档后，查阅本表定位所有受影响文件，确保关联文档同步更新。
>
> 最后更新: 2026-07-28

---

## 使用说明

1. 找到你修改的文件所在行
2. 查看"关联文件（需检查）"列
3. 逐一核对关联文件中是否包含了过时的引用或策略定义
4. 若关联类型为 `策略定义`，务必确保所有引用文件与源文件策略一致

---

## 关联矩阵

### 根级文件

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `meta.json` | 角色元数据（版本号、initWorkflow 阶段定义） | `master.md`, `README.md`, `IMS_TESTING_GUIDE.md` | 版本号变更需同步 README/IMS_TESTING_GUIDE；initWorkflow 阶段增删需同步 master.md | 版本同步 |
| `master.md` | 工作流主控入口（步骤总览、IMS 能力索引、阶段转换规则） | `README.md`, `references/README.md` | 步骤增删/重排需同步 README.md 和 references/README.md 的步骤总览表 | 策略定义 |
| `README.md` | 角色主页（步骤说明、设计原则、目录结构） | `master.md`, `references/README.md` | 目录结构变更需与 master.md 一致；原则变更需评估是否影响 workflow 步骤 | 策略定义 |
| `QUICKSTART.md` | 快速上手指南（环境准备、初始化流程、常见问题） | `README.md`, `IMS_TESTING_GUIDE.md`, `init-workflow/phase1-generate.md` | 初始化流程变更需同步 phase1-generate.md；账号配置变更需同步 accounts.yaml | 内容引用 |
| `IMS_TESTING_GUIDE.md` | IMS 平台测试指南（9 模块测试重点、跨模块集成） | `system-prompt.md`, `skills/*.md` | 模块测试重点变更可能影响 skills/ 中的 IMS 专项策略；版本号需与 meta.json 对齐 | 版本同步 |
| `system-prompt.md` | 角色系统提示词（核心职责、IMS 测试能力） | `IMS_TESTING_GUIDE.md`, `skills/*.md` | IMS 能力描述变更需与 IMS_TESTING_GUIDE 和 skills 一致 | 内容引用 |
| `settings.json` | Claude Code 权限配置（allow/deny Bash、env） | `workflow/step5-api-test.md`, `workflow/step6-automation-test.md` | 新增/移除命令白名单可能影响 step5/step6 中的示例命令 | 配置依赖 |

---

### 工作流步骤（workflow/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `workflow/step1-requirement-analysis.md` | 需求分析（三路径输入、IMS 需求分类/文档审计） | `master.md`, `README.md`, `references/README.md`, `templates/01-test-requirement-analysis.md`, `references/external-systems.md`, `references/template-mapping.md`, `workflow/step2-test-case-design.md` | 产出物格式变更需同步模板 01；输入依赖变更需同步 step2 的上下文交接表 | 内容引用 |
| `workflow/step2-test-case-design.md` | 测试用例设计（测试用例设计规范、IMS 优先级框架） | `master.md`, `README.md`, `references/README.md`, `templates/03-test-cases.md`, `skills/test-case-design-spec.md`, `references/template-mapping.md`, `workflow/step3-task-breakdown.md`, `workflow/step4-test-preparation.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `workflow/step7-test-execution-and-defects.md` | 用例格式变更需同步模板 03 + skills 规范；优先级定义变更需同步 step3/step7；覆盖要求变更需同步 step3 | 策略定义 |
| `workflow/step3-task-breakdown.md` | 任务分解（用例聚类驱动、五维依赖、Subagent 编排） | `master.md`, `README.md`, `references/README.md`, `templates/02-test-task-breakdown.md`, `references/template-mapping.md`, `workflow/step4-test-preparation.md` | 任务类型增删需同步模板 02；依赖维度变更需同步 step4 的数据准备参考 | 内容引用 |
| `workflow/step4-test-preparation.md` | 测试准备（环境搭建 + 数据准备：7环境、健康检查、数据工厂、CSV/JSON/YAML） | `master.md`, `README.md`, `references/README.md`, `environments/*.yaml`, `config/accounts.yaml`, `config/global-config.yaml`, `references/external-systems.md`, `references/test-environment-config.md`, `references/config-extraction-plan.md`, `templates/04-test-data.md`, `references/template-mapping.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md` | 环境增删需同步 environments/ + external-systems.md；配置结构变更需同步 config/*.yaml + config-extraction-plan；数据格式/结构变更需同步模板 04 + step5/step6 中的数据加载示例 | 策略定义 |
| `workflow/step5-api-test.md` | API 测试（API 测试规范、REST/MCP 混合、BaseAPIClient） | `master.md`, `README.md`, `references/README.md`, `templates/05-api-test-report.md`, `skills/api-test-spec.md`, `config/api-conventions.yaml`, `config/accounts.yaml`, `tests/api_client.py`, `tests/config_loader.py`, `references/template-mapping.md`, `references/config-extraction-plan.md`, `workflow/step6-automation-test.md`, `workflow/step7-test-execution-and-defects.md` | API 规约变更需同步 config/api-conventions.yaml + skills/api-test-spec.md；conftest 示例变更需与 tests/api_client.py 一致 | 策略定义 |
| `workflow/step6-automation-test.md` | 自动化测试（数据驱动框架、Flaky、Page Object） | `master.md`, `README.md`, `references/README.md`, `templates/06-automation-test-report.md`, `skills/automation-test-spec.md`, `config/global-config.yaml`, `tests/config_loader.py`, `references/template-mapping.md`, `references/config-extraction-plan.md`, `workflow/step5-api-test.md`, `workflow/step7-test-execution-and-defects.md` | conftest 示例变更需与 tests/config_loader.py 一致；输入需求变更需同步 step5 的"传递给下一阶段" | 策略定义 |
| `workflow/step7-test-execution-and-defects.md` | 测试执行与缺陷（禅道 MCP、Bug 汇总表含缺陷报告、回归验证、强制门禁） | `master.md`, `README.md`, `references/README.md`, `templates/07-defect-report.md`, `templates/09-bug-summary-table.md`, `skills/test-execution-spec.md`, `references/external-systems.md`, `references/template-mapping.md`, `workflow/step8-quality-report.md` | 禅道 MCP 工具调用变更需同步 external-systems.md；缺陷报告已合并至 Bug 汇总表，模板 07 保留参考 | 内容引用 |
| `workflow/step8-quality-report.md` | 质量报告（7 指标、仪表盘、行业基准） | `master.md`, `README.md`, `references/README.md`, `templates/08-quality-report.md`, `skills/quality-report-spec.md`, `references/template-mapping.md`, `workflow/step9-requirement-complete.md` | 质量指标定义变更需同步 skills/quality-report-spec.md + step9 的质量达标确认表 | 策略定义 |
| `workflow/step9-requirement-complete.md` | 需求完成（步骤检查、知识库同步验证） | `master.md`, `README.md`, `references/README.md` | 知识库验证清单变更需同步 KNOWLEDGE.md 与 master/README 步骤总览 | 内容引用 |

---

### 配置层（config/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `config/accounts.yaml` | 账号注册表（PAC/PC/PDA/PAD/M2M、7 环境凭证映射） | `tests/config_loader.py`, `tests/api_client.py`, `tests/auth_manager.py`, `workflow/step4-test-preparation.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `environments/*.yaml`, `QUICKSTART.md`, `references/external-systems.md`, `references/template-mapping.md`, `references/config-extraction-plan.md`, `skills/automation-test-spec.md`, `init-workflow/phase1-generate.md`, `init-workflow/phase2-update.md` | 账号类型增删需同步 tests/*.py 的所有引用；环境变量名变更需同步 environments/ + QUICKSTART + external-systems；template-mapping 中的 C1 条目需同步 | 配置依赖 |
| `config/api-conventions.yaml` | API 调用规约（固定 Header/参数/认证/性能基线） | `tests/config_loader.py`, `tests/api_client.py`, `skills/api-test-spec.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `references/config-extraction-plan.md` | Header/参数/超时变更需同步 tests/api_client.py 的自动注入逻辑 + skills/api-test-spec.md 的规范描述 | 配置依赖 |
| `config/global-config.yaml` | 全局配置（超时/重试/浏览器/pytest/日志） | `tests/config_loader.py`, `workflow/step4-test-preparation.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `references/config-extraction-plan.md` | pytest 配置变更需同步 step6 的 pytest.ini 示例；浏览器配置变更需同步 step6 的 conftest 示例 | 配置依赖 |
| `config/archive-rules.yaml` | 测试产出物归档规则 | `workflow/step9-requirement-complete.md` | 归档路径/命名规则变更需同步 step9 | 配置依赖 |
| `config/debug-playbook.yaml` | 调试与排障手册 | `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `workflow/step7-test-execution-and-defects.md` | 排障步骤变更需同步相关 step 中的调试指引 | 配置依赖 |
| `config/escalation-rules.yaml` | 问题升级规则 | `workflow/step7-test-execution-and-defects.md` | 升级阈值/联系人变更需同步 step7 | 配置依赖 |

---

### 环境层（environments/）

每个环境文件遵循相同模式，以 `environments/sit.yaml` 为例：

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `environments/sit.yaml` | SIT 环境（URL、UI 选择器、模块名、企业列表） | `environments/uat.yaml` (参考模板), `workflow/step4-test-preparation.md`, `references/external-systems.md`, `config/accounts.yaml` | UI 选择器变更需同步 step4 中的健康检查脚本选择器；模块名变更需同步 uat.yaml；企业增删需同步 accounts.yaml + external-systems.md | 配置依赖 |

> 其余 6 个环境文件（`uat/xinji/jingmen/ajn/kan/hetai.yaml`）关联模式与 sit.yaml 相同。

---

### 初始化流程（init-workflow/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `init-workflow/phase1-generate.md` | 项目确认 + 扫描 + 模板生成 | `meta.json`, `master.md`, `init-workflow/phase2-update.md`, `references/test-tech-stack.md`, `references/test-architecture.md`, `references/test-coding-conventions.md`, `references/test-environment-config.md` | 生成模板清单变更需同步 meta.json + phase2 的验证清单；references/ 规范变更需评估是否需要更新 Part B 扫描维度 | 内容引用 |
| `init-workflow/phase2-update.md` | 技能规范与共享配置同步 | `meta.json`, `master.md`, `init-workflow/phase1-generate.md`, `references/external-systems.md`, `references/config-extraction-plan.md`, `config/*.yaml`, `tests/*.py` | 共享文件清单变更需同步 phase1 的复制步骤 + config-extraction-plan | 内容引用 |

---

### 参考文档（references/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `references/README.md` | 参考文档索引（步骤总览、环境表、技能索引） | `master.md`, `README.md` | 步骤总览/环境表需与 master.md/README.md 保持一致；新增 references 文件需更新索引表 | 内容引用 |
| `references/external-systems.md` | 外部系统 URL/凭证（禅道、知识库、IMS 环境、Git 仓库） | `workflow/step1-requirement-analysis.md`, `workflow/step4-test-preparation.md`, `workflow/step7-test-execution-and-defects.md`, `environments/*.yaml`, `QUICKSTART.md` | 禅道/KB URL 变更需同步 step1/step7 中的 MCP 工具调用示例；环境 URL 变更需同步 environments/*.yaml + step4 环境表 | 路径引用 |
| `references/template-mapping.md` | 模板文件映射（模板名→文件路径） | 所有引用模板的 workflow 步骤 | 模板路径/编号变更需同步所有引用该模板的步骤文件 | 路径引用 |
| `references/config-extraction-plan.md` | 配置抽离方案（设计稿、五层架构） | `config/*.yaml`, `tests/*.py`, `workflow/step4*.md`, `workflow/step5*.md`, `workflow/step6*.md` | 架构变更需同步 config/ + tests/ + 相关步骤中的引用 | 配置依赖 |
| `references/test-tech-stack.md` | 测试技术栈模板 | `init-workflow/phase1-generate.md` | 模板结构变更需同步 phase1 的 Part B 扫描维度 | 模板依赖 |
| `references/test-architecture.md` | 测试架构规范模板 | `init-workflow/phase1-generate.md` | 同上 | 模板依赖 |
| `references/test-coding-conventions.md` | 测试编码约定模板 | `init-workflow/phase1-generate.md` | 同上 | 模板依赖 |
| `references/test-environment-config.md` | 测试环境配置规范 | `init-workflow/phase1-generate.md`, `workflow/step4-test-preparation.md` | 同上 | 模板依赖 |
| `references/output-compliance-checklist.md` | 产出物规范校验方案（写前对照 + 写后自检 + 跨步骤数字交叉验证） | `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `workflow/step7-test-execution-and-defects.md`, `workflow/step8-quality-report.md` | 校验项变更需同步所有引用步骤的审核请求章节；G-2 数字验证公式变更需同步 step5/6/7/8 的统计输出 | 策略定义 |

---

### 技能规范（skills/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `skills/README.md` | 技能索引（10 业务规范 + 3 IMS 工具技能，共 13 技能与工作流映射） | `references/README.md` | 技能增删需同步 references/README.md 的技能表 | 内容引用 |
| `skills/requirement-analysis-spec.md` | 需求分析规范（需求分类、文档审计、状态机分析、数据编目） | `workflow/step1-requirement-analysis.md`, `templates/01-test-requirement-analysis.md` | 需求分类策略变更需同步 step1 的分析流程 | 策略定义 |
| `skills/test-case-design-spec.md` | 测试用例设计规范（11 前缀、P0-P3、覆盖要求） | `workflow/step2-test-case-design.md`, `templates/03-test-cases.md` | 优先级定义/前缀变更需同步 step2 的策略描述 + 模板 03 | 策略定义 |
| `skills/task-breakdown-spec.md` | 任务分解规范（用例聚类、五维依赖、Subagent 编排） | `workflow/step3-task-breakdown.md`, `templates/02-test-task-breakdown.md` | 依赖维度/聚类策略变更需同步 step3 + 模板 02 | 策略定义 |
| `skills/environment-config-spec.md` | 环境配置规范（选择矩阵、配置继承、健康检查、Mock） | `workflow/step4-test-preparation.md`, `environments/*.yaml` | 环境选择流程变更需同步 step4 的三阶段环境选择 | 策略定义 |
| `skills/test-data-spec.md` | 测试数据规范（分类体系、数据工厂、脱敏、生命周期） | `workflow/step4-test-preparation.md`, `templates/04-test-data.md` | 数据分类/脱敏规则变更需同步 step4 数据准备章节 + 模板 04 | 策略定义 |
| `skills/api-test-spec.md` | API 测试规范（请求/响应格式、IMS REST/MCP 规则、saveOrUpdate 全量提交/字段保护） | `workflow/step5-api-test.md`, `templates/05-api-test-report.md`, `config/api-conventions.yaml` | 规范变更需同步 step5 示例代码 + config/api-conventions.yaml；全量提交模式变更需同步 step5 的测试数据设计章节 | 策略定义 |
| `skills/automation-test-spec.md` | 自动化测试规范（框架选择、IMS 数据驱动框架） | `workflow/step6-automation-test.md`, `templates/06-automation-test-report.md`, `config/global-config.yaml` | 框架/Flaky 策略变更需同步 step6 + config/global-config.yaml 的 pytest 配置 | 策略定义 |
| `skills/test-execution-spec.md` | 测试执行规范（三轮测试、IMS 环境顺序、缺陷管理、强制门禁） | `workflow/step7-test-execution-and-defects.md`, `templates/07-defect-report.md`, `templates/09-bug-summary-table.md` | 执行顺序/缺陷等级变更需同步 step7；缺陷报告已合并至 Bug 汇总表 | 策略定义 |
| `skills/defect-management-spec.md` | 缺陷管理规范（生命周期、禅道提单、跨阶段去重、回归验证关闭、MCP 工具限制/workaround） | `workflow/step7-test-execution-and-defects.md`, `templates/09-bug-summary-table.md` | Bug 流程变更需同步 step7 的 Bug 闭环章节 + 模板 09；`zentao_update_bug` comment 参数限制需同步 step7 所有调用示例 | 策略定义 |
| `skills/quality-report-spec.md` | 质量报告规范（7 指标、趋势分析、行业基准） | `workflow/step8-quality-report.md`, `templates/08-quality-report.md` | 指标定义/基准值变更需同步 step8 + 模板 08 | 策略定义 |
| `skills/ims-data-discovery.md` | IMS 数据发现（平台数据实体识别与发现） | `workflow/step4-test-preparation.md`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md` | 数据实体识别方法变更需同步 step4/5/6 的数据准备/API/自动化章节 | 内容引用 |
| `skills/ims-selector-collection.md` | IMS 选择器收集（UI 选择器收集与管理） | `workflow/step6-automation-test.md` | 选择器策略变更需同步 step6 的 Page Object 章节 | 内容引用 |
| `skills/ims-token-extraction.md` | IMS Token 提取（多终端 Token 提取） | `workflow/step4-test-preparation.md`, `workflow/step5-api-test.md` | Token 提取流程变更需同步 step4/step5 的认证章节 | 内容引用 |

---

### 产出物模板（templates/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `templates/01-test-requirement-analysis.md` | 测试需求分析模板 | `workflow/step1-requirement-analysis.md`, `references/template-mapping.md` | 模板结构变更需同步 step1 的文档结构示例 | 模板依赖 |
| `templates/02-test-task-breakdown.md` | 测试任务分解模板 | `workflow/step3-task-breakdown.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/03-test-cases.md` | 测试用例设计模板 | `workflow/step2-test-case-design.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/04-test-data.md` | 测试数据模板 | `workflow/step4-test-preparation.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/05-api-test-report.md` | API 测试报告模板 | `workflow/step5-api-test.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/06-automation-test-report.md` | 自动化测试报告模板 | `workflow/step6-automation-test.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/07-defect-report.md` | 缺陷报告模板（内容已合并至 Bug 汇总表，模板保留参考） | `workflow/step7-test-execution-and-defects.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/08-quality-report.md` | 质量报告模板 | `workflow/step8-quality-report.md`, `references/template-mapping.md` | 同上 | 模板依赖 |
| `templates/09-bug-summary-table.md` | Bug 跟踪汇总表模板 | `workflow/step7-test-execution-and-defects.md`, `references/template-mapping.md` | 同上 | 模板依赖 |

> 模板 01~09 均通过 `references/template-mapping.md` 映射到对应步骤。修改模板路径/编号时务必同步更新 template-mapping.md。

---

### Python 共享模块（tests/）

| 源文件 | 定义/职责 | 关联文件（需检查） | 变更影响说明 | 关联类型 |
|--------|----------|-------------------|-------------|:------:|
| `tests/__init__.py` | 模块导出（ConfigLoader, BaseAPIClient, auth_manager） | `tests/config_loader.py`, `tests/api_client.py`, `tests/auth_manager.py` | 导出接口变更需同步所有 import 语句 | 配置依赖 |
| `tests/config_loader.py` | 五层优先级配置加载器 | `tests/api_client.py`, `tests/auth_manager.py`, `workflow/step5-api-test.md`, `workflow/step6-automation-test.md`, `references/config-extraction-plan.md` | API/属性名变更需同步 api_client.py + auth_manager.py + step5/step6 中的 conftest 示例 | 配置依赖 |
| `tests/api_client.py` | API 客户端基类（自动注入 Header/参数/重试） | `tests/config_loader.py`, `tests/auth_manager.py`, `workflow/step5-api-test.md`, `config/api-conventions.yaml` | 方法签名变更需同步 step5 中的测试示例代码；自动注入逻辑变更需与 api-conventions.yaml 对齐 | 配置依赖 |
| `tests/auth_manager.py` | 多账号类型 Token 缓存管理 | `tests/api_client.py`, `tests/config_loader.py`, `workflow/step5-api-test.md` | 接口变更需同步 api_client.py 中的 login 方法 + step5 示例 | 配置依赖 |

---

## 快速检索索引

### 按变更类型快速定位

| 你要做什么 | 需要检查的文件 |
|------------|--------------|
| 修改步骤顺序/增删步骤 | `master.md` → 查本表 workflow/ 行，同步 README.md + references/README.md |
| 修改 API 调用规范 | `config/api-conventions.yaml` → 同步 skills/api-test-spec.md + tests/api_client.py + step5/step6 |
| 修改测试用例优先级定义 | `skills/test-case-design-spec.md` → 同步 step2 + step3 + step7 |
| 修改环境信息（新增客户） | `environments/{new}.yaml` → 同步 external-systems.md + step4 环境表 + accounts.yaml + references/README.md |
| 修改版本号 | `meta.json` → 同步 README.md + IMS_TESTING_GUIDE.md |
| 修改模板文件路径 | `references/template-mapping.md` → 同步所有引用该模板的步骤 |
| 修改 Python 模块 API | `tests/*.py` → 同步 step5/step6 中的 import 和调用示例 |
