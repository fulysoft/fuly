# Phase 1: 项目确认与模板生成

> 本阶段目标：确认项目信息 → 扫描项目代码 → 生成项目专属 Harness 模板。

---

## Part A: 项目确认

> 确认目标项目信息，验证项目有效性。

### Step A.1: 确认项目位置

用户已在目标项目目录下执行了 `fuly-harness init` 命令，Claude 应直接操作当前目录。

```bash
# 确认当前项目信息
pwd
git remote -v  # 查看远程仓库地址
git log --oneline -5  # 查看最近提交
```

### Step A.2: 收集项目信息

向用户确认以下信息（可从 git 配置或现有文档中推断）：

```
请确认项目基本信息：
  • 项目名称: ____
  • 仓库地址: ____ (可从 git remote 获取)
  • 主分支名称: ____ (如 main / master)
  • 项目简介: ____

请确认测试现状：
  • 当前有测试吗？ □ 有  □ 没有
  • 使用的测试框架: ____ (如 JUnit / pytest / Jest 等)
  • 测试覆盖率目标: ____% (如有)
```

验证项目类型:
- [ ] 包含源代码文件
- [ ] 包含构建配置文件
- [ ] 包含测试目录或测试文件（如有）

### 异常处理

**情况 1: 当前目录不是 Git 仓库** — `git remote -v` 返回错误或无输出

```
检测到当前目录还不是 Git 仓库。请问：

1. 这是一个已有项目，需要初始化 Git 吗？
   → 我可以帮你执行 `git init`

2. 这是一个新项目，需要从远程仓库克隆吗？
   → 请提供仓库地址，我帮你克隆

3. 当前目录选错了，需要切换到其他目录吗？
   → 请告诉我正确的项目路径
```

**情况 2: 项目目录为空** — `ls -la` 显示目录为空或只有隐藏文件

```
当前目录是空的。请问：

1. 需要从远程仓库克隆项目吗？
   → 请提供 Git 仓库地址（SSH 或 HTTPS）

2. 这是一个全新项目，需要初始化吗？
   → 请告诉我项目类型（Java/Node.js/Python/Go 等）
   → 以及使用的测试框架
   → 我可以帮你创建基础项目结构和测试配置

3. 目录选错了？
   → 请提供正确的项目路径
```

**情况 3: Git 认证失败** — `git clone` 或 `git pull` 返回 "Permission denied"

```
Git 认证失败。请选择认证方式：

方式 A — SSH Key（推荐）:
  确认 SSH key 已添加到 Git 平台
  测试命令: ssh -T git@example.com

方式 B — Personal Access Token:
  请输入 Token: ____
  （Token 仅用于本次操作，不会写入任何文件）
```

**情况 4: 无法确定项目类型** — 没有明显的源代码文件或构建配置

```
无法自动识别项目类型。请确认：

1. 项目使用什么语言/框架？
   • Java (Spring Boot / Maven / Gradle)
   • Node.js (Express / NestJS / Next.js)
   • Python (Django / Flask / FastAPI)
   • Go (Gin / Echo)
   • 其他: ____

2. 这是后端项目还是全栈项目？
   • 后端
   • 全栈（包含前端）
```

### Part A 输出

```
✓ 项目确认完成
  名称: {project_name}
  仓库: {repo_url}
  当前分支: {current_branch}
  最近提交: {latest_commit}
  测试现状: {有/无测试}
  测试框架: {framework}

→ 进入 Part B: 项目扫描与分析
```

---

## Part B: 项目扫描与分析

> 全面扫描项目代码，提取 6 个维度的关键信息，为 Part C 模板生成提供数据基础。

### Step B.1: 技术栈识别

**扫描对象**: 构建配置、依赖声明、测试配置

```bash
# 根据项目类型检查对应文件
# Java:       pom.xml, build.gradle
# Node.js:    package.json, jest.config.js, vitest.config.ts, cypress.config.ts
# Python:     requirements.txt, pyproject.toml, pytest.ini, conftest.py
# Go:         go.mod
```

**提取信息**:

| 维度 | 提取内容 | 扫描方法 |
|------|---------|---------|
| 语言 | 主语言 + 版本 | 构建配置 |
| 框架 | Web 框架 + 版本 | 依赖声明 |
| 单元测试框架 | JUnit / pytest / Jest / Go test | 依赖声明 |
| 集成测试框架 | TestContainers / Supertest / pytest-django | 依赖声明 |
| E2E 测试 | Cypress / Playwright / Selenium | 依赖声明、配置目录 |
| API 测试 | Postman / REST Client / HTTPie | 配置文件 |
| 性能测试 | JMeter / k6 / Locust | 依赖声明 |
| Mock 工具 | Mockito / unittest.mock / MSW / nock | 依赖声明 |
| 断言库 | AssertJ / chai / pytest assertions | 依赖声明 |
| 覆盖率工具 | JaCoCo / coverage.py / Istanbul | 配置 |
| 代码检查 | SonarQube / ESLint / Pylint | CI 配置 |
| 测试报告 | Allure / JUnit XML / HTML 报告 | 配置 |

**输出格式**:

```markdown
### 测试技术栈清单

| 层次 | 技术 | 版本 | 用途 | 备注 |
|------|------|------|------|------|
| 语言 | Java | 11 | — | — |
| 单元测试 | JUnit 5 | 5.9.0 | 单元测试框架 | — |
| Mock | Mockito | 4.11.0 | 对象模拟 | — |
| ... | ... | ... | ... | ... |
```

---

### Step B.2: 项目结构分析

**扫描对象**: 目录树、测试目录组织

```bash
# 获取项目目录结构
find {target_dir} -type d \
  -not -path '*/.git/*' \
  -not -path '*/node_modules/*' \
  -not -path '*/target/*' \
  -not -path '*/build/*' \
  | head -100
```

**分析要点**:

1. **测试目录位置**: 
   - Java: `src/test/java/` (与 src/main/java 对应)
   - Node.js: `__tests__/` 或 `*.test.ts` 与源码同目录
   - Python: `tests/` 目录
2. **测试组织方式**: 按模块 / 按测试类型 / 混合
3. **测试资源**: 测试数据、配置文件、Mock 文件
4. **测试工具配置**: 测试框架配置文件

**输出格式**:

```markdown
### 测试目录结构

{project}/
├── src/
│   ├── main/           # 源码
│   └── test/           # 测试
│       ├── java/       # 测试代码
│       └── resources/  # 测试资源
├── e2e/                # E2E 测试（如有）
└── test-reports/       # 测试报告（如有）
```

---

### Step B.3: 测试现状分析

**扫描对象**: 现有测试文件（抽样 5-10 个）

**分析方法**:

1. 统计测试文件数量和分布
2. 抽样阅读测试文件，分析测试风格
3. 检查测试覆盖率配置
4. 分析测试数据管理方式

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| 测试类型分布 | 单元测试 / 集成测试 / E2E 测试比例 |
| 测试命名规范 | 测试类/方法命名风格 |
| 测试结构 | Given-When-Then / Arrange-Act-Assert |
| Mock 使用 | Mock 范围、Mock 策略 |
| 断言方式 | 断言库使用、断言粒度 |
| 测试数据 | 硬编码 / 工厂模式 / 外部文件 |
| 覆盖率 | 行覆盖 / 分支覆盖 / 目标值 |
| 运行速度 | 单元测试执行时间 |

**统计命令**:

```bash
# 统计测试文件数量
find {target_dir} -name "*Test*.java" | wc -l  # Java
find {target_dir} -name "*.test.ts" | wc -l     # Node.js
find {target_dir} -name "test_*.py" | wc -l     # Python

# 统计测试方法数量
grep -r "@Test" {target_dir}/src/test | wc -l   # Java JUnit
grep -r "test(" {target_dir}/tests | wc -l      # Python pytest
```

---

### Step B.4: 质量流程提取

**扫描对象**: CI/CD 配置、代码规范配置、质量门禁

```bash
# 检查 CI/CD 配置
ls {target_dir}/.github/workflows/
ls {target_dir}/.gitlab-ci.yml
ls {target_dir}/Jenkinsfile
ls {target_dir}/.circleci/

# 检查代码规范
ls {target_dir}/.eslintrc*
ls {target_dir}/sonar-project.properties
ls {target_dir}/.editorconfig
```

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| CI 触发条件 | Push / PR / 定时 |
| 测试阶段 | 哪些测试在 CI 中运行 |
| 质量门禁 | 覆盖率要求、代码检查要求 |
| 代码规范 | Lint 规则、格式化配置 |
| 静态分析 | SonarQube / CodeClimate |
| 安全扫描 | 依赖漏洞扫描、代码安全扫描 |

---

### Step B.5: 构建与部署分析

**扫描对象**: 构建配置、测试命令

```bash
# 检查构建相关文件
cat {target_dir}/pom.xml | grep -A5 "test"     # Maven
cat {target_dir}/package.json | grep -A2 "test" # npm
```

**提取要点**:
- 单元测试命令
- 集成测试命令
- E2E 测试命令
- 覆盖率报告命令
- 测试报告生成命令

---

### Step B.6: Git 工作流分析

**扫描对象**: Git 分支、Commit 历史、标签

```bash
# 分支信息
git branch -a
git log --oneline -20
git tag

# Commit 消息模式分析
git log --format="%s" -50
```

**提取要点**:
- 分支策略（Gitflow / GitHub Flow / Trunk-based）
- Commit 消息格式
- PR 流程
- 发布流程

---

### 分析结果汇总

Part B 结束后，输出结构化的分析摘要：

```markdown
## 项目分析摘要

### 基本信息
- 项目名称: {name}
- 主语言: {language} {version}
- 框架: {framework}

### 测试现状
- 单元测试: {有/无}，覆盖约 {n} 个类
- 集成测试: {有/无}
- E2E 测试: {有/无}
- 测试覆盖率: {x}% (目标: {y}%)

### 测试技术栈
- 单元测试框架: {framework}
- Mock 工具: {tool}
- 断言库: {library}
- 覆盖率工具: {tool}

### 质量流程
- CI 测试: {配置情况}
- 代码检查: {工具}
- 质量门禁: {要求}

### 关键发现
1. {发现1}
2. {发现2}
3. {发现3}

### 待确认项
- [ ] {需要用户确认的信息1}
- [ ] {需要用户确认的信息2}
```

**如有关键不确定项，在此暂停询问用户后继续。**

### 扫描注意事项

1. **性能优先**: 大项目不要逐文件扫描，用抽样 + 关键文件定位
2. **尊重现状**: 分析项目实际测试模式，不强推特定框架或规范
3. **标记不确定**: 无法确定的信息标记为 `{待确认}`
4. **保留证据**: 关键结论标注来源文件路径

---

## Part C: 模板生成

> 基于 Part B 的分析结果，按标准模板结构生成 9 个项目专属 Harness 文档，写入目标项目。

### 输出规范

#### 文件位置

```
{target_project}/
└── .claude/
    ├── config/                      # ← 新增: 共享配置
    │   ├── accounts.yaml            #     账号注册表 (PAC/PC/PDA/...)
    │   ├── api-conventions.yaml     #     API 调用规约 (固定Header/参数)
    │   └── global-config.yaml       #     全局配置 (超时/重试/开关)
    ├── claude_tests/                # ← 新增: Python 共享模块
    │   ├── __init__.py              #     统一导出
    │   ├── config_loader.py         #     统一配置加载器
    │   ├── api_client.py            #     API 客户端基类
    │   └── auth_manager.py          #     认证管理器
    └── templates/
        ├── 01-project-info.md
        ├── 02-tech-stack.md
        ├── 03-git-workflow.md
        ├── 04-architecture.md
        ├── 05-coding-conventions.md
        ├── 09-test-tech-stack.md
        ├── 10-test-architecture.md
        ├── 11-test-coding-conventions.md
        └── 12-test-environment-config.md
```

#### 内容要求

1. **基于实际项目**: 所有内容必须来自 Part B 的真实分析结果
2. **具体到代码**: 包含真实的测试类名、方法名、断言方式
3. **可直接执行**: 模板中的命令、代码片段应可直接使用
4. **占位符标注**: 无法确定的信息用 `{占位符名}` 标注

---

### 各文件生成指令

### 文件 1: `01-project-info.md` — 项目定义

> 输出模板 → `templates/01-project-info.md`

**数据来源**: Part B Step B.1 + Part A 用户输入

**必填章节**:
1. 项目概述（名称、定位、核心价值）
2. 仓库信息（Git 地址）
3. 技术栈概览（语言、框架）
4. 测试概览（测试框架、覆盖率现状）
5. 核心文档清单（生成的模板文件列表）
6. 质量目标（覆盖率目标、质量标准）

**生成要点**:
- 技术栈从依赖文件中提取
- 测试现状从测试目录统计中获取

---

### 文件 2: `02-tech-stack.md` — 测试技术栈

> 输出模板 → `templates/02-tech-stack.md`

**数据来源**: Part B Step B.1 + B.5

**必填章节**:
1. 测试框架清单（完整表格）
2. 工具链配置（测试框架配置、覆盖率配置）
3. 测试命令清单（单元/集成/E2E/覆盖率）
4. Mock 工具使用方式
5. 测试数据管理（工厂、Fixture、外部数据）
6. 测试报告配置

**生成要点**:
- 依赖表从 pom.xml / package.json 等解析
- 命令从构建配置中提取

---

### 文件 3: `03-git-workflow.md` — Git 工作流

> 输出模板 → `templates/03-git-workflow.md`

**数据来源**: Part B Step B.6

**必填章节**:
1. 仓库地址（SSH + HTTPS）
2. 分支策略
3. 分支命名规范
4. Commit 消息规范
5. PR/MR 流程（含测试要求）
6. Tag 版本规范
7. 发布流程（含测试验证）

**生成要点**:
- 从 Commit 历史推断实际规范
- PR 流程中强调测试通过要求

---

### 文件 4: `04-architecture.md` — 测试架构规范

> 输出模板 → `templates/04-architecture.md`
> **核心文件** — 编写测试前必读

**数据来源**: Part B Step B.2 + B.3 + B.4

**必填章节**:
1. 测试分层（单元 / 集成 / E2E）
2. 测试目录规范（文件组织、命名规则）
3. 测试类/文件命名规范
4. 测试方法命名规范
5. 测试结构规范（AAA / Given-When-Then）
6. Mock 使用规范（何时 Mock、Mock 粒度）
7. 断言规范（断言粒度、断言库使用）
8. 测试数据规范（工厂模式、Fixture）
9. 覆盖率规范（目标、排除规则）

**生成要点**:
- 命名规范从现有测试代码中归纳
- 测试结构从现有测试中分析

---

### 文件 5: `05-coding-conventions.md` — 测试编码约定

> 输出模板 → `templates/05-coding-conventions.md`

**数据来源**: Part B Step B.3

**必填章节**:
1. 单元测试模板（典型测试类/文件示例）
2. 集成测试模板（涉及数据库/外部服务的测试）
3. Mock 使用模板（Mock 配置、验证示例）
4. 测试数据模板（工厂类、Fixture 示例）
5. 测试工具模板（测试辅助方法）
6. 硬性规则（必须做 / 禁止做）
7. 新增测试 Checklist

**生成要点**:
- 代码模板从现有测试中选取代表性样例
- 用 `{Xxx}` 标记可变部分

---

### 文件 6: `09-test-tech-stack.md` — 测试技术栈

> 输出模板 → `templates/09-test-tech-stack.md`

**数据来源**: Part B Step B.1 + B.5

**必填章节**:
1. 测试框架选择（Playwright / pytest / Cypress 等）
2. 测试工具链（断言库、报告工具、覆盖率工具）
3. 测试运行命令（单元/集成/E2E/冒烟）
4. 测试环境配置（base_url、数据库、Redis）
5. 测试数据管理方式（工厂模式、Fixture、CSV/JSON）

**生成要点**:
- 从项目依赖中识别测试框架
- 从构建配置中提取测试命令

---

### 文件 7: `10-test-architecture.md` — 测试架构规范

> 输出模板 → `templates/10-test-architecture.md`

**数据来源**: Part B Step B.2 + B.3

**必填章节**:
1. 测试分层策略（单元 / 集成 / E2E / API）
2. 测试目录结构（文件组织、命名规则）
3. Page Object 模式规范（如适用）
4. 测试数据驱动规范
5. 测试报告格式与输出

**生成要点**:
- 从现有测试代码中归纳架构模式
- 明确测试分层与覆盖率目标

---

### 文件 8: `11-test-coding-conventions.md` — 测试编码约定

> 输出模板 → `templates/11-test-coding-conventions.md`

**数据来源**: Part B Step B.3

**必填章节**:
1. 测试用例命名规范（TC-{模块}-{序号}）
2. 测试代码风格（缩进、注释、断言方式）
3. 测试数据文件命名规范
4. 测试报告命名规范
5. 缺陷记录规范

**生成要点**:
- 从现有测试代码中选取代表性样例
- 用 `{Xxx}` 标记可变部分

---

### 文件 9: `12-test-environment-config.md` — 测试环境配置规范

> 输出模板 → `templates/12-test-environment-config.md`

**数据来源**: Part B Step B.5 + 用户输入

**必填章节**:
1. 环境分类（开发/测试/预发/生产）
2. 环境变量命名规范
3. Docker 测试环境配置（如适用）
4. Mock 服务配置规范
5. 环境健康检查清单

**生成要点**:
- 从项目 Docker/CI 配置中提取环境信息
- 明确各环境的地址与数据隔离策略

---

### 生成后处理

#### 1. 复制共享配置和 Python 模块

将 Harness 模板中的共享配置和 Python 模块复制到目标项目：

```bash
# 复制共享配置 YAML
mkdir -p {target_dir}/.claude/config
cp {harness_root}/quality-assurance-engineer/config/*.yaml {target_dir}/.claude/config/

# 复制 Python 共享模块
mkdir -p {target_dir}/.claude/claude_tests
cp {harness_root}/quality-assurance-engineer/tests/*.py {target_dir}/.claude/claude_tests/
```

> 📌 **说明**: 这些文件是项目级共享资产。`config/` 下的 YAML 文件定义了账号体系、API 规约和全局开关；`claude_tests/` 下的 Python 模块提供了统一配置加载、API 客户端基类和认证管理器。所有测试脚本通过 `from claude_tests import ...` 引用。

#### 1.5. 同步 Harness 内部文档目录

> `/init-harness` 场景下同样要把 harness 仓库里 `quality-assurance-engineer/` 下的 workflow / templates / skills / references / environments 五个目录同步到项目 `.claude/`。逻辑与 `/update-harness` 的 [Phase 2 Step 2.4.6](phase2-update.md#step-246-同步-harness-内部文档到-claude) 完全一致——包括"真实内容变更判断"（`diff -r --strip-trailing-cr -I '^[[:space:]]*$'`）和本地 git 历史的询问机制。

```bash
# 合并执行（与 phase2 同一段脚本）
for DIR in workflow templates skills references environments; do
  SRC={harness_root}/quality-assurance-engineer/$DIR
  DST={target_dir}/.claude/$DIR
  [ ! -d "$SRC" ] && continue

  if [ ! -d "$DST" ]; then
    cp -r "$SRC" "$DST"
    echo "✓ $DIR/ 首次安装"
    continue
  fi

  REAL_DIFF=$(diff -r --strip-trailing-cr \
    -I '^[[:space:]]*$' \
    -x '.DS_Store' -x '*.bak' \
    "$SRC" "$DST" | head -n 20)

  if [ -z "$REAL_DIFF" ]; then
    echo "• $DIR/ 无真实变更，跳过"
  else
    echo "✓ $DIR/ 真实变更，覆盖"
    rm -rf "$DST"
    cp -r "$SRC" "$DST"
  fi
done
```

> ⚠️ `/init-harness` 场景下 `.claude/workflow/` 等目录一般不存在（首次安装），所以绝大多数情况走"首次安装"分支直接 `cp -r`。只有用户**重复执行** `/init-harness` 时才会触发真实变更判断。

#### 2. 注入 CLAUDE.md 引用

在目标项目 CLAUDE.md 末尾添加模板引用：

```markdown
<!-- fuly-harness:templates -->
## Harness 模板

| 文件 | 内容 | 何时阅读 |
|------|------|----------|
| [01-项目定义](.claude/templates/01-project-info.md) | 项目概述/技术栈/测试概览 | 了解项目 |
| [02-测试技术栈](.claude/templates/02-tech-stack.md) | 测试框架/命令/配置 | 编写测试前 |
| [03-Git 工作流](.claude/templates/03-git-workflow.md) | 分支/Commit/PR 流程 | 提交代码前 |
| [04-测试架构](.claude/templates/04-architecture.md) | 测试分层/命名/Mock 规范 | 编写测试前必读 |
| [05-测试编码约定](.claude/templates/05-coding-conventions.md) | 代码模板/规则 | 编写测试时 |
| [09-测试技术栈](.claude/templates/09-test-tech-stack.md) | QA 测试框架/工具链 | 测试工作前 |
| [10-测试架构规范](.claude/templates/10-test-architecture.md) | QA 测试分层/目录结构 | 测试设计前必读 |
| [11-测试编码约定](.claude/templates/11-test-coding-conventions.md) | QA 命名/风格规范 | 编写测试时 |
| [12-测试环境配置](.claude/templates/12-test-environment-config.md) | 环境配置/健康检查 | 环境配置时 |
<!-- /fuly-harness:templates -->
```

#### 2. 输出初始化报告

```
═══ 质量保证工程师 Harness 初始化完成 ═══

项目: {project_name}
路径: {target_dir}

已生成文件:
  ✓ .claude/config/accounts.yaml
  ✓ .claude/config/api-conventions.yaml
  ✓ .claude/config/global-config.yaml
  ✓ .claude/claude_tests/__init__.py
  ✓ .claude/claude_tests/config_loader.py
  ✓ .claude/claude_tests/api_client.py
  ✓ .claude/claude_tests/auth_manager.py
  ✓ .claude/templates/01-project-info.md
  ✓ .claude/templates/02-tech-stack.md
  ✓ .claude/templates/03-git-workflow.md
  ✓ .claude/templates/04-architecture.md
  ✓ .claude/templates/05-coding-conventions.md
  ✓ .claude/templates/09-test-tech-stack.md
  ✓ .claude/templates/10-test-architecture.md
  ✓ .claude/templates/11-test-coding-conventions.md
  ✓ .claude/templates/12-test-environment-config.md
  ✓ CLAUDE.md（已添加模板引用）

测试现状:
  • 单元测试: {现状}
  • 测试覆盖率: {当前值}%

待补充项:
  • {占位符1} — 说明
  • {占位符2} — 说明

建议下一步:
  1. 检查 .claude/config/accounts.yaml 设置账号环境变量
  2. 检查 04-architecture.md 是否准确反映项目测试规范
  3. 根据团队习惯调整测试编码约定
  4. 按照模板规范编写新测试

→ 进入 Phase 2: 外部规范同步
```

---

### 注意事项

1. **不覆盖已有模板**: 如果 `.claude/templates/` 中已有同名文件，先询问用户是否覆盖
2. **保留判断**: 分析结果中的主观判断需标注为建议而非事实
3. **增量更新**: 重新生成时，保留用户手动修改过的部分

---

## 交互原则

1. **主动澄清**: 遇到问题不要直接报错，先询问用户意图
2. **提供选项**: 给出明确的选项，降低用户决策成本
3. **解释原因**: 说明为什么要问这个问题，帮助用户理解
4. **记录选择**: 将用户的决策记录到后续流程中
5. **保持灵活**: 根据用户回答调整后续步骤
