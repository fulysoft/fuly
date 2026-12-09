# Phase 2: 项目扫描与分析

> 返回主控: [../master.md](../master.md)
> 前置: Phase 1 完成（项目已克隆到本地）

---

## 目标

全面扫描目标项目代码，提取 6 个维度的关键信息，为 Phase 3 模板生成提供数据基础。

> ⚠️ **扫描约束**：扫描历史代码时，不得从历史代码的违反行为推断约束强度。即使历史代码中存在违反架构规范的行为（如使用了 LambdaQueryWrapper、跨层调用等），也必须按架构文档的约束来记录，标注为"违规"而非"允许"。

---

## 扫描维度与步骤

### Step 2.1: 技术栈识别

**扫描对象**: 构建配置、依赖声明、运行时配置

```bash
# 根据项目类型检查对应文件
# Java:       pom.xml, build.gradle, application.yml, application.properties
# Node.js:    package.json, tsconfig.json, next.config.js, vite.config.ts
# Python:     requirements.txt, pyproject.toml, setup.py, Pipfile
# Go:         go.mod, go.sum
# .NET:       *.csproj, *.sln
# PHP:        composer.json
# Rust:       Cargo.toml
```

**提取信息**:

| 维度 | 提取内容 | 扫描方法 |
|------|---------|---------|
| 语言 | 主语言 + 版本 | 构建配置、语言版本文件 |
| 框架 | Web 框架 + 版本 | 依赖声明 |
| ORM | 数据访问框架 | 依赖声明 |
| 数据库 | 数据库类型 + 版本 | 配置文件、驱动依赖 |
| 缓存 | 缓存方案 | 依赖声明、配置 |
| 中间件 | MQ、搜索引擎等 | 依赖声明、配置 |
| 测试 | 测试框架 | 依赖声明 |
| API 文档 | Swagger/OpenAPI 等 | 依赖声明、注解 |
| 构建工具 | Maven/Gradle/npm/go build 等 | 构建文件 |
| 部署 | Docker/K8s 配置 | Dockerfile、docker-compose.yml、k8s yaml |

> ⚠️ **Java 项目 ORM 强制规范**
>
> - **禁止使用 `LambdaQueryWrapper`**: 新增代码中严禁使用 `LambdaQueryWrapper`、`QueryWrapper` 等 MyBatis-Plus 查询构造器，所有查询逻辑必须通过 XML 实现
> - **禁止直接调用基类内置方法**: 新增代码不得直接调用 `BaseMapper` 的 `selectById`、`insert` 等 MP 内置方法，所有数据访问方法必须通过自定义 XML 方法实现
> - **历史代码不强制改造**: 若目标项目中已有使用 MyBatis-Plus 的历史代码，保持现状，不要求重构
> - **新增代码统一使用 MyBatis + XML**: 所有新增的 Mapper 接口、SQL 语句必须使用原生 MyBatis + XML Mapper 文件编写，SQL 逻辑集中在 XML 中
> - **扫描时标记**: 若识别到 `mybatis-plus` 依赖，需在分析摘要的"关键发现"中明确标注，并记录现有 MyBatis-Plus 的使用范围（涉及模块/实体数量），便于后续划分新老代码边界

**输出格式**:

```markdown
### 技术栈清单

| 层次 | 技术 | 版本 | 用途 | 备注 |
|------|------|------|------|------|
| 语言 | Java | 11 | — | 不使用 17+ 特性 |
| 框架 | Spring Boot | 2.6.11 | Web 框架 | — |
| ORM | MyBatis | 2.2.2 | 数据访问 | 新项目禁止使用 LambdaQueryWrapper，必须使用 MyBatis + XML |
| ... | ... | ... | ... | ... |
```

---

### Step 2.2: 项目结构分析

**扫描对象**: 目录树、模块结构

```bash
# 获取项目目录结构（忽略 .git、node_modules、target、build 等）
find {target_dir} -type f \
  -not -path '*/.git/*' \
  -not -path '*/node_modules/*' \
  -not -path '*/target/*' \
  -not -path '*/build/*' \
  -not -path '*/__pycache__/*' \
  -not -path '*/.idea/*' \
  | head -200
```

**分析要点**:

1. **模块划分**: 单模块 / 多模块（Maven multi-module、monorepo、workspace）
2. **分层方式**: 按层分包（controller/service/dao）/ 按功能分包（user/order/product）
3. **代码组织**: 源码目录结构、配置文件位置、资源文件位置
4. **前端结构**: 如有前端代码，分析页面/组件/路由组织

**输出格式**:

```markdown
### 项目模块结构

{项目根目录}/
├── module-a/        # 模块 A 说明
│   ├── src/main/java/...
│   └── src/main/resources/
├── module-b/        # 模块 B 说明
└── common/          # 公共模块
```

---

### Step 2.3: 架构模式提取

**扫描对象**: 核心源码文件（Controller、Service、Repository/DAO、Model/Entity）

**分析方法**:

1. 找到入口类/主配置类，确认框架启动方式
2. 找到 Controller/Handler 层文件，分析 API 组织方式
3. 找到 Service 层文件，分析业务逻辑组织
4. 找到 Repository/DAO 层文件，分析数据访问模式
5. 找到 Model/Entity/DTO 文件，分析对象模型

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| 分层架构 | 几层？每层职责？层间调用规则？ |
| 对象模型 | Entity / DTO / VO / DO 如何划分？转换方式？ |
| API 风格 | RESTful / RPC / GraphQL？URL 命名规则？ |
| 响应格式 | 统一响应封装？分页封装？ |
| 异常处理 | 全局异常处理？错误码规范？ |
| 认证鉴权 | JWT / Session / OAuth？拦截器/中间件？ |
| 状态管理 | 状态机模式？枚举管理？ |
| 事件机制 | 同步/异步事件？消息队列？ |

**抽样方法**: 每个层选取 2-3 个有代表性的文件精读，而非全部扫描。

---

### Step 2.4: 编码规范发现

**扫描对象**: 各层源码文件（抽样 5-10 个文件）

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| 命名约定 | 类名、方法名、变量名、常量名的命名风格 |
| 注释风格 | 中文/英文？JSDoc/Javadoc？行注释/块注释？ |
| 日志规范 | 日志框架？日志级别使用？链路追踪？ |
| 校验方式 | @Valid？自定义校验？校验消息格式？ |
| 枚举使用 | 状态枚举定义方式？getByCode 模式？ |
| 工具类 | 日期处理、字符串处理、ID 生成等公共工具 |
| 配置管理 | 配置方式（yaml/env/properties）？敏感信息处理？ |

---

### Step 2.5: 构建与部署分析

**扫描对象**: 构建配置、Dockerfile、CI/CD 配置

```bash
# 检查构建和部署相关文件
ls {target_dir}/Dockerfile
ls {target_dir}/docker-compose.yml
ls {target_dir}/.github/workflows/
ls {target_dir}/.gitlab-ci.yml
ls {target_dir}/Jenkinsfile
ls {target_dir}/Makefile
```

**提取要点**:
- 构建命令（mvn package / npm build / go build 等）
- 测试命令（mvn test / npm test / pytest 等）
- 启动命令
- Docker 镜像配置（基础镜像、端口、环境变量）
- CI/CD 流水线阶段
- 部署目标环境

---

### Step 2.6: Git 工作流分析

**扫描对象**: Git 分支、Commit 历史、标签

```bash
# 分支信息
git branch -a                          # 所有分支
git log --oneline -20                  # 最近 20 条提交
git log --oneline --all --graph -30    # 分支图
git tag                                # 标签列表

# Commit 消息模式分析
git log --format="%s" -50              # 最近 50 条提交消息
```

**提取要点**:
- 分支策略（Gitflow / GitHub Flow / Trunk-based / 无规范）
- Commit 消息格式（Conventional Commits / 自定义 / 无规范）
- 发布流程（Tag / Release 分支 / 无规范）
- 多人协作模式

---

## 分析结果汇总

Phase 2 结束后，输出结构化的分析摘要：

```markdown
## 项目分析摘要

### 基本信息
- 项目名称: {name}
- 主语言: {language} {version}
- 框架: {framework}
- 数据库: {database}

### 架构概要
- 分层: {layers}
- 对象模型: {object_pattern}
- API 风格: {api_style}

### 编码特征
- 命名风格: {naming}
- 注释语言: {comment_lang}
- 测试框架: {test_framework}

### 关键发现
1. {发现1}
2. {发现2}
3. {发现3}

### 待确认项
- [ ] {需要用户确认的信息1}
- [ ] {需要用户确认的信息2}
```

**如有关键不确定项，在此暂停询问用户后继续。**

---

## 注意事项

1. **性能优先**: 大项目不要逐文件扫描，用抽样 + 关键文件定位
2. **尊重现状**: 分析项目实际模式，不强推特定架构或规范
3. **标记不确定**: 无法确定的信息标记为 `{待确认}`，Phase 3 中保留占位符
4. **保留证据**: 关键结论标注来源文件路径，便于用户验证
