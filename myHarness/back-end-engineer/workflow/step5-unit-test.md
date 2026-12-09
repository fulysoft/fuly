# Step 5: 单元测试

> 返回主控: [CLAUDE.md](../../CLAUDE.md)
> 前置: [Step 4](step4-coding.md) 已完成（代码已可编译运行）

---

## 执行追踪与评估

继续更新 `workflow/{REQ-ID}-execution-trace.md` 和 `workflow/{REQ-ID}-evaluation.md`。记录测试目标、代码、规范和测试数据的有效上下文，以及 Skill、测试命令和工具调用的耗时、脱敏参数、结果、失败和重试。

记录新增测试、通过/失败数、覆盖率、未覆盖风险和人工兜底；更新评估报告中“需求/任务 -> 测试”的覆盖、可测试性、可靠性和成本数据。

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
|------|------|---------|
| 项目代码 | 待测试的业务代码 | 按需读取 Step 4 产出的代码 |
| 项目 Harness | 编码规范 | `.claude/project-info/05-coding-conventions.md` |

### 本阶段产出（写入代码库）

| 产出物 | 位置 | 用途 |
|--------|------|------|
| 测试代码 | `src/test/java/...` | Step 6 Review 对象 |
| 覆盖率报告 | `target/site/jacoco/` | 验收依据 |
| commit 历史 | Git | Step 7 MR 依据 |

### 传递给下一阶段的关键信息

```
• REQ-ID: {需求 ID}
• 测试类: {列出测试类}
• 覆盖率: {行/分支/方法覆盖率}
• 测试场景数: {总计}
• commit 列表: {列出相关 commits}
```

> 📌 **上下文清理**：完成本阶段后，可以清理每个测试方法的详细代码、运行日志。
> 下一阶段只需要知道测试类清单和覆盖率结果。

---

## 目标

为新增 / 修改的核心逻辑编写单元测试，**覆盖率达到 100%**，确保代码行为完全符合预期。单元测试应当与编码交替进行，最迟在 Code Review 之前完成。

---

## 测试框架

使用 **Mockito + JUnit 4**，依赖包：

```java
import org.junit.Test;
import org.junit.runner.RunWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnitRunner;

import static org.junit.Assert.*;
import static org.mockito.Mockito.*;
```

### 核心注解

| 注解 | 用途 | 位置 |
|------|------|------|
| `@RunWith(MockitoJUnitRunner.class)` | 测试类级别，启用 Mockito 自动注入 | 类声明上方 |
| `@InjectMocks` | 自动创建被测对象，并将 `@Mock` 对象注入 | 被测类字段 |
| `@Mock` | 创建 Mock 对象，替代真实依赖 | 依赖字段 |
| `@Test` | 标记测试方法 | 方法声明上方 |

---

## 测试范围

| 层次 | 是否必测 | 说明 |
|------|---------|------|
| Service 层核心方法 | ✅ 必测 | 业务逻辑集中地，投入产出比最高 |
| 复杂业务逻辑 | ✅ 必测 | 状态机、算法、规则引擎等 |
| 工具类 | ✅ 必测 | 通用组件，被多处依赖 |
| Controller 层 | ✅ 必测 | Mock Service 层，验证参数校验、响应封装、异常处理 |
| Mapper / DAO 层 | ✅ 必测 | Mock 数据库返回，验证 SQL 映射、动态条件、分页逻辑 |
| 第三方调用 | 不测 | 用 Mock 替代 |

---

## 测试规范

### 覆盖率要求

| 指标 | 要求 |
|------|------|
| 行覆盖率 | **100%** |
| 分支覆盖率 | **100%** |
| 方法覆盖率 | **100%** |

> 必须通过自行构造 Mock 数据覆盖所有代码路径，包括正常路径、异常路径、边界值。

### 命名规范

```
方法名格式: should_预期行为_when_条件()

示例:
- should_returnOrder_when_orderExists()
- should_throwException_when_amountIsNegative()
- should_createInvoice_when_orderPaid()
```

### 测试结构（Arrange-Act-Assert）

每个测试方法必须包含**详细注释**，说明场景、预期行为和关键数据：

```java
@RunWith(MockitoJUnitRunner.class)
public class PricingServiceTest {

    @InjectMocks
    private PricingService pricingService;

    @Mock
    private UserService userService;

    @Mock
    private OrderMapper orderMapper;

    /**
     * 场景：VIP 用户计算订单折扣
     * 预期：折扣金额为原价的 90%
     * 关键数据：VIP 用户 + 100 元订单 → 折扣后 90 元
     */
    @Test
    public void should_return90_when_vipUserWith100Order() {
        // Arrange - 准备测试数据
        // VIP 用户，享受 9 折优惠
        User user = new User(UserLevel.VIP);

        // 订单金额 100 元
        Order order = Order.builder().amount(new BigDecimal("100")).build();

        // Mock: userService.getById 返回 VIP 用户
        when(userService.getById(1L)).thenReturn(user);

        // Act - 执行被测方法
        BigDecimal discount = pricingService.calculateDiscount(order, user);

        // Assert - 验证折扣计算结果
        // VIP 用户 100 元订单，折扣后应为 90.00 元
        assertEquals(new BigDecimal("90.00"), discount);

        // 验证 userService.getById 被调用了一次
        verify(userService, times(1)).getById(1L);
    }

    /**
     * 场景：订单金额为负数
     * 预期：抛出 IllegalArgumentException
     * 关键数据：amount = -1 → 非法参数异常
     */
    @Test(expected = IllegalArgumentException.class)
    public void should_throwException_when_amountIsNegative() {
        // Arrange
        Order order = Order.builder().amount(new BigDecimal("-1")).build();
        User user = new User(UserLevel.NORMAL);

        // Act - 金额为负数时应抛出异常
        pricingService.calculateDiscount(order, user);
    }

    /**
     * 场景：用户为 null
     * 预期：抛出 NullPointerException，并包含明确错误信息
     * 关键数据：user = null → 空指针异常
     */
    @Test
    public void should_throwNPE_when_userIsNull() {
        // Arrange
        Order order = Order.builder().amount(new BigDecimal("100")).build();

        // Act & Assert
        try {
            pricingService.calculateDiscount(order, null);
            fail("应该抛出 NullPointerException");
        } catch (NullPointerException e) {
            // 验证异常信息包含 user 关键字，便于排查
            assertTrue(e.getMessage().contains("user"));
        }
    }
}
```

### 注释规范

每个测试方法**必须**在方法签名上方包含 Javadoc 注释，格式：

```java
/**
 * 场景：{用一句话描述测试场景}
 * 预期：{描述预期的行为或结果}
 * 关键数据：{列出关键的输入数据和对应的输出}
 */
```

方法内部按 Arrange-Act-Assert 分段，每段**必须**有注释说明：

```java
// Arrange - {说明这一步在准备什么数据，为什么要这样准备}
// Act - {说明这一步在测试什么行为}
// Assert - {说明这一步在验证什么，预期值是怎么来的}
```

### Mock 策略

| 依赖类型 | Mock 方式 |
|---------|----------|
| 其他 Service | `@Mock` + `when(...).thenReturn(...)` |
| Mapper / DAO | `@Mock`（返回预设数据） |
| 外部 API | `@Mock`（返回预设响应） |
| 工具类 | 尽量不 Mock，使用真实实现 |
| 缓存 | 视情况，复杂缓存可 Mock |

### 边界场景覆盖

每个核心方法**必须**覆盖以下场景：

- [ ] 正常路径（happy path）
- [ ] 空值 / null 处理
- [ ] 边界值（0、-1、最大值、空字符串、空集合）
- [ ] 异常路径（参数非法、依赖返回 null、依赖抛异常）
- [ ] 并发场景（如适用）

---

## 执行步骤

### Step 5.1: 规划测试用例

基于技术文档和实现代码，列出测试用例清单：

```markdown
## 测试用例清单

### OrderService

| # | 方法 | 场景 | 预期结果 | 优先级 |
|---|------|------|---------|--------|
| 1 | createOrder | 正常下单 | 订单创建成功 | P0 |
| 2 | createOrder | 库存不足 | 抛出 InsufficientStockException | P0 |
| 3 | createOrder | 用户不存在 | 抛出 UserNotFoundException | P1 |
| 4 | calculateTotal | VIP 折扣 | 折扣金额正确 | P1 |
```

### Step 5.2: 编写测试代码

按清单逐个编写测试用例：

1. 建立测试类（与被测类同名 + `Test` 后缀）
2. 使用 `@RunWith(MockitoJUnitRunner.class)` 初始化
3. 被测类字段使用 `@InjectMocks`，依赖字段使用 `@Mock`
4. 每个测试方法按 Arrange-Act-Assert 结构编写
5. 每个测试方法上方必须有 Javadoc 注释（场景、预期、关键数据）
6. 每个测试方法内部必须有分段注释（Arrange / Act / Assert）
7. 自行构造 Mock 数据，覆盖所有代码路径以达到 100% 覆盖率

### Step 5.3: 确认 Maven Settings

在执行任何 Maven 命令之前，必须先确定 Maven 的 `settings.xml` 配置文件路径。

**获取优先级**：

1. **优先从 IntelliJ IDEA 中获取**：
   - 尝试读取 IDEA 的 Maven 配置，确定 `settings.xml` 的位置
   - IDEA 常见路径：
     - Windows: `C:\Users\{用户名}\.m2\settings.xml`（IDEA 默认）
     - IDEA 安装目录: `{IDEA安装路径}\plugins\maven\lib\maven3\conf\settings.xml`
     - 项目级: `{项目根目录}\.mvn\maven.config`（可能包含 `-s` 参数）
   - 可通过以下方式定位：
     ```bash
     # 检查用户目录下的 .m2/settings.xml（IDEA 默认使用此路径）
     ls ~/.m2/settings.xml 2>/dev/null

     # 检查 IDEA 的工作空间配置（查找 Maven home 和 settings 路径）
     # IDEA 项目配置通常在 .idea/workspace.xml 中
     cat .idea/workspace.xml 2>/dev/null | grep -i "maven" -A 5

     # 检查项目中是否有 .mvn/maven.config
     cat .mvn/maven.config 2>/dev/null
     ```

2. **如果无法获取，请用户提供**：
   - 向用户确认：「未找到 Maven settings.xml 配置文件，请提供 settings.xml 的路径，或确认是否使用默认配置（`~/.m2/settings.xml`）。」
   - 用户提供路径后，所有后续 Maven 命令均使用 `-s {settings.xml路径}` 参数

> 📌 **为什么需要 settings.xml**：项目可能配置了私有仓库（如 Nexus、阿里云 Maven 镜像），需要 settings.xml 中的仓库地址和认证信息才能正常拉取依赖。

### Step 5.4: 运行测试

> ⚠️ 执行以下命令前，确保已完成 Step 5.3 中的 Maven Settings 配置。

```bash
# 运行所有测试（如 settings.xml 不在默认位置，需加 -s 参数）
mvn test -s {settings.xml路径}

# 运行单个测试类
mvn test -Dtest=OrderServiceTest -s {settings.xml路径}

# 生成覆盖率报告
mvn test jacoco:report -s {settings.xml路径}
```

### Step 5.5: 检查覆盖率

```bash
# 查看报告
open target/site/jacoco/index.html
```

| 指标 | 要求 |
|------|------|
| 行覆盖率 | **100%** |
| 分支覆盖率 | **100%** |
| 方法覆盖率 | **100%** |

未达标的部分：分析未覆盖的代码行 / 分支，补充对应场景的测试用例，直至覆盖率达标。

### Step 5.6: 提交测试代码

**每完成一个 Service/Module 的测试就 commit**：

```bash
# 完成 OrderService 测试后
git add src/test/.../OrderServiceTest.java
git commit -m "test(service): add unit tests for OrderService"

# 完成 InventoryService 测试后
git add src/test/.../InventoryServiceTest.java
git commit -m "test(service): add unit tests for InventoryService"

# 推送到远端
git push origin {研发分支名}
```

**Commit 规范**：
- 测试代码与业务代码分开 commit
- 每个测试类的 commit 应该包含完整的测试场景
- Commit message 格式：`test({module}): {description}`
- 在 MR 前确保所有测试代码已 push

---

## 产出物

- 完整的单元测试代码
- 测试用例清单
- 覆盖率报告（达标）

---

## 完成标志

- [ ] 所有 P0/P1 测试用例已编写
- [ ] 所有测试通过（`mvn test` 全绿）
- [ ] **行覆盖率 100%**（JaCoCo 报告验证）
- [ ] **分支覆盖率 100%**
- [ ] **方法覆盖率 100%**
- [ ] 每个测试方法有 Javadoc 注释（场景 / 预期 / 关键数据）
- [ ] 每个测试方法内有 Arrange-Act-Assert 分段注释
- [ ] 使用 `@RunWith(MockitoJUnitRunner.class)` + `@InjectMocks` + `@Mock`
- [ ] 测试代码已提交

---

## 注意事项

1. **测试也是代码**: 同样要遵循编码规范，保持简洁可读
2. **不要测试框架行为**: 不要写测试验证 Spring 是否能注入
3. **不要测试 getter/setter**: 浪费时间的无意义测试
4. **测试独立性**: 每个测试用例独立，不依赖执行顺序
5. **测试稳定性**: 不依赖时间、随机数、网络等易变因素
6. **失败即信号**: 测试失败时应能立即定位问题

---

→ **单测完成，覆盖率达标** → 进入 [Step 6: Code Review](step6-code-review.md)
