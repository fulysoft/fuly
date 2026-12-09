# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

fuly-harness 是一个岗位级 Claude Code Harness 模板中央仓库。每个岗位拥有独立的 harness 配置模板，用于统一该岗位下 Claude Code 的行为规范、提示词预设和工具权限。

开发者在任意项目中使用 Claude Code 时，通过执行 `fuly-harness <role>` 命令定位岗位，创建 /init-harness 和 /update-harness 命令，使 Claude Code 按该岗位角色工作，使 Claude Code 按该岗位角色工作。

## 项目结构

```
fuly-harness/
├── bin/fuly-harness          # 初始化脚本（Python，跨平台）
├── mcp_server/                # 统一 MCP 服务器（Harness 初始化 + 禅道查询）
├── init-workflow/             # 通用初始化流程（所有岗位共享）
├── product-manager/           # 产品经理模板
├── ui-designer/               # UI 设计师模板
├── front-end-engineer/        # 前端工程师模板
├── back-end-engineer/         # 后端工程师模板
├── quality-assurance-engineer/ # 质量保证工程师模板
└── SOLUTION.md                # 完整方案设计文档
```

### 初始化流程（三层结构）

初始化流程分为**前置通用阶段**、**岗位独立阶段**和**后置通用阶段**：

- **前置通用阶段**（`init-workflow/`）：所有岗位共享的前置阶段
  - 前置 P1: 项目确认（确认项目位置、基本信息）
  - 前置 P2: 禅道凭证配置（配置禅道 MCP）
  - 前置 P3: 知识库凭证配置（配置知识库 MCP）
  - 前置 P4: GitLab 凭证配置（配置 GitLab MCP）

- **岗位独立阶段**（`{role}/init-workflow/`）：各岗位独立的阶段
  - 岗位 P1: 模板生成（项目确认 + 项目扫描 + 生成 Harness 模板）
  - 岗位 P2: 技能规范与共享配置同步

- **后置通用阶段**（`init-workflow/`）：所有岗位共享的后置阶段
  - 后置 P1: 收尾清理（清理临时文件、输出报告）

执行顺序：前置 P1 → 前置 P2 → 前置 P3 → 前置 P4 → 岗位 P1 → 岗位 P2 → 后置 P1

### 岗位目录结构

每个岗位目录包含：
- `meta.json` — 角色元数据（名称、版本、描述、初始化流程引用）
- `system-prompt.md` — 角色系统提示词
- `settings.json` — 权限配置
- `master.md` — 岗位工作流入口（引用通用 + 岗位 phases）
- `init-workflow/` — 岗位独立的初始化 phases（可选）

## 开发规范

- 模板文件使用中文编写
- 命名使用小写英文 + 连字符（kebab-case）
- 提交前确保模板内容经过人工审核，避免引入误导性指令
- 不同岗位的模板之间不应有隐式依赖，保持各自独立
