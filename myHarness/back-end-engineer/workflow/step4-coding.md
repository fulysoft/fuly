# Step 4: 编码实现

> 返回主控: [CLAUDE.md](../../CLAUDE.md)
> 前置: [Step 3](step3-task-breakdown.md) 完成（任务列表已确认）

---

## 执行追踪与评估

继续更新 `workflow/{REQ-ID}-execution-trace.md` 和 `workflow/{REQ-ID}-evaluation.md`。记录按需读取的设计、任务、规范和代码上下文，以及 Skill、构建、脚本和工具调用的脱敏摘要、耗时、重试和有效性。

记录完成/阻塞任务、变更模块和文件、关键代码位置、commit、编译/运行结果和设计偏差；更新评估报告中“任务 -> 代码”的覆盖与可追溯性。偏离技术文档时必须记录决策依据和回写要求。

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
|------|------|---------|
| 知识库 | 技术文档定稿（设计依据） | `knowledge_get_doc` 按需读取 |
| 本地草稿 | 任务列表（执行顺序） | `workflow/{REQ-ID}-task-breakdown.md` |
| 项目 Harness | 架构/编码规范 | `.claude/project-info/04-architecture.md`、`05-coding-conventions.md` |
| 项目代码 | 现有代码库 | 按需读取 |

### 本阶段产出（写入代码库）

| 产出物 | 位置 | 用途 |
|--------|------|------|
| 业务代码 | `src/main/java/...` | Step 5 测试对象 |
| 数据库 migration | `src/main/resources/db/migration/` | 数据库变更 |
| commit 历史 | Git | Step 7 MR 依据 |

### 传递给下一阶段的关键信息

```
• REQ-ID: {需求 ID}
• 完成模块: {列出已实现的模块/类}
• 代码位置: {关键类的路径}
• commit 列表: {列出相关 commits}
• 已知限制: {如有}
```

> 📌 **上下文清理**：完成本阶段后，可以清理每个文件的具体代码内容、编译调试过程。
> 下一阶段只需要知道代码位置和模块清单，不需要保留代码细节。

---

## 目标

按已审核的技术文档和任务列表进行编码实现。技术文档提供设计依据，任务列表提供执行顺序和粒度划分。本阶段不接受未记录在文档中的"口头约定"或"临时想法"。

### 会话管理策略

- **一会话一任务**：每个任务（task-breakdown 中的一个条目）使用独立会话完成
- 新会话开头只需读取：
  1. 本 step 文件（step4）
  2. `workflow/{REQ-ID}-task-breakdown.md` 中对应任务块
  3. 技术文档中对应章节（按需）
- **不需要**重读 Step 1-3 的完整产出
- 任务完成后，按"上下文交接 → 传递给下一阶段的关键信息"格式输出摘要，供下一个任务会话使用

> ⚠️ **禁止编写单元测试**：本阶段仅关注业务代码实现，**严禁**编写任何单元测试代码（包括 `src/test/` 目录下的所有文件）。单元测试统一在 [Step 5: 单元测试](step5-unit-test.md) 中完成，禁止与业务代码混编。

---

## 输入

- **技术文档定稿**（Step 2 产出，已上传知识库）：`features/{iteration}/{REQ-ID}/{REQ-ID}_tech-doc-back-end_{server-name}_{version}.md`
- **任务列表**（Step 3 产出，本地草稿）：`workflow/{REQ-ID}-task-breakdown.md`
- 项目 Harness 模板（`.claude/project-info/04-architecture.md` 和 `05-coding-conventions.md`）
- 当前项目代码库

---

## 编码规范

### 通用规范

1. **遵循项目既有规范**: 以 Harness 模板 04（架构）和 05（编码约定）为准
2. **命名一致**: 沿用项目既有的类名、方法名、变量名风格
3. **强制注释**: 所有代码必须严格编写注释，包括但不限于：
   - **类注释**: 说明类的职责、用途、使用场景
   - **方法注释**: 说明方法的作用、参数含义、返回值、可能抛出的异常
   - **逻辑注释**: 每个关键步骤（if/for/while/业务分支）必须有注释说明意图
   - **字段注释**: Entity / DTO / VO 中每个字段必须有注释说明含义和约束
   - **魔法值注释**: 所有常量、枚举值必须注释说明用途
4. **错误处理**: 覆盖所有边界情况，返回统一格式的错误响应
5. **敏感信息**: 严禁硬编码，一律走环境变量或配置中心
6. **对象转换**: DO → VO/DTO 转换一律使用 MapStruct，禁止手工逐字段 set/get

### ORM 强制规范（再次强调）

> ⚠️ 与 `init-workflow/phase2-scan.md` Step 2.1 和 `step2-tech-doc.md` 保持一致

| 要求 | 说明 |
|------|------|
| ✅ 必须使用 | 原生 MyBatis + XML Mapper 文件 |
| ✅ 允许并鼓励继承基类 | 实体类继承 `com.fuly.common.dal` 中的基类（如 `BaseEntity`、`SoftDeleteEntity`），这是历史约定，**必须继承** |
| ✅ Mapper 可继承项目基类 | Mapper 可继承项目自定义的 `BaseMapper`（如 `com.fuly.common.dal.BaseMapper`），但禁止直接调用其内置方法 |
| ✅ 真实路径走 XML | 所有数据库访问的真实查询逻辑**必须**写在 MyBatis XML 文件中，Mapper 接口只声明方法签名 |
| ❌ 严禁使用 | `LambdaQueryWrapper`、`QueryWrapper`、`@TableName`、`@TableField` 等 MP 查询/注解特性 |
| ❌ 严禁直接调用 | `BaseMapper` 自带的 `selectById`、`insert`、`updateById` 等 MP 内置方法（必须通过自定义 XML 方法） |
| 📌 XML 优先 | 所有 SQL 写在 XML 中，禁止注解 SQL（除 `@Param` 外） |
| 📌 动态 SQL | 使用 `<if>`、`<choose>`、`<foreach>` 等原生标签 |

**正确示例**：

```java
// ✅ 实体继承基类（允许）
public class OrderDO extends SoftDeleteEntity {
    private Long userId;
    private BigDecimal amount;
    // ...
}

// ✅ Mapper 只声明方法签名，SQL 实现在 XML 中
@Mapper
public interface OrderMapper {
    List<OrderDO> selectByUserId(@Param("userId") Long userId);
    int insert(OrderDO order);
}
```

```xml
<!-- ✅ XML 中实现真实查询逻辑 -->
<mapper namespace="com.example.mapper.OrderMapper">
    <select id="selectByUserId" resultType="com.example.dal.OrderDO">
        SELECT id, user_id, amount, status
        FROM t_order
        WHERE user_id = #{userId} AND deleted = 0
        ORDER BY create_time DESC
    </select>
</mapper>
```

**错误示例**：

```java
// ❌ 严禁使用 LambdaQueryWrapper
List<OrderDO> list = orderMapper.selectList(
    new LambdaQueryWrapper<OrderDO>()
        .eq(OrderDO::getUserId, userId)
        .eq(OrderDO::getDeleted, 0)
);

// ❌ 严禁直接调用 BaseMapper 内置方法
OrderDO order = orderMapper.selectById(1L);
orderMapper.insert(newOrder);
```

### 数据库变更规范

1. **可回滚**: 每个 migration 必须附带回滚 SQL
2. **向前兼容**: 新增字段必须允许为空或有默认值，避免发布时影响老代码
3. **分步执行**: 大表变更分批执行，避免锁表
4. **索引谨慎**: 新增索引评估写入性能影响

### 增量提交策略

按功能点拆分 commit，每个 commit 应该是：

- **可独立编译**: 不会破坏构建
- **可独立理解**: 看 commit message 就能明白改动
- **可独立回滚**: 出问题可以单独回退

建议提交顺序：

1. 数据库 migration 文件
2. 配置文件变更
3. Entity / DO / DTO / VO 定义
4. Mapper 接口 + XML
5. Service 层实现
6. Controller 层实现
7. 工具类 / 通用组件

### 合并策略

- 功能分支合入迭代工作分支（work）时，使用 `git merge --squash` 或 `git rebase`，避免产生多余 merge commit
- 联调分支（如 `fj_test`）的合并可保留 merge commit，但个人研发分支合 work 前必须压缩

### Git Commit 流程

**每完成一个任务就 commit**（对应 `task-breakdown-back-end.md` 中的任务拆解）：

| 任务类型 | Commit 时机 | Commit Message 格式 |
|---------|------------|-------------------|
| 数据库变更 | 完成 DDL/DML 后 | `feat(db): add xxx table` |
| Model/DTO | 完成实体类定义后 | `feat(model): add xxx entity` |
| Mapper/DAO | 完成数据访问层后 | `feat(mapper): add xxx mapper` |
| Service | 完成业务逻辑后 | `feat(service): implement xxx logic` |
| Controller | 完成接口层后 | `feat(api): add xxx endpoint` |

**提交步骤**：

```bash
# 1. 暂存更改
git add .

# 2. 提交（使用规范的 commit message）
git commit -m "feat(module): description"

# 3. 推送到远端（建议每个任务完成后推送）
git push origin {研发分支名}
```

**注意事项**：
- 每个 commit 必须可独立编译、可独立理解、可独立回滚
- 不要积累多个任务的更改后才 commit
- 在 MR 前确保所有更改已 push 到远端
- Commit message 遵循 `03-git-workflow.md` 中的规范

---

## 执行步骤

### Step 4.1: 准备工作环境

1. 校验并准备迭代工作分支（分支策略见 `.claude/project-info/03-git-workflow.md`）

   > 📌 **分支层级**：根据 `03-git-workflow.md` 中的"分支层级结构"章节：
   > - `{base_branch}` — 最源头的基础分支（每个项目不同）
   > - `feature/{iteration}/work` — 迭代工作分支（从基础分支创建）
   > - `feature/{iteration}/{req-id}-{user}-{desc}` — 研发分支（从迭代工作分支创建）

   ```bash
   # 1. 拉取最新远端状态
   git fetch origin

   # 2. 校验迭代工作分支是否存在（本地或远端）
   #    不存在 → 从最源头基础分支 checkout 并推送到远端
   if ! git rev-parse --verify {integration_branch} >/dev/null 2>&1 && \
      ! git rev-parse --verify origin/{integration_branch} >/dev/null 2>&1; then
     echo "迭代工作分支不存在，从 {base_branch} 创建..."
     git checkout -b {integration_branch} origin/{base_branch}
     git push -u origin {integration_branch}
   else
     git checkout {integration_branch}
     git pull origin {integration_branch}
   fi

   # 3. 从迭代工作分支创建个人研发分支
   git checkout -b feature/{iteration}/{req-id}-{user}-{desc}
   ```

   > ⚠️ **强制门禁**：迭代工作分支不存在时，**必须**从 `{base_branch}` 创建并 `git push -u origin` 推送到远端，不得跳过推送步骤。

2. 确认本地构建通过：`mvn clean compile` 或对应命令
3. 确认测试环境可用：数据库、中间件已启动
4. 同步 Harness 模板到当前分支

### Step 4.2: 数据库变更

1. 编写 migration 文件（DDL）
2. 编写回滚 SQL
3. 本地执行 migration，验证成功
4. 如有数据迁移需求，编写刷数脚本
5. 提交 commit: `feat(db): add xxx table`

### Step 4.3: 基础对象定义

1. 定义 Entity / DO（数据库映射）
2. 定义 DTO（传输对象）
3. 定义 VO（视图对象，如需）
4. 定义枚举 / 常量
5. 提交 commit: `feat(model): add xxx entity and dto`

### Step 4.4: 数据访问层

1. 编写 Mapper 接口
2. 编写 XML Mapper 文件
3. 验证 SQL 正确性（可本地执行）
4. 提交 commit: `feat(mapper): add xxx mapper`

### Step 4.5: 业务逻辑层

1. 编写 Service 接口
2. 编写 Service 实现
3. 实现核心业务逻辑
4. 实现异常处理、事务管理
5. 提交 commit: `feat(service): implement xxx logic`

### Step 4.6: 接口层

1. 编写 Controller
2. 实现参数校验（`@Valid` 等）
3. 实现统一响应封装
4. 补充 Swagger 注解（如项目使用）
5. 提交 commit: `feat(api): add xxx endpoint`

### Step 4.7: 自测验证

1. 本地启动服务
2. 使用 Postman / curl 测试所有新增 API
3. 验证正常路径 + 异常路径
4. 验证数据库数据正确性
5. 验证日志输出符合预期

---

## 产出物

- 可编译、可运行的代码
- 本地自测通过的验证结果
- 一组按功能点拆分的 commit

---

## 完成标志

- [ ] 所有 Gap 分析中识别的 P0/P1 项均已实现
- [ ] 代码符合 Harness 模板 04/05 的规范
- [ ] 数据访问全部使用 MyBatis + XML，无 `LambdaQueryWrapper` 使用、无直接调用基类内置方法
- [ ] 数据库 migration 可执行、可回滚
- [ ] 本地自测通过（正常路径 + 异常路径）
- [ ] 无硬编码敏感信息
- [ ] commit 按功能点拆分，message 规范
- [ ] **未编写任何单元测试代码**（`src/test/` 目录下无新增或修改）

---

## 异常处理

### 实现中发现技术方案有问题

**处理**:
1. 评估问题严重程度
2. 小调整：直接修订技术文档，记录变更理由
3. 大调整：回退到 Step 2/3，重新走技术方案和审核

### 依赖冲突或环境缺失

**处理**:
1. 记录具体问题
2. 与运维 / 架构师沟通解决
3. 阻塞期间可先进行不依赖该环境的编码

### 工作量超预期

**处理**:
1. 重新评估剩余工作量
2. 与产品经理沟通是否可分期上线
3. 砍掉 P2/P3 项，保住 P0/P1

---

→ **编码完成，自测通过** → 进入 [Step 5: 单元测试](step5-unit-test.md)
