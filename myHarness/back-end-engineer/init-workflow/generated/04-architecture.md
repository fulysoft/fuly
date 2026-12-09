# {序号} - 架构规范

> 返回主入口: [CLAUDE.md](../../CLAUDE.md)
> **编码前必读此文件。** 详细代码模板见 `templates/05-coding-conventions.md`。

---

## 分层架构

```
┌─────────────────────────────────────────────────────────┐
│  {Layer 1} ({path1}/)                                    │
│  {职责描述}                                              │
├─────────────────────────────────────────────────────────┤
│  {Layer 2} ({path2}/)                                    │
│  {职责描述}                                              │
├─────────────────────────────────────────────────────────┤
│  {Layer 3} ({path3}/)                                    │
│  {职责描述}                                              │
├─────────────────────────────────────────────────────────┤
│  {Layer 4} ({path4}/)                                    │
│  {职责描述}                                              │
└─────────────────────────────────────────────────────────┘
```

---

## 数据流向

```
请求入:
  HTTP → {Layer1} → {Layer2} → {Layer3} → {Layer4} → {数据库}

响应出:
  {数据库} → {Layer4} → {Layer3} → {Layer2} → {Layer1} → HTTP

{如有事件流:}
事件流:
  {事件发布} → {事件消费} → {业务处理}
```

---

## 层间调用规则

```
✅ 允许:
  {允许的调用关系1}
  {允许的调用关系2}

❌ 禁止:
  {禁止的调用关系1}
  {禁止的调用关系2}
```

---

## 对象模型

```
{描述各层使用的对象类型及其转换方式}

API 入参 → {Param/DTO} → {转换方式} → {Entity/Model} → {转换方式} → {DO/Record} → DB
API 出参 ← {VO/Response} ← {转换方式} ← {Entity/Model} ← {转换方式} ← {DO/Record}
```

| 对象类型 | 使用层 | 命名规则 | 示例 |
|---------|--------|---------|------|
| {入参} | {层} | {规则} | {示例} |
| {实体} | {层} | {规则} | {示例} |
| {出参} | {层} | {规则} | {示例} |
| {数据对象} | {层} | {规则} | {示例} |

---

## 公共基础包（com.fuly.common）

> ⚠️ **本节内容由 Phase 1 扫描结果填充，编码前必须确认所有基类继承关系。**

### 包结构

```
com.fuly.common/
├── dal/                    # 数据访问层基类
│   ├── {BaseEntity}        # 实体基类（含 id/createTime/updateTime 等通用字段）
│   ├── {BaseMapper}        # Mapper 基类（如项目使用原生 MyBatis，此处为接口约定）
│   ├── {BaseService}       # Service 基类
│   └── ...
├── web/                    # Web 层基类 / 工具
│   ├── {BaseController}    # Controller 基类
│   ├── {Result}            # 统一响应封装
│   └── ...
├── util/                   # 工具类
│   └── ...
└── exception/              # 异常定义
    └── ...
```

### DAL 基类继承关系

> 基于 Phase 1 扫描结果，记录 DAL 层基类的实际继承链。编码时**新实体必须继承正确的基类**，禁止自行定义通用字段。

```
{扫描发现的继承链，示例：}

com.fuly.common.dal.BaseEntity
    ├── id: Long            （主键，自增）
    ├── createTime: Date    （创建时间，自动填充）
    ├── updateTime: Date    （更新时间，自动填充）
    ├── createBy: String    （创建人）
    └── updateBy: String    （更新人）

com.fuly.common.dal.SoftDeleteEntity extends BaseEntity
    └── deleted: Integer    （逻辑删除标志：0-正常，1-已删除）

项目实体继承关系：
    {Entity} extends {SoftDeleteEntity / BaseEntity}
```

### 使用规范

| 规则 | 说明 |
|------|------|
| ✅ 新实体必须继承基类 | 从 `com.fuly.common.dal` 中选择合适的基类继承 |
| ✅ 通用字段不重复定义 | `id`、`createTime`、`updateTime` 等由基类提供，禁止在子类重新声明 |
| ✅ Mapper 继承项目基类 | Mapper 可继承项目自定义的 BaseMapper（如 `com.fuly.common.dal.BaseMapper`），但禁止直接调用其内置方法 |
| ✅ SQL 必须写在 XML 中 | 所有查询逻辑通过 XML Mapper 文件实现，禁止使用 `LambdaQueryWrapper` |
| ❌ 禁止直接修改 common 包 | `com.fuly.common` 为跨项目共享包，变更需走独立评审 |
| ❌ 禁止使用 `LambdaQueryWrapper` | 新增代码严禁使用 `LambdaQueryWrapper`、`QueryWrapper` 等 MP 查询构造器 |
| ❌ 禁止直接调用基类内置方法 | 不得直接调用 `BaseMapper` 的 `selectById`、`insert` 等 MP 内置方法，必须通过自定义 XML 方法实现 |

### Phase 1 扫描记录

> 以下为 Phase 1（项目扫描）识别的关键信息，请确认后填入：

```
扫描时间: YYYY-MM-DD
扫描范围: src/main/java/**/*.java

发现的基类:
  - {类全名}: {继承自 / 实现了什么}

已存在的实体继承示例:
  - {ExistingEntity} extends {BaseEntity}

Mapper 接口现状:
  - {ExampleMapper}: {是否继承基类 / 是否使用 @Mapper}

特殊约定:
  - {项目特有的约定}
```

---

## 命名规范

| 类型 | 规则 | 示例 |
|------|------|------|
| {类型1} | {规则} | {示例} |
| {类型2} | {规则} | {示例} |
| {类型3} | {规则} | {示例} |

### 方法命名

| 操作 | {Layer1} | {Layer2} | {Layer3} | {Layer4} |
|------|----------|----------|----------|----------|
| 创建/更新 | {method} | {method} | {method} | {method} |
| 删除 | {method} | {method} | {method} | {method} |
| 详情 | {method} | {method} | {method} | {method} |
| 分页 | {method} | {method} | {method} | {method} |

### API 路径

```
{列出已有的 API 路径及其规则}

{module}/{action}
{module}/save, {module}/delete, {module}/page, {module}/info
```

---

## 统一响应格式

```json
// 成功
{
  "status": 200,
  "data": {},
  "message": null
}

// 失败
{
  "status": 400,
  "error": "ERROR_CODE",
  "data": null,
  "message": "错误描述"
}
```

---

## 异常处理规范

```
{描述异常处理机制}

错误码规范:
  400 = 参数错误
  401 = 未认证
  403 = 无权限
  404 = 数据不存在
  500 = 系统错误
  {其他业务错误码规则}
```

---

## 认证规范

```
{描述认证方式}

认证流程:
  请求 → {中间件/拦截器} → {验证逻辑} → 业务处理
```
