# 工作流参考文档

> 质量保证工程师工作流的内部参考文档索引。
> 所有外部引用已整合至此目录，不再依赖外部 URL 或路径。

---

## 目录

| 文件 | 用途 |
|------|------|
| [document-association-map.md](document-association-map.md) | **文档关联矩阵** — 修改 Harness 文档后定位受影响文件 |
| [external-systems.md](external-systems.md) | 所有外部系统、URL、Git 仓库、MCP 服务依赖 |
| [output-compliance-checklist.md](output-compliance-checklist.md) | **产出物规范校验方案** — 提交前强制格式校验与数字交叉验证 |
| [template-mapping.md](template-mapping.md) | 模板文件映射与用途说明 |

---

## 工作流步骤总览

| 步骤 | 文件 | 产出物 | 上传知识库 |
|------|------|--------|-----------|
| Step 1 | [workflow/step1-requirement-analysis.md](workflow/step1-requirement-analysis.md) | 测试需求分析 | ✅ |
| Step 2 | [workflow/step2-test-case-design.md](workflow/step2-test-case-design.md) | 测试用例 | ✅ |
| Step 3 | [workflow/step3-task-breakdown.md](workflow/step3-task-breakdown.md) | 测试任务分解 | ❌ 本地草稿 |
| Step 4 | [workflow/step4-test-preparation.md](workflow/step4-test-preparation.md) | 测试准备（环境 + 数据） | ❌ 本地文件 |
| Step 5 | [workflow/step5-api-test.md](workflow/step5-api-test.md) | API 测试报告 | ❌ 本地文件 |
| Step 6 | [workflow/step6-automation-test.md](workflow/step6-automation-test.md) | 自动化测试报告 + 脚本文件夹 | ✅（脚本文件夹） |
| Step 7 | [workflow/step7-test-execution-and-defects.md](workflow/step7-test-execution-and-defects.md) | 缺陷报告 | ❌ 本地文件 |
| Step 8 | [workflow/step8-quality-report.md](workflow/step8-quality-report.md) | 质量报告 | ✅ |
| Step 9 | [workflow/step9-requirement-complete.md](workflow/step9-requirement-complete.md) | 测试完成报告 | ❌ 本地文件 |

---

## 规范与技能

| 文件 | 用途 |
|------|------|
| [skills/README.md](skills/README.md) | 技能规范索引（完整 13 个技能清单与工作流映射） |
| [skills/requirement-analysis-spec.md](skills/requirement-analysis-spec.md) | 需求分析规范 |
| [skills/test-case-design-spec.md](skills/test-case-design-spec.md) | 测试用例设计规范 |
| [skills/task-breakdown-spec.md](skills/task-breakdown-spec.md) | 任务分解规范 |
| [skills/environment-config-spec.md](skills/environment-config-spec.md) | 环境配置规范 |
| [skills/test-data-spec.md](skills/test-data-spec.md) | 测试数据规范 |
| [skills/api-test-spec.md](skills/api-test-spec.md) | API 测试规范 |
| [skills/automation-test-spec.md](skills/automation-test-spec.md) | 自动化测试规范 |
| [skills/test-execution-spec.md](skills/test-execution-spec.md) | 测试执行规范 |
| [skills/defect-management-spec.md](skills/defect-management-spec.md) | 缺陷管理规范 |
| [skills/quality-report-spec.md](skills/quality-report-spec.md) | 质量报告规范 |
| [skills/ims-data-discovery.md](skills/ims-data-discovery.md) | IMS 平台数据实体识别与发现 |
| [skills/ims-selector-collection.md](skills/ims-selector-collection.md) | IMS UI 选择器收集与管理 |
| [skills/ims-token-extraction.md](skills/ims-token-extraction.md) | IMS 平台多终端 Token 提取 |

---

## 环境配置

环境配置文件位于 [environments/](environments/) 目录。

| 环境 | 配置文件 |
|------|---------|
| SIT 标准测试 | [environments/sit.yaml](environments/sit.yaml) |
| UAT 验收 | [environments/uat.yaml](environments/uat.yaml) |
| Xinji 新基(柬埔寨) | [environments/xinji.yaml](environments/xinji.yaml) |
| Jingmen 荆门鹰美 | [environments/jingmen.yaml](environments/jingmen.yaml) |
| AJN 安吉纳 | [environments/ajn.yaml](environments/ajn.yaml) |
| Kan 凯奥尼 | [environments/kan.yaml](environments/kan.yaml) |
| Hetai 合泰 | [environments/hetai.yaml](environments/hetai.yaml) |
