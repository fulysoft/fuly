# Step 2: 技术文档输出

> 返回主控: [master.md](../master.md)
> 前置: [Step 1](step1-requirement-and-gap-analysis.md) 完成（Gap 分析已评审通过并上传知识库）

---

## 执行追踪与评估

继续更新 `workflow/{REQ-ID}-execution-trace.md` 和 `workflow/{REQ-ID}-evaluation.md`，不得重建或覆盖 Step 1 记录。

记录 Gap 定稿、Harness、代码抽样和技术文档模板的有效上下文；记录 Skill 与 Tool/MCP 调用的脱敏摘要、耗时、重试及有效性。将数据库、API、核心逻辑、两轮审核、上传版本和阻塞原因写入追踪。更新评估报告的技术方案覆盖和需求到设计的可追溯性；数据不足时明确标记。

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
|------|------|---------|
| 知识库 | Gap 分析定稿 | `knowledge_get_doc` 读取 |
| 本地草稿 | Gap 分析（如需参考） | `workflow/{REQ-ID}-gap-analysis.md` |
| 项目 Harness | 架构/编码规范 | `.claude/project-info/04-architecture.md`、`05-coding-conventions.md` |
| 项目代码 | 核心模块现状 | 按需抽样阅读 |

### 本阶段产出（写入文件）

| 产出物 | 路径 | 用途 |
|--------|------|------|
| 技术文档（首次） | `workflow/{REQ-ID}-tech-doc.md` | 第一轮审核后上传（API 设计 + 数据库变更），供前端并行开工 |
| 技术文档（定稿） | `workflow/{REQ-ID}-tech-doc.md`（更新） | 第二轮审核后上传（完整技术文档），进入 Step 3 |

### 传递给下一阶段的关键信息

```
• REQ-ID: {需求 ID}
• 技术方案摘要: {一句话概述}
• 数据库变更: {新增/修改的表}
• API 列表: {新增/修改的接口数量和主要接口}
• 核心模块: {涉及的核心业务模块}
• 关键技术决策: {架构选型、中间件选择等}
```

> 📌 **上下文清理**：完成本阶段后，可以清理 Gap 分析详细过程、技术文档每个章节的细节。
> 下一阶段只需要知道代码位置和模块清单，不需要保留代码细节。

---

## 目标

基于 Gap 分析结果，产出可执行的**后端技术方案文档**。该文档将作为编码阶段的唯一依据，并作为 Step 3 人工审核的对象，必须足够详细、可验证、可追溯。

---

## 输入

- **同源依据**：Step 1 确认的需求 ID（REQ-ID），贯穿整个工作流
- Gap 分析报告（Step 1 产出，本地草稿 `workflow/{REQ-ID}-gap-analysis.md`）
- 项目 Harness 模板（`.claude/project-info/01~05`）
- 核心代码抽样（用于确认现状与扩展点）

---

## 必含章节

技术文档必须包含以下章节，缺失任何一项都不可进入 Step 3：

| 章节 | 必须包含的内容 |
|------|---------------|
| 方案概述 | 一句话说明方案、核心架构图、关键技术选型理由 |
| 数据库变更 | DDL 语句、migration 文件、回滚 SQL、数据迁移方案 |
| API 设计 | 路径、方法、入参、出参、错误码、请求/响应示例 |
| 核心逻辑 | 关键业务流程的伪代码或时序图、复杂算法说明 |
| 依赖变更 | 新增 / 升级 / 移除的依赖及理由 |
| 非功能考量 | 性能、安全、监控、日志 |
| 上线步骤 | 上线顺序、依赖关系、验证方法 |
| 回滚方案 | 代码回滚 + 数据回滚 + 配置回滚 |

---

## ORM 强制规范

> ⚠️ **数据访问层强制要求**

与项目初始化阶段（`init-workflow/phase2-scan.md` Step 2.1）的规范保持一致：

- **禁止使用 `LambdaQueryWrapper`**: 新增代码中严禁使用 `LambdaQueryWrapper`、`QueryWrapper` 等 MyBatis-Plus 查询构造器，所有查询逻辑必须通过 XML 实现
- **禁止直接调用基类内置方法**: 新增代码不得直接调用 `BaseMapper` 的 `selectById`、`insert` 等 MP 内置方法，所有数据访问方法必须通过自定义 XML 方法实现
- **历史代码保持原样**: 项目已有的 MyBatis-Plus 代码不要求重构
- **新增代码统一使用 MyBatis + XML**:
  - Mapper 接口可继承项目自定义的 BaseMapper 基类（如 `com.fuly.common.dal.BaseMapper`），但不得直接调用其内置方法
  - 所有 SQL 必须写在 XML Mapper 文件中，禁止使用注解 SQL（除简单 `@Param` 外）
  - 复杂查询必须通过 XML 中的 `<select>`/`<insert>`/`<update>`/`<delete>` 标签实现
  - 动态 SQL 使用 `<if>`、`<choose>`、`<foreach>` 等原生标签
- **技术文档中的体现**: 数据访问设计章节必须给出 XML Mapper 示例，而非 MyBatis-Plus 查询构造器代码

**正确示例**:

```java
// ✅ Mapper 接口继承项目自定义的 BaseMapper 基类（允许）
@Mapper
public interface OrderMapper extends BaseMapper<OrderDO> {
    List<OrderDO> selectByUserId(@Param("userId") Long userId);
    int insertOrder(OrderDO order);
}
```

```xml
<!-- OrderMapper.xml -->
<mapper namespace="com.example.mapper.OrderMapper">
    <select id="selectByUserId" resultType="com.example.entity.OrderDO">
        SELECT id, user_id, amount, status, create_time
        FROM t_order
        WHERE user_id = #{userId}
        ORDER BY create_time DESC
    </select>

    <insert id="insertOrder" useGeneratedKeys="true" keyProperty="id">
        INSERT INTO t_order (user_id, amount, status)
        VALUES (#{userId}, #{amount}, #{status})
    </insert>
</mapper>
```

**错误示例（严禁）**:

```java
// ❌ 禁止使用 LambdaQueryWrapper
List<OrderDO> list = orderMapper.selectList(
    new LambdaQueryWrapper<OrderDO>().eq(OrderDO::getUserId, userId)
);

// ❌ 禁止直接调用 BaseMapper 内置方法
OrderDO order = orderMapper.selectById(1L);
orderMapper.insert(newOrder);
```

---

## 执行步骤

### Step 2.1: 设计数据库变更

针对每个数据模型 Gap：

1. **表结构设计**: 字段、类型、约束、索引
2. **命名规范**: 沿用项目既有命名风格（从 Harness 模板 04 获取）
3. **Migration 文件**: 编写可执行 + 可回滚的 migration
4. **数据迁移**: 如需历史数据转换，给出刷数 SQL
5. **影响评估**: 对现有查询、索引、容量的影响

### Step 2.2: 设计 API

针对每个 API Gap：

1. **URL 与 HTTP 方法**: 遵循 RESTful 规范
2. **入参定义**: 路径参数、查询参数、请求体
3. **出参定义**: 统一响应封装、分页封装
4. **错误码**: 业务错误码定义（沿用项目规范）
5. **示例**: 完整的请求 / 响应 JSON
6. **鉴权**: 接口所需权限

### Step 2.3: 输出技术文档（初稿）

按 `../templates/tech-doc-back-end.md` 模板整理输出。

> 📌 **第一轮审核前的文档状态**：此时只需完整填写「第 2 章 数据库变更」和「第 3 章 API 设计」。后端实现相关章节（核心逻辑、依赖变更、非功能方案、上线步骤）可标注 `{待补充}`，留待第一轮审核通过后再填写。

### Step 2.4: 第一轮审核（API 设计）+ 首次上传

> 🛑 **强制卡点**：API 设计章节完成后，必须先完成第一轮审核并上传，才能继续后端实现设计。
>
>  **为什么分两轮审核**：前端工程师依赖 API 设计进行交互开发。第一轮审核通过并上传后，前端工程师可立即读取 API 文档并行开工，无需等待后端实现设计全部完成。

> ⚠️ **核心原则**："所有 {待确认} 项已回答" **≠** "用户已审核通过"。即使用户已回答了所有待确认项，也**必须**单独请求审核确认。**不得**自行推断审核结论。

**审核范围**：仅「第 2 章 数据库变更」和「第 3 章 API 设计」

1. 向用户展示 API 设计章节和数据库变更章节
2. **显式询问**（使用以下话术）：

   ```
   API 设计已完成，请审核以下内容：
     • 数据库变更（表结构、migration、回滚 SQL）
     • API 清单（路径、入参、出参、错误码、示例）

   审核通过后我将上传知识库，前端工程师可并行开工。
     1. 通过 — 确认无误，我将上传知识库并继续后端实现设计
     2. 需要修改 — 请说明需要调整的内容
   ```

3. **等待用户明确回复**
4. 用户回复"通过" → 标记第一轮审核通过，执行 Step 2.5 上传
5. 用户提出修改 → 修改后重新展示，回到步骤 2 再次请求审核

### Step 2.5: 上传知识库（API 设计）

> 前置条件：Step 2.4 第一轮审核已通过，用户已明确确认"通过"。

#### 强制命名规范

> ⚠️ **知识库上传文件名必须严格遵守以下格式，不得自定义命名。**

| 字段 | 格式 | 说明 |
|------|------|------|
| REQ-ID | 纯数字 | 去掉 `REQ-` 前缀，如 `3908` |
| doc_type | `tech-doc-back-end` | 固定值，含角色后缀 |
| server_name | 从 `.claude/project-info/02-tech-stack.md` 获取 | 如 `ims-server` |
| version | `v{主版本}.{次版本}` | 按版本升级规则确定（首次上传为 `v1.0`） |

**文件名格式**：`{REQ-ID}_tech-doc-back-end_{server_name}_{version}.md`

**正确示例**：
- ✅ `3908_tech-doc-back-end_ims-server_v1.0.md`
- ✅ `3908_tech-doc-back-end_mes-production-sewing_v1.0.md`

**错误示例**：
- ❌ `3868_tech-doc_技术方案_v1.0.md`（缺少角色和服务名，多了中文描述）
- ❌ `3908_tech-doc-back-end_v1.0.md`（缺少 `server_name`）

> 命名规范详见 [KNOWLEDGE.md §3 文件命名规范](../../KNOWLEDGE.md#3-文件命名规范)。

#### 上传执行

调用知识库 MCP 上传技术文档（第一轮，仅含数据库变更和 API 设计）：

```
调用工具：knowledge_write_doc(
  requirement_id={REQ-ID},
  iteration={iteration},
  doc_type=tech-doc,
  role=back-end,
  server_name={server-name},
  version={version},
  content={技术文档内容（第2章+第3章，其余标注{待补充}）},
  input_docs={上游文档路径和版本，含 Gap 分析定稿}
)
```

`knowledge_write_doc` 将自动生成以下知识库路径：

```text
features/{iteration}/{REQ-ID}/{REQ-ID}_tech-doc-back-end_{server_name}_{version}.md
```

实际路径以 `knowledge_write_doc` 返回结果为准，并必须记录到技术文档的「第一轮上传记录」章节。

> ✅ **首次上传成功后**：前端工程师可读取此文档开始前端技术文档设计。后端继续完成后端实现设计。

> 📌 **上传失败处理**：如 `knowledge_write_doc` 连续失败 2 次，**停止重试，明确提示用户上传失败**，附上错误信息，由用户决定是否继续后续步骤。

### Step 2.6: 设计核心逻辑

首次上传已完成，前端可并行开工。后端继续完成剩余章节设计。

针对复杂功能 Gap：

1. **时序图**: 多服务 / 多模块交互用时序图表达
2. **流程图**: 复杂业务逻辑用流程图表达
3. **状态机**: 涉及状态流转的实体给出状态机设计
4. **异常处理**: 失败场景与回滚策略
5. **并发考虑**: 是否需要分布式锁、幂等性设计

### Step 2.7: 评估依赖变更

1. **新增依赖**: 列出 groupId、artifactId、version、用途、替代方案评估
2. **升级依赖**: 列出当前版本 → 目标版本、兼容性风险
3. **遵循原则**: 不引入非必要依赖，每个新增依赖必须说明理由

### Step 2.8: 设计非功能方案

1. **性能**: 缓存策略、批处理、异步化
2. **安全**: 敏感数据脱敏、权限校验、SQL 注入防护
3. **监控**: 关键指标、告警规则、日志规范

### Step 2.9: 规划上线步骤

1. **上线顺序**: 数据库先行 → 配置变更 → 代码发布
2. **依赖关系**: 哪些服务需要协同发布
3. **验证方法**: 上线后如何确认功能正常
4. **回滚方案**: 代码 + 数据库 + 配置各自如何回滚

### Step 2.10: 更新技术文档（完整版）

将后端实现设计内容（核心逻辑、依赖变更、非功能方案、上线步骤）补充到文档中，关闭所有 `{待补充}` 标记。按 `../templates/tech-doc-back-end.md` 模板确认所有章节完整。

### Step 2.11: 第二轮审核（完整技术文档）

> 🛑 **强制卡点**：技术文档全部章节完成后，**必须**执行以下步骤，不得跳过。

> ⚠️ **核心原则**：同上，不得自行推断审核结论。

**审核范围**：「第 5 章 核心逻辑」「第 6 章 依赖变更」「第 7 章 非功能考量」「第 8 章 上线步骤」「第 9 章 回滚方案」

1. 更新本地草稿，关闭所有已确认的待确认项
2. 向用户展示后端实现设计章节摘要（核心逻辑、依赖变更、非功能方案、上线步骤、回滚方案）
3. **显式询问**（使用以下话术）：

   ```
   后端实现设计已完成，请审核：
     1. 通过 — 确认无误，我将上传知识库定稿并进入 Step 3
     2. 需要修改 — 请说明需要调整的内容
   ```

4. **等待用户明确回复**
5. 用户回复"通过" → 标记第二轮审核通过，执行 Step 2.12 定稿上传
6. 用户提出修改 → 修改后重新展示，回到步骤 3 再次请求审核

### Step 2.12: 上传知识库（完整文档）

> 前置条件：Step 2.11 第二轮审核已通过，用户已明确确认"通过"。
>
> ⚠️ 遵循**单一版本原则**：本次上传会删除前一轮的同类型文件，知识库中仅保留此最新版本。

调用知识库 MCP 上传完整技术文档：

```
调用工具：knowledge_write_doc(
  requirement_id={REQ-ID},
  iteration={iteration},
  doc_type=tech-doc,
  role=back-end,
  server_name={server-name},
  version={version},
  content={完整技术文档内容},
  input_docs={上游文档路径和版本，含 Gap 分析定稿}
)
```

生成的知识库路径：

```text
features/{iteration}/{REQ-ID}/{REQ-ID}_tech-doc-back-end_{server_name}_{version}.md
```

实际路径以 `knowledge_write_doc` 返回结果为准，并必须记录到技术文档的「第二轮上传记录」章节。

> 🛑 **强制门禁**：技术文档**必须两轮审核均通过并成功上传知识库定稿后**，才能进入 Step 3。定稿是进入下一步的必要条件，不可跳过。上传失败时不得声称已定稿。
>
> 遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)和[产出物通用审核原则](../../KNOWLEDGE.md#51-产出物通用审核原则)。

---

## 产出物

### 后端技术方案文档

**输出路径**: `<project>/workflow/{REQ-ID}-tech-doc.md`

**上传知识库**：本产出物需分两次上传到知识库，遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)和[产出物通用审核原则](../../KNOWLEDGE.md#51-产出物通用审核原则）。

| 轮次 | 审核范围 | 版本 | 目的 |
|------|---------|------|------|
| 第一轮 | 数据库变更 + API 设计 | 按版本规则递增（首次 `v1.0`） | 供前端工程师并行开工 |
| 第二轮 | 后端实现设计（核心逻辑、依赖、非功能、上线） | 在上一版本基础上递增 | 完整定稿，进入 Step 3 |

> ⚠️ **重要**：必须两轮审核均通过并上传知识库定稿后，才能进入 Step 3。定稿是进入下一步的必要条件。

使用模板: [../templates/tech-doc-back-end.md](../templates/tech-doc-back-end.md)

---

## 完成标志

- [ ] 所有必含章节已完整填写
- [ ] 每个 Gap 都有对应的设计方案
- [ ] 数据库变更包含可回滚的 migration
- [ ] 每个 API 都有完整的请求 / 响应示例
- [ ] 数据访问设计符合 MyBatis + XML 强制规范
- [ ] 上线步骤与回滚方案已明确
- [ ] 文档已自检无矛盾点
- [ ] **已执行 Step 2.4 第一轮审核**（API 设计），用户已明确确认"通过"（非自行推断）
- [ ] **技术文档首次上传已完成**（API 设计部分，Step 2.5 执行完成）
- [ ] **已执行 Step 2.11 第二轮审核**（完整技术文档），用户已明确确认"通过"（非自行推断）
- [ ] **审核记录已填写**（两轮审核均记录审核轮次、用户反馈、修改内容、最终结论）
- [ ] **技术文档定稿已上传知识库**（完整文档，Step 2.12 执行完成，知识库中仅保留此最新版本）
- [ ] **两轮上传成功后才能进入 Step 3**（定稿是进入下一步的必要条件，不可跳过）

---

## 注意事项

1. **文档是契约**: 技术文档一旦通过两轮审核并上传定稿，即成为编码阶段的唯一依据
2. **避免口头约定**: 所有决策必须写入文档，口头约定的内容不产生效力
3. **复用优先**: 优先复用项目已有的组件、工具类、设计模式
4. **保守设计**: 不确定的地方标注 `{待确认}`，在 Step 3 中重点讨论
5. **图文并茂**: 复杂逻辑用图表达，避免大段纯文字

---

→ **技术文档已定稿** → 进入 [Step 3: 任务拆解](step3-task-breakdown.md)
