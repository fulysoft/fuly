# 后端工程师 — Claude Code 初始化流程文档

> 本文档描述在一个具体业务项目中，从零开始初始化 Claude Code 的完整流程。
> 包含每一步的用户操作、脚本行为、Claude Code 交互内容，可直接作为执行手册使用。

---

## 流程总览

```
用户执行命令
  │
  ▼
┌──────────────────────────────────────────┐
│ 阶段 0: 脚本准备                          │
│ fuly-harness back-end-engineer     │
│ • 定位本地 fuly-harness 仓库             │
│ • 注入 .claude/ 工作流配置                 │
│ • 启动 Claude Code                        │
└──────────────────────┬───────────────────┘
                       ▼
┌──────────────────────────────────────────┐
│ 阶段 1: 项目确认（Claude 执行）            │
│ • 确认当前目录为目标项目                   │
│ • 收集项目基本信息                         │
└──────────────────────┬───────────────────┘
                       ▼
┌──────────────────────────────────────────┐
│ 阶段 2: 项目扫描与分析                     │
│ • Claude 扫描代码结构、技术栈、架构模式     │
│ • 输出分析摘要，用户确认/修正              │
└──────────────────────┬───────────────────┘
                       ▼
┌──────────────────────────────────────────┐
│ 阶段 3: 模板生成                          │
│ • Claude 按模板结构生成 5 个项目专属文档    │
│ • 写入 .claude/project-info/                 │
│ • 更新 CLAUDE.md                          │
└──────────────────────┬───────────────────┘
                       ▼
              初始化完成，开始使用
```

---

## 阶段 0: 脚本准备

### 用户操作

**Windows CMD：**

```cmd
D:\projects\teamwork-backend> set PATH=D:\code\fuly\fuly-harness\bin;%PATH%

D:\projects\teamwork-backend> fuly-harness back-end-engineer
```

**Linux / macOS：**

```bash
$ export PATH="/path/to/fuly-harness/bin:$PATH"

$ cd /path/to/teamwork-backend
$ fuly-harness back-end-engineer
```

### 脚本自动执行

```
═══ fuly-harness 初始化 ═══

✓ 岗位: 后端工程师 v1.0.0
✓ 已写入 CLAUDE.md（工作流入口）
✓ 已创建 /init-harness 命令

═══ 初始化配置完成 ═══

目标项目: D:\projects\teamwork-backend

正在启动 Claude Code...
```

### 脚本写入的内容

**`teamwork-backend/CLAUDE.md`**（追加）：

```markdown
<!-- fuly-harness:workflow -->
# Harness 初始化工作流

当前项目正在进行后端工程师 Harness 初始化。
请查找 fuly-harness 仓库（`~/.fuly-harness` 或环境变量 `FULY_HARNESS_ROOT`），
读取 `back-end-engineer/init-workflow/master.md` 并按阶段执行初始化。
<!-- /fuly-harness:workflow -->
```

**`teamwork-backend/.claude/commands/init-harness.md`**：

```markdown
请查找 fuly-harness 仓库（`~/.fuly-harness` 或环境变量 `FULY_HARNESS_ROOT`），
读取 `back-end-engineer/init-workflow/master.md` 中定义的流程，
为当前项目执行后端工程师 Harness 完整初始化。
从 Phase 1 开始，逐步执行。
```

---

## 阶段 1: 项目确认

> Claude Code 启动后，自动读取工作流配置并开始执行。

### Claude Code 行为

Claude 读取 `master.md` → 读取 `phase1-confirm.md`，确认当前目录为有效项目。

### Claude 输出示例

```
你好！我来为这个项目执行后端工程师 Harness 初始化。

═══ Phase 1: 项目确认 ═══

确认当前项目信息：

  项目路径: D:\projects\teamwork-backend
  最近提交: abc1234 - "feat: 增加缺陷管理模块"
  默认分支: main
  提交总数: 342

✓ 项目代码完整，Git 历史正常。

→ 进入 Phase 2: 项目扫描与分析
  这一步我会扫描项目代码，分析技术栈、架构和编码规范。
  预计需要几分钟，请稍候...
```

---

## 阶段 2: 项目扫描与分析

### Claude Code 行为

Claude 按 `phase2-scan.md` 定义的 6 个维度扫描项目：

#### 扫描动作明细

```
Step 2.1: 技术栈识别
  → 读取 pom.xml / package.json / build.gradle
  → 读取 application.yml / .env / application.properties
  → 扫描 import 语句确定框架版本

Step 2.2: 项目结构分析
  → find 扫描目录树（排除 .git、target、node_modules）
  → 分析模块划分（单模块 / 多模块 / monorepo）
  → 确定分层方式（按层分包 / 按功能分包）

Step 2.3: 架构模式提取
  → 抽样读取 Controller、Service、Repository 文件（每层 2-3 个）
  → 分析分层架构、对象模型、调用规则
  → 识别统一响应格式、异常处理、认证方式

Step 2.4: 编码规范发现
  → 抽样 5-10 个文件，分析命名、注释、日志、校验方式

Step 2.5: 构建与部署
  → 检查 Dockerfile、docker-compose.yml、CI/CD 配置
  → 确定构建/测试/启动命令

Step 2.6: Git 工作流
  → git branch -a、git log --oneline -50、git tag
  → 推断分支策略和 Commit 规范
```

### Claude 输出示例（分析摘要）

```
═══ Phase 2: 项目扫描与分析 ═══

扫描完成，以下是分析摘要：

## 项目分析摘要

### 基本信息
- 项目名称: teamwork-backend
- 主语言: Java 11
- 框架: Spring Boot 2.6.11
- ORM: MyBatis 2.2.2
- 数据库: MySQL 8.0
- 缓存: Spring Data Redis (Lettuce)
- 构建工具: Maven
- 测试框架: JUnit 5 + Mockito

### 架构概要
- 分层: 五层架构（Web → Biz → Core → Repository → DAL）
- 对象模型: Param / Entity / DO / VO 四层隔离，MapStruct 转换
- API 风格: RESTful，POST 为主，路径 /{module}/{action}
- 统一响应: ResultVO<T> 封装
- 异常处理: BizException + BizErrorEnum
- 认证: JWT + Redis（@TWAuth 注解）
- 状态机: 策略模式（@XxxAction 注解 + ActionContainer）

### 编码特征
- 命名风格: 大驼峰类名，小驼峰方法名
- 注释语言: 中文注释
- 日志: Logback + MDC traceId
- 业务编码: Redis 原子自增（前缀-日期-序号）

### 关键发现
1. 项目有完整的分层架构和编码规范，但缺少单元测试
2. 使用事件驱动模式，Core 层发布事件，Consumer 消费
3. 状态机使用策略模式实现，每个动作对应一个 Handler

### 待确认项
- [ ] 环境地址（MySQL/Redis 实际地址）需要补充
- [ ] 是否有 API 网关或微服务拆分？
- [ ] 日志中的 traceId 字段名是否固定为 ZEN-TRACE-ID？

以上分析是否准确？有需要修正或补充的地方吗？
```

### 用户交互

```
用户: 基本正确。环境地址我稍后补充。没有 API 网关，是单体应用。
     traceId 字段名确认是 ZEN-TRACE-ID。

Claude: 收到，信息已确认。进入 Phase 3: 模板生成。
```

---

## 阶段 3: 模板生成

### Claude Code 行为

Claude 按 `phase3-generate.md` 的指令，将 Phase 2 的分析结果填充到 5 个模板文件中。

### 生成文件清单

```
teamwork-backend/
└── .claude/
    └── templates/
        ├── 01-project-info.md       ← 项目概述、仓库、环境、实体关系
        ├── 02-tech-stack.md         ← 依赖表、配置、模块结构
        ├── 03-git-workflow.md       ← 分支策略、Commit 规范
        ├── 04-architecture.md       ← 五层架构、命名、API 规范
        └── 05-coding-conventions.md ← 各层代码模板、硬性规则
```

### 生成内容示例（04-architecture.md 节选）

```markdown
# 04 - 架构规范

> 返回主入口: [CLAUDE.md](../CLAUDE.md)
> **编码前必读此文件。** 详细代码模板见 `templates/05-coding-conventions.md`。

---

## 五层架构

┌─────────────────────────────────────────────────────────┐
│  WEB 层 (web/)                                          │
│  Controller + Param(入参DTO) + VO(出参DTO)              │
│  职责: 参数校验、对象转换、响应封装                        │
├─────────────────────────────────────────────────────────┤
│  BIZ 层 (biz/)                                          │
│  BizService 接口 + 实现                                  │
│  职责: 事务管理(@Transactional)、业务编排、参数校验       │
├─────────────────────────────────────────────────────────┤
│  CORE 层 (core/)                                        │
│  CoreService + ActionHandler(策略) + EventConsumer       │
│  职责: 核心业务逻辑、状态机、事件发布/消费                │
├─────────────────────────────────────────────────────────┤
│  REPOSITORY 层 (repository/)                            │
│  Repository 接口 + 实现                                  │
│  职责: DO↔Entity 转换、封装复杂查询                      │
├─────────────────────────────────────────────────────────┤
│  DAL 层 (dal/)                                          │
│  Mapper 接口 + XML + DO                                  │
│  职责: 数据库 CRUD                                       │
└─────────────────────────────────────────────────────────┘

---

## 命名规范

| 类型 | 规则 | 示例 |
|------|------|------|
| Controller | `XxxController` | `DemandController` |
| Biz 接口 | `XxxBizService` | `DemandBizService` |
| Biz 实现 | `XxxBizServiceImpl` | `DemandBizServiceImpl` |
| Core 接口 | `XxxCoreService` | `DemandCoreService` |
| Repository 接口 | `XxxRepository` | `DemandRepository` |
| Mapper (基础) | `XxxBaseMapper` | `DemandBaseMapper` |
| DO | `XxxDO` | `DemandDO` |
| Entity | `XxxEntity` | `DemandEntity` |
| 入参 | `动作 + Xxx + Param` | `SaveDemandParam` |
| 出参 | `XxxVO` | `DemandVO` |
| Convertor | `XxxConvertor` | `DemandConvertor` |
| 状态枚举 | `XxxStateEnum` | `DemandStateEnum` |
| Handler | `Xxx + 动作 + Handler` | `DemandPublishHandler` |

...（其余章节根据实际项目代码填充）
```

### Claude 最终输出

```
═══ Phase 3: 模板生成 ═══

✓ 已写入 .claude/project-info/01-project-info.md
✓ 已写入 .claude/project-info/02-tech-stack.md
✓ 已写入 .claude/project-info/03-git-workflow.md
✓ 已写入 .claude/project-info/04-architecture.md
✓ 已写入 .claude/project-info/05-coding-conventions.md
✓ 已更新 CLAUDE.md（添加模板引用）

═══ 后端工程师 Harness 初始化完成 ═══

项目: teamwork-backend
路径: D:\projects\teamwork-backend

已生成 5 个模板文件，基于项目实际代码分析。

待补充项:
  • 环境地址（MySQL/Redis）— 在 01-project-info.md 中补充
  • {其他占位符}

建议下一步:
  1. 检查 04-architecture.md 是否准确反映项目架构
  2. 补充环境地址等敏感信息
  3. 现在可以直接向 Claude 提问项目相关问题，
     Claude 会参考这些模板回答
```

---

## 初始化完成后：日常使用

### Claude Code 自动加载

此后每次在项目目录中启动 Claude Code，它会自动读取 `CLAUDE.md` 和 `.claude/project-info/` 中的文件，具备以下能力：

| 能力 | 说明 |
|------|------|
| 理解项目架构 | 知道五层分层、对象隔离、调用规则 |
| 遵循编码规范 | 命名、注释、API 设计符合项目约定 |
| 生成正确代码 | 按各层代码模板生成，不跳层、不混用对象 |
| 技术方案设计 | 按 05 模板输出技术方案文档 |
| Code Review | 按架构规范检查代码合规性 |

### 典型使用场景

```bash
# 场景 1: 开发新模块
用户: 根据 PRD 开发"缺陷管理"模块，请先输出技术方案

Claude: （读取 04-architecture.md 和 05-coding-conventions.md）
        （按项目规范输出技术方案，包含数据库设计、状态机、API 设计）

# 场景 2: 代码审查
用户: review 一下最近的提交

Claude: （按 04-architecture.md 的规范逐层检查）
        （输出审查报告：分层是否合规、命名是否正确、异常处理是否完整）

# 场景 3: 新人上手
用户: 解释一下这个项目的请求处理流程

Claude: （基于 04-architecture.md 的数据流向章节）
        （输出完整请求链路：HTTP → Controller → Biz → Core → Repository → DAL）
```

---

## 附录：命令速查

```bash
# ── 初始化 ──
# 在目标项目目录下执行
fuly-harness back-end-engineer

# 指定目标项目路径
fuly-harness back-end-engineer --path /path/to/project

# ── 在 Claude Code 中 ──
/init-harness      # 触发完整初始化（含 init-phase + update-phase）
/update-harness    # 触发增量更新（仅 update-phase）

# ── 更新模板 ──
cd fuly-harness && git pull          # 拉取最新模板定义
cd your-project && claude             # 启动 Claude Code
/init-harness                         # 重新扫描并更新模板
```
