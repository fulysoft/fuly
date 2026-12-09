# fuly-harness

岗位级 Claude Code Harness 模板中央仓库。

在任意项目中执行一条命令，即可启动 Claude Code 按照对应岗位的工作流完成项目初始化。

---

## 快速开始

### 1. 克隆仓库

```bash
git clone git@git.dtsimple.pro:ai-project/fuly-harness.git
cd fuly-harness
```

### 2. 配置环境变量

**Linux / macOS：**

```bash
export PATH="/path/to/fuly-harness/bin:$PATH"
```

**Windows（CMD）：**

```cmd
set PATH=D:\path\to\fuly-harness\bin;%PATH%
```

**Windows（PowerShell）：**

```powershell
$env:PATH = "D:\path\to\fuly-harness\bin;$env:PATH"
```

### 3. 在目标项目中初始化

```bash
# 进入目标业务项目目录
cd /path/to/your-project

# 执行初始化（自动启动 Claude Code）
fuly-harness back-end-engineer
```

### 4. 开始使用

Claude Code 启动后，会自动按照工作流引导完成：
- Phase 1: 项目确认
- Phase 2: 项目扫描与分析
- Phase 3: 模板生成

---

## 可用岗位

| 岗位标识 | 岗位名称 | 核心定位 |
|---------|---------|---------|
| `product-manager` | 产品经理 | 需求分析、PRD 撰写、用户故事、优先级排序 |
| `ui-designer` | UI 设计师 | 设计规范、组件定义、交互流程、视觉审查 |
| `front-end-engineer` | 前端工程师 | 前端架构、页面开发、组件封装、性能优化 |
| `back-end-engineer` | 后端工程师 | 服务端架构、API 设计、数据库、系统性能 |
| `quality-assurance-engineer` | 质量保证工程师 | 测试用例、自动化测试、缺陷跟踪、质量报告 |

查看所有可用岗位：

```bash
fuly-harness list
```

---

## 命令参考

```bash
# ── 初始化（启动 Claude Code 执行工作流）──
fuly-harness <role>
fuly-harness <role> --path /path/to/project

# ── 其他命令 ──
fuly-harness list           # 查看所有可用岗位
fuly-harness update         # 更新本地模板缓存
fuly-harness --help         # 查看帮助
```

---

## 工作流说明

`fuly-harness init` 命令会：

1. **定位 fuly-harness 仓库**（通过脚本位置自动推断）
2. **注入工作流配置**到项目的 `.claude/` 目录
3. **启动 Claude Code**，自动执行初始化工作流

### 完整使用流程

```bash
# 第一步：进入目标项目目录
cd your-project

# 第二步：执行初始化
fuly-harness back-end-engineer

# 第三步：Claude Code 自动启动，按工作流引导完成初始化
#   Phase 1: 项目确认（确认当前目录为目标项目）
#   Phase 2: 项目扫描与分析（扫描代码结构、技术栈、架构）
#   Phase 3: 生成模板文档（输出到 .claude/templates/）
```

---

## 初始化效果

执行 `init` 后，目标项目中会生成/修改以下文件：

```
your-project/
├── CLAUDE.md                           # 追加工作流入口
└── .claude/
    ├── commands/
    │   └── init-harness.md            # /init-harness 命令
    └── templates/                     # Phase 3 生成的模板
        ├── 01-project-info.md
        ├── 02-tech-stack.md
        ├── 03-git-workflow.md
        ├── 04-architecture.md
        └── 05-coding-conventions.md
```

---

## 项目结构

```
fuly-harness/
├── bin/
│   ├── fuly-harness          # 初始化脚本（Python，跨平台）
│   └── fuly-harness.bat      # Windows 启动器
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
  - 前置 P1: 项目确认
  - 前置 P2: 禅道凭证配置

- **岗位独立阶段**（`{role}/init-workflow/`）：各岗位独立的阶段
  - 岗位 P1: 项目扫描
  - 岗位 P2: 模板生成

- **后置通用阶段**（`init-workflow/`）：所有岗位共享的后置阶段
  - 后置 P1: 收尾清理

### 岗位目录结构

每个岗位目录包含：

| 文件/目录 | 说明 |
|----------|------|
| `meta.json` | 角色元数据（名称、版本、描述、初始化流程引用） |
| `master.md` | 岗位工作流入口（引用通用 + 岗位 phases） |
| `system-prompt.md` | 角色系统提示词（职责、准则、规范） |
| `settings.json` | 权限配置（允许/拒绝的工具权限） |
| `init-workflow/` | 岗位独立的初始化 phases（可选） |

---

## MCP 服务器

fuly-harness 提供 MCP (Model Context Protocol) 服务器，让 Claude Code 可以直接调用工具完成初始化。

### 安装

```bash
cd fuly-harness
pip install -e .
```

### 配置

在目标项目的 `.mcp.json` 中添加（该文件应加入 `.gitignore`）：

```json
{
  "mcpServers": {
    "fuly-harness": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "D:\\code\\fuly\\fuly-harness",
      "env": {
        "KNOWLEDGE_USER": "your-git-username",
        "KNOWLEDGE_PASSWORD": "your-git-password"
      }
    }
  }
}
```

> 也可通过 `init-harness` 初始化流程自动写入 `.mcp.json`，凭证不会进入 git。

### 可用工具

| 工具 | 说明 |
|------|------|
| `list_roles` | 列出所有可用岗位 |
| `get_role_info(role)` | 获取岗位详细信息 |
| `get_workflow_phases(role)` | 获取工作流阶段信息 |
| `read_workflow_file(role, filename)` | 读取工作流文件内容 |
| `init_harness(role, path?)` | 初始化项目工作流配置 |
| `update_templates()` | 更新本地模板缓存 |

### 使用示例

配置 MCP 后，Claude Code 可以直接调用工具：

```
用户: 帮我初始化这个项目

Claude: （调用 init_harness 工具）
        （调用 get_workflow_phases 工具）
        （按工作流阶段执行初始化）
```

---

## 参与贡献

1. 各岗位模板内容须经过对应岗位人员审核后提交
2. 模板文件使用中文编写
3. 文件命名使用小写英文 + 连字符（kebab-case）
4. 不同岗位模板之间保持独立，不产生隐式依赖
