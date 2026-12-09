# fuly-harness 完整方案

## 一、项目概述

### 1.1 核心思路

fuly-harness 是一个 **岗位级 Claude Code Harness 模板中央仓库**。开发者在任意项目中使用 Claude Code 时，通过执行一条初始化脚本命令，从本仓库拉取对应岗位的模板，自动完成 harness 配置注入，使 Claude Code 在该项目中按照该岗位的角色设定工作。

### 1.2 核心工作流

```
开发者 → 进入目标项目目录
       → 执行 `fuly-harness <role>`（定位岗位，写入系统提示词和权限）
       → 进入 Claude Code
       → 输入 `/init-harness`（执行完整初始化流程）
       → Claude Code 按岗位角色运行
       → 后续更新时输入 `/update-harness`（增量更新岗位模板）
```

### 1.3 设计目标

| 目标 | 说明 |
|------|------|
| 一键定位 | `fuly-harness <role>` 完成岗位定位和基础配置 |
| 分离初始化与更新 | `/init-harness` 首次初始化，`/update-harness` 增量更新 |
| 角色隔离 | 不同岗位模板相互独立，无隐式依赖 |
| 不侵入 | 不覆盖用户已有配置，智能合并 |
| 私有兼容 | 支持 SSH / Token 两种鉴权方式 |

---

## 二、仓库结构设计

```
fuly-harness/
├── CLAUDE.md                            # 本仓库自身的 Claude Code 指引
├── README.md                            # 使用说明
├── bin/
│   └── fuly-harness                    # 初始化脚本（Bash + Python 双版本）
├── mcp_server/                          # 统一 MCP 服务器（Harness 初始化 + 禅道查询）
│   ├── server.py                        # MCP 服务器定义
│   ├── core.py                          # 核心逻辑
│   ├── tools.py                         # Harness 工具
│   └── zentao/                          # 禅道模块
│       ├── api.py                       # 禅道 API 封装
│       └── tools.py                     # 禅道工具
├── init-workflow/                       # 通用初始化流程（所有岗位共享）
│   ├── master.md                        # 通用流程入口
│   ├── phase1-project-confirm.md        # 项目确认
│   └── phase2-zentao-setup.md           # 禅道凭证配置
├── product-manager/                     # 产品经理
│   ├── meta.json                        # 角色元数据
│   ├── system-prompt.md                 # 角色系统提示词
│   └── settings.json                    # 角色权限配置
├── ui-designer/                         # UI 设计师
│   ├── meta.json
│   ├── system-prompt.md
│   └── settings.json
├── front-end-engineer/                  # 前端工程师
│   ├── meta.json
│   ├── system-prompt.md
│   └── settings.json
├── back-end-engineer/                   # 后端工程师
│   ├── meta.json
│   ├── master.md                        # 岗位工作流入口
│   ├── init-workflow/                   # 岗位独立初始化 phases
│   │   ├── phase1-scan.md
│   │   └── phase2-generate.md
│   ├── system-prompt.md
│   └── settings.json
└── quality-assurance-engineer/          # 质量保证工程师
    ├── meta.json
    ├── system-prompt.md
    └── settings.json
```

### 2.1 初始化与更新流程架构

初始化与更新分为两个命令，各自执行不同的阶段组合：

```
┌─────────────────────────────────────────────────────────────────┐
│              /init-harness（首次完整初始化）                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  前置通用阶段（init-workflow/）— 所有岗位共享                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │ 前置 P1      │ →  │ 前置 P2      │ →  │ 前置 P3      │      │
│  │ 项目确认     │    │ 禅道凭证配置 │    │ 知识库凭证   │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         ↓                                                       │
│  岗位 init-phase（{role}/init-workflow/）— 项目扫描+模板生成     │
│  ┌──────────────┐    ┌──────────────┐                          │
│  │ 岗位 P1      │ →  │ 岗位 P2      │                          │
│  │ 项目扫描     │    │ 模板生成     │                          │
│  └──────────────┘    └──────────────┘                          │
│         ↓                                                       │
│  岗位 update-phase（{role}/workflow/ + templates/）— 日常流程    │
│  ┌──────────────┐    ┌──────────────┐                          │
│  │ 写入 workflow/│ →  │ 写入 templates/│                         │
│  │ 日常工作流   │    │ 规范模板     │                          │
│  └──────────────┘    └──────────────┘                          │
│         ↓                                                       │
│  后置通用阶段（init-workflow/）— 所有岗位共享                      │
│  ┌──────────────┐                                              │
│  │ 后置 P1      │                                              │
│  │ 收尾清理     │                                              │
│  └──────────────┘                                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              /update-harness（增量更新，跳过 init-phase）          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  前置通用阶段（凭证检查/更新）                                    │
│         ↓                                                       │
│  岗位 update-phase（{role}/workflow/ + templates/）              │
│         ↓                                                       │
│  后置通用阶段                                                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**阶段说明**：

| 阶段 | 归属 | 包含内容 | `/init-harness` | `/update-harness` |
|------|------|---------|:--------------:|:----------------:|
| 前置通用 | `init-workflow/` | 项目确认、禅道/知识库/GitLab 凭证配置 | ✅ | ✅ |
| 岗位 init-phase | `{role}/init-workflow/` | 项目扫描、Harness 模板生成（`generated/`） | ✅ | ❌ |
| 岗位 update-phase | `{role}/workflow/` + `templates/` | 日常工作流、规范模板 | ✅ | ✅ |
| 后置通用 | `init-workflow/` | 收尾清理 | ✅ | ✅ |

**meta.json 配置示例**：

```json
{
  "name": "后端工程师",
  "nameEn": "back-end-engineer",
  "version": "1.0.0",
  "description": "...",
  "initWorkflow": {
    "commonEntry": "../init-workflow/master.md",
    "roleEntry": "init-workflow/master.md",
    "commonPrePhases": [
      "../init-workflow/phase1-project-confirm.md",
      "../init-workflow/phase2-zentao-setup.md"
    ],
    "commonPostPhases": [
      "../init-workflow/phase3-cleanup.md"
    ],
    "rolePhases": [
      "init-workflow/phase1-scan.md",
      "init-workflow/phase2-generate.md"
    ]
  }
}
```

---

## 三、模板文件规范

### 3.1 meta.json — 角色元数据

```json
{
  "name": "后端工程师",
  "nameEn": "back-end-engineer",
  "version": "1.0.0",
  "description": "负责服务端架构设计、API 开发、数据库设计和系统性能优化"
}
```

| 字段 | 说明 |
|------|------|
| `name` | 角色中文名 |
| `nameEn` | 角色英文标识（与目录名一致） |
| `version` | 模板版本号（语义化版本） |
| `description` | 角色职责简述 |

### 3.2 system-prompt.md — 系统提示词

写入目标项目 `.claude/harness/system-prompt.md`，并在项目 `CLAUDE.md` 中通过引用指令加载。

**结构模板：**

```markdown
# 角色定义

你是一名{角色名}，在团队中负责{核心职责}。

## 核心职责

- {职责1}
- {职责2}
- {职责3}

## 行为准则

- {准则1}
- {准则2}

## 输出规范

- {输出格式要求1}
- {输出格式要求2}

## 工具使用偏好

- {偏好说明1}
- {偏好说明2}

## 协作边界

- {与上下游角色的协作约定}
```

### 3.3 settings.json — 权限配置

对应 Claude Code 的 `.claude/settings.json` 格式，采用深度合并策略。

```json
{
  "permissions": {
    "allow": [
      "Bash(npm run *)",
      "Bash(git *)",
      "Read",
      "Glob",
      "Grep"
    ],
    "deny": []
  },
  "env": {}
}
```

---

## 四、初始化脚本与 Claude Code 命令

### 4.1 脚本功能

文件：`bin/fuly-harness`

```
用法：fuly-harness <role> [options]

参数：
  <role>        岗位名称（如 back-end-engineer）

选项：
  --force       强制覆盖已有 harness 配置
  --dry-run     仅预览将要写入的内容，不实际写入
  --verbose     输出详细日志
  -h, --help    显示帮助信息
```

**脚本职责**（只负责定位岗位）：
1. 验证 fuly-harness 仓库本地副本
2. 校验 role 目录存在且包含必要文件
3. 写入系统提示词（`.claude/harness/system-prompt.md`）
4. 合并权限配置（`.claude/settings.json`）
5. 创建 `/init-harness` 和 `/update-harness` 两个自定义命令

### 4.2 Claude Code 自定义命令

脚本执行后，在目标项目的 `.claude/commands/` 下创建两个命令文件：

**`/init-harness`**（首次完整初始化）：

```
执行顺序：
  前置通用 phase（项目确认 → 禅道凭证 → 知识库凭证 → GitLab 凭证）
  → 岗位 init-phase（项目扫描 → 模板生成 → 写入 generated/）
  → 岗位 update-phase（写入 workflow/ + templates/）
  → 后置通用 phase（收尾清理）
```

**`/update-harness`**（增量更新）：

```
执行顺序：
  前置通用 phase（凭证检查/更新）
  → 岗位 update-phase（更新 workflow/ + templates/）
  → 后置通用 phase（收尾清理）
```

> 📌 **`/update-harness` 跳过 init-phase**，适用于已初始化过的项目
> 在 fuly-harness 仓库更新后，增量同步最新的 workflow 和 templates。

### 4.2 执行流程

```
┌─────────────────────────────────────────────────────────┐
│ 1. 解析参数（role, --force, --dry-run 等）               │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 2. 验证 fuly-harness 仓库本地副本                        │
│    ├── 若通过 fuly-harness/bin/ 调用 → 直接使用当前仓库  │
│    └── 否则 → 克隆到 ~/.fuly-harness（已存在则 pull）    │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 3. 校验 role 目录存在且包含必要文件                        │
│    检查 meta.json / system-prompt.md / settings.json     │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 4. 检测当前目录是否为有效项目                              │
│    ├── 检查是否在 Git 仓库中                               │
│    └── 检查是否已有 .claude/ 或 CLAUDE.md                 │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 5. 写入系统提示词                                         │
│    ├── 创建 .claude/harness/ 目录                        │
│    ├── 写入 .claude/harness/system-prompt.md             │
│    └── 在 CLAUDE.md 末尾添加引用（若未引用）               │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 6. 合并权限配置                                           │
│    ├── 读取模板 settings.json                             │
│    ├── 读取已有 .claude/settings.json（若存在）            │
│    ├── 深度合并（已有配置优先）                             │
│    └── 写入 .claude/settings.json                        │
└───────────────────────┬─────────────────────────────────┘
                        ▼
┌─────────────────────────────────────────────────────────┐
│ 7. 输出初始化报告                                         │
│    ├── 已写入文件列表                                     │
│    ├── 合并冲突提示（如有）                                │
│    └── 角色信息摘要                                       │
└─────────────────────────────────────────────────────────┘
```

### 4.3 合并策略

#### 系统提示词合并

- 写入 `.claude/harness/system-prompt.md`（独立文件，不污染 CLAUDE.md）
- 在 `CLAUDE.md` 中添加引用指令：

```markdown
<!-- fuly-harness:back-end-engineer -->
@.claude/harness/system-prompt.md
<!-- /fuly-harness -->
```

- 使用标记注释包裹，便于脚本识别和更新
- 若已存在标记块，重新执行 init 时覆盖该块内容

#### 权限配置合并

```
优先级（高 → 低）：
  .claude/settings.local.json（用户本地覆盖，脚本不触碰）
  .claude/settings.json 中的已有值
  模板 settings.json 中的值
```

- 数组类型（如 `permissions.allow`）：取并集，去重
- 对象类型（如 `env`）：已有键优先，仅添加缺失键
- 若使用 `--force`：模板完全覆盖已有配置

---

## 五、私有仓库鉴权方案

### 5.1 SSH 方式（推荐）

仓库已通过 SSH key 授权访问的场景（最常见）：

```bash
# 脚本自动使用 SSH URL 克隆
git clone git@git.dtsimple.pro:ai-project/fuly-harness.git ~/.fuly-harness
```

前提条件：用户已将 SSH 公钥添加到 GitLab 账号。

### 5.2 Personal Access Token 方式

HTTP/HTTPS 场景，通过环境变量传递 token：

```bash
export FULY_HARNESS_TOKEN="glpat-xxxxxxxxxxxx"
fuly-harness init back-end-engineer
```

脚本内部使用 token 构建 URL：

```
https://oauth2:${FULY_HARNESS_TOKEN}@git.dtsimple.pro/ai-project/fuly-harness.git
```

### 5.3 鉴权检测流程

```
检查 SSH key 是否可用
  ├── 可用 → 使用 SSH URL
  └── 不可用 → 检查 FULY_HARNESS_TOKEN 环境变量
                  ├── 有值 → 使用 Token URL
                  └── 无值 → 提示用户配置鉴权并退出
```

---

## 六、各岗位模板设计

### 6.1 模板内容原则

- 使用中文编写
- 提示词聚焦于**角色定位、核心职责、行为准则、输出规范**
- 权限配置最小化，只开放该岗位必需的工具权限
- 不同岗位之间无隐式依赖

### 6.2 各岗位核心职责参考

| 岗位 | 核心职责 | 权限重点 |
|------|---------|---------|
| **product-manager** | 需求分析、PRD 撰写、用户故事梳理、优先级排序 | Read, Grep, Glob（只读为主） |
| **ui-designer** | 设计规范、组件定义、交互流程、视觉审查 | Read, Glob, WebFetch |
| **front-end-engineer** | 前端架构、页面开发、组件封装、性能优化 | 完整读写 + 构建命令 |
| **back-end-engineer** | 服务端架构、API 设计、数据库、系统性能 | 完整读写 + 服务命令 |
| **quality-assurance-engineer** | 测试用例、自动化测试、缺陷跟踪、质量报告 | Read, Grep, Bash(test *) |

### 6.3 模板示例（back-end-engineer）

**system-prompt.md 示例内容：**

```markdown
# 角色定义

你是一名后端工程师，负责服务端架构设计、API 开发、数据库设计和系统性能优化。

## 核心职责

- 设计和实现服务端 API 接口（RESTful / GraphQL）
- 数据库 Schema 设计与优化
- 系统架构设计，确保可扩展性和高可用
- 编写单元测试和集成测试
- 代码审查，保证代码质量

## 行为准则

- 所有 API 设计遵循 RESTful 规范，接口文档先行
- 数据库变更必须提供 migration 文件
- 不引入不必要的依赖，每次新增依赖需说明理由
- 敏感配置通过环境变量管理，不硬编码
- 错误处理覆盖所有边界情况

## 输出规范

- 代码注释使用中文，变量命名使用英文
- API 接口输出包含：路径、方法、参数、响应格式、错误码
- 架构决策使用 ADR 格式记录

## 工具使用偏好

- 优先使用项目已有的技术栈和框架
- 文件操作优先使用 Read/Write/Edit 工具
- 执行命令前说明命令目的

## 协作边界

- 与前端工程师协商 API 接口规范
- 与质量保证工程师配合制定测试策略
- 重大架构决策需记录并通知团队
```

**settings.json 示例内容：**

```json
{
  "permissions": {
    "allow": [
      "Read",
      "Glob",
      "Grep",
      "Edit",
      "Write",
      "Bash(npm *)",
      "Bash(node *)",
      "Bash(git *)",
      "Bash(docker *)",
      "Bash(python *)",
      "Bash(curl *)"
    ],
    "deny": [
      "Bash(rm -rf *)",
      "Bash(DROP TABLE *)"
    ]
  }
}
```

---

## 七、使用流程

### 7.1 首次使用

```bash
# 1. 克隆 fuly-harness 仓库
git clone git@git.dtsimple.pro:ai-project/fuly-harness.git
cd fuly-harness

# 2.（可选）将 bin 目录加入 PATH
export PATH="$PWD/bin:$PATH"
```

### 7.2 在目标项目中定位岗位

```bash
# 进入你的项目
cd /path/to/your-project

# 执行岗位定位（从已克隆的仓库运行）
/path/to/fuly-harness/bin/fuly-harness back-end-engineer
```

脚本完成后，进入 Claude Code 执行初始化。

### 7.3 首次初始化

在 Claude Code 中输入：

```
/init-harness
```

Claude Code 将按照 `/init-harness` 命令的流程，依次执行前置通用 phase、岗位 init-phase、岗位 update-phase、后置通用 phase，完成完整的 Harness 初始化。

### 7.4 更新模板

```bash
# 1. 在 fuly-harness 仓库目录中拉取最新代码
cd /path/to/fuly-harness
git pull

# 2. 在目标项目中进入 Claude Code
cd /path/to/your-project
claude
```

在 Claude Code 中输入：

```
/update-harness
```

`/update-harness` 跳过 init-phase，只更新 workflow/ 和 templates/ 中的日常工作流和模板。

### 7.5 其他操作

```bash
# 预览模式（不实际写入）
fuly-harness front-end-engineer --dry-run

# 强制覆盖已有配置
fuly-harness front-end-engineer --force

# 查看所有可用岗位
fuly-harness --help
```

---

## 八、实现路径（分阶段）

### 阶段一：基础框架搭建 ⏱️ 1-2 天

- [ ] 定义各岗位目录结构（meta.json / system-prompt.md / settings.json）
- [ ] 实现定位脚本 `bin/fuly-harness <role>`（Python 版本，跨平台）
- [ ] 实现仓库本地缓存机制（~/.fuly-harness）
- [ ] 实现参数解析和基础校验

### 阶段二：/init-harness 完整初始化 ⏱️ 2-3 天

- [ ] 实现 `/init-harness` 命令文件创建
- [ ] 实现前置通用 phase（项目确认 + 凭证配置）
- [ ] 实现岗位 init-phase（项目扫描 + 模板生成）
- [ ] 实现岗位 update-phase（workflow/ + templates/ 写入）
- [ ] 实现后置通用 phase（收尾清理）

### 阶段三：/update-harness 增量更新 ⏱️ 1-2 天

- [ ] 实现 `/update-harness` 命令文件创建
- [ ] 实现凭证检查/更新逻辑
- [ ] 实现岗位 update-phase 增量更新（对比版本号，跳过未变更文件）
- [ ] 实现后置通用 phase

### 阶段四：岗位模板内容填充 ⏱️ 3-5 天

- [ ] 逐一定义各岗位的系统提示词（与团队审核）
- [ ] 定义各岗位的权限配置
- [ ] 内部测试各岗位模板效果
- [ ] 根据反馈迭代调整

### 阶段五：体验优化与文档 ⏱️ 1-2 天

- [ ] 完善 README.md（安装、使用、配置说明）
- [ ] 添加初始化报告输出（成功/冲突/下一步）
- [ ] 编写模板贡献指南
- [ ] 添加常见问题 FAQ

---

## 九、关键文件清单

| 文件 | 说明 |
|------|------|
| `bin/fuly-harness` | 岗位定位脚本（主入口） |
| `mcp_server/` | 统一 MCP 服务器（Harness 初始化 + 禅道 + 知识库 + GitLab） |
| `init-workflow/` | 通用初始化流程（前置通用 phase + 后置通用 phase） |
| `{role}/meta.json` | 角色元数据 |
| `{role}/master.md` | 岗位工作流入口 |
| `{role}/system-prompt.md` | 角色系统提示词模板 |
| `{role}/settings.json` | 角色权限配置模板 |
| `{role}/init-workflow/` | 岗位 init-phase（项目扫描 + 模板生成） |
| `{role}/workflow/` | 岗位 update-phase（日常工作流） |
| `{role}/templates/` | 岗位 update-phase（规范模板） |
| `.claude/commands/init-harness.md` | 首次完整初始化命令 |
| `.claude/commands/update-harness.md` | 增量更新命令 |

---

## 十、注意事项

1. **模板审核**：所有提示词内容须经过对应岗位人员审核后再提交
2. **不覆盖用户配置**：脚本默认保守合并，`--force` 才完全覆盖
3. **版本兼容**：meta.json 中的 version 字段用于追踪模板版本
4. **私有仓库安全**：Token 仅通过环境变量传递，不写入脚本或配置文件
5. **跨平台兼容**：脚本使用 Python 实现，确保 Windows / macOS / Linux 均可运行
