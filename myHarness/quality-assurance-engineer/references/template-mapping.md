# 模板文件映射

> 本文档将工作流步骤中引用的模板名称映射到实际文件位置，并说明各自用途。
> 模板实际文件位于 `templates/` 或 `references/` 目录（项目 Harness 初始化产出）。

---

## 模板索引

### 产出物模板（`templates/` 目录）

| 编号 | 文件名 | 用途 | 使用者 |
|------|--------|------|--------|
| 01 | `templates/01-test-requirement-analysis.md` | 测试需求分析文档模板 | Step 1 |
| 02 | `templates/02-test-task-breakdown.md` | 测试任务分解文档模板 | Step 3 |
| 03 | `templates/03-test-cases.md` | 测试用例设计文档模板 | Step 2 |
| 04 | `templates/04-test-data.md` | 测试数据文档模板 | Step 4 |
| 05 | `templates/05-api-test-report.md` | API 测试报告模板 | Step 5 |
| 06 | `templates/06-automation-test-report.md` | 自动化测试报告模板 | Step 6 |
| 07 | `templates/07-defect-report.md` | 缺陷报告模板（内容已合并至 09 Bug 跟踪汇总表，模板保留参考） | Step 7 |
| 08 | `templates/08-quality-report.md` | 质量报告模板 | Step 8 |
| 09 | `templates/09-bug-summary-table.md` | Bug 跟踪汇总表模板（含缺陷报告全部内容） | Step 7 |
| — | `templates/pilot-execution-log.md` | 试点执行日志模板 | Step 7 |
| — | `templates/requirements-dev.txt` | Python 测试依赖清单 | Step 4, 5, 6 |

### 项目 Harness 模板（`.claude/templates/` 目录）

| 文件名 | 用途 | 使用者 |
|--------|------|--------|
| `.claude/templates/01-project-info.md` | 项目基本信息（名称、仓库、技术栈等） | Step 4 |
| `.claude/templates/09-test-tech-stack.md` | 测试框架、工具链、命令配置 | Step 1, 4, 5, 6 |
| `.claude/templates/10-test-architecture.md` | 测试分层、命名规范、覆盖率目标 | Step 1, 3 |
| `.claude/templates/11-test-coding-conventions.md` | 单元/集成测试编码模板与规则 | Step 2, 4 |
| `.claude/templates/12-test-environment-config.md` | 环境配置规范、Docker/Mock/健康检查 | Step 4 |

### 共享配置（`.claude/config/` 目录）⭐ 新增

| 编号 | 文件名 | 用途 | 使用者 |
|------|--------|------|--------|
| C1 | `.claude/config/accounts.yaml` | 账号注册表（PAC/PC/PDA/Tablet/M2M） | Step 4, 5, 6 |
| C2 | `.claude/config/api-conventions.yaml` | API 调用规约（固定Header/参数/认证/性能基线） | Step 5, 6 |
| C3 | `.claude/config/global-config.yaml` | 全局配置（超时/重试/开关/日志/测试数据标识） | 全部 Step |
| C4 | `.claude/config/archive-rules.yaml` | 测试产出物归档规则 | Step 9 |
| C5 | `.claude/config/debug-playbook.yaml` | 调试与排障手册 | Step 5, 6, 7 |
| C6 | `.claude/config/escalation-rules.yaml` | 问题升级规则 | Step 7 |

### Python 共享模块（`.claude/claude_tests/` 目录）⭐ 新增

| 编号 | 文件名 | 用途 | 使用者 |
|------|--------|------|--------|
| M1 | `.claude/claude_tests/__init__.py` | 统一导出 | Step 5, 6 |
| M2 | `.claude/claude_tests/config_loader.py` | 五层优先级配置加载器 | Step 4, 5, 6 |
| M3 | `.claude/claude_tests/api_client.py` | API 客户端基类（自动注入固定参数） | Step 5 |
| M4 | `.claude/claude_tests/auth_manager.py` | 多账号类型 Token 缓存管理 | Step 5 |

### 参考规范（`references/` 目录，已包含实际内容）

| 文件名 | 用途 |
|--------|------|
| `references/test-architecture.md` | 测试架构规范（分层、AAA模式、Mock规范、断言规范） |
| `references/test-coding-conventions.md` | 测试编码约定（单元/集成测试模板、硬性规则、Checklist） |
| `references/test-environment-config.md` | 测试环境配置规范（环境分类、Docker、Mock、健康检查） |
| `references/test-tech-stack.md` | 测试技术栈（框架清单、命令、Mock策略、报告格式） |

---

## 使用说明

1. **产出物模板** (`templates/`) — 定义各步骤产出文档的标准结构。在编写产出物时，按模板格式填充内容。

2. **项目 Harness 模板** (`.claude/templates/`) — 由 `/init-harness` 初始化时从 `references/` 复制并填充项目特定值。工作流步骤通过读取这些文件获取项目配置。

3. **参考规范** (`references/`) — 包含测试架构、编码约定、环境配置的完整规范内容。是 Harness 模板的数据源。

> ⚠️ `.claude/templates/` 下的文件由 `/init-harness` 和 `/update-harness` 管理，不从工作流步骤直接修改。
