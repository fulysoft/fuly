# 04 - 测试架构规范

> 返回主入口: [CLAUDE.md](../CLAUDE.md)
> **编写测试前必读此文件**

---

## 测试分层

```
┌─────────────────────────────────────────┐
│  E2E 测试 (端到端)                       │
│  - 模拟用户操作                          │
│  - 覆盖核心业务流程                      │
│  - 运行较慢，数量较少                    │
├─────────────────────────────────────────┤
│  集成测试                                │
│  - 测试模块间交互                        │
│  - 涉及数据库/外部服务                   │
│  - 使用 TestContainers / Mock 服务器     │
├─────────────────────────────────────────┤
│  单元测试                                │
│  - 测试单个类/方法                       │
│  - 不依赖外部资源                        │
│  - 运行快速，数量最多                    │
└─────────────────────────────────────────┘
```

**测试金字塔比例建议**:
- 单元测试: 70%
- 集成测试: 20%
- E2E 测试: 10%

---

## 测试目录规范

### 目录结构

```
{project}/
├── src/
│   └── {module}/
│       ├── {Module}.java           # 源码
│       └── {Module}Test.java       # 单元测试（同目录或 test 目录）
├── test/                            # 测试根目录（如适用）
│   ├── unit/                        # 单元测试
│   ├── integration/                 # 集成测试
│   └── e2e/                         # E2E 测试
└── test-resources/                  # 测试资源
    ├── data/                        # 测试数据
    └── config/                      # 测试配置
```

### 目录规则

| 规则 | 说明 |
|------|------|
| 测试代码与源码对应 | `{Module}Test` 对应 `{Module}` |
| 按测试类型分目录 | unit/ integration/ e2e/ |
| 测试资源独立存放 | test-resources/ 或 test/resources/ |

---

## 命名规范

### 测试类/文件命名

| 类型 | 源码 | 测试 |
|------|------|------|
| Java | `UserService.java` | `UserServiceTest.java` |
| Java 集成 | `UserService.java` | `UserServiceIntegrationTest.java` |
| Node.js | `user.service.ts` | `user.service.test.ts` |
| Python | `user_service.py` | `test_user_service.py` |

### 测试方法命名

**格式**: `should_{预期行为}_when_{条件}`

| 示例 | 说明 |
|------|------|
| `should_return_user_when_id_exists` | 正常场景 |
| `should_throw_exception_when_id_null` | 异常场景 |
| `should_return_empty_when_not_found` | 边界场景 |

**或者使用中文描述**:

| 示例 | 说明 |
|------|------|
| `testGetUserSuccess` | 测试获取用户成功 |
| `testGetUserWithInvalidId` | 测试无效 ID |
| `testCreateUserDuplicate` | 测试创建重复用户 |

---

## 测试结构规范

### AAA 模式 (Arrange-Act-Assert)

```java
@Test
void should_return_user_when_id_exists() {
    // Arrange - 准备测试数据和环境
    Long userId = 1L;
    User expectedUser = new User(userId, "test");
    when(userRepository.findById(userId)).thenReturn(Optional.of(expectedUser));

    // Act - 执行被测方法
    User actualUser = userService.getUser(userId);

    // Assert - 验证结果
    assertThat(actualUser).isNotNull();
    assertThat(actualUser.getId()).isEqualTo(userId);
    assertThat(actualUser.getName()).isEqualTo("test");
}
```

### Given-When-Then 模式

```java
@Test
void should_return_user_when_id_exists() {
    // Given - 前置条件
    given(userRepository.findById(1L)).willReturn(Optional.of(mockUser));

    // When - 执行动作
    User result = userService.getUser(1L);

    // Then - 验证结果
    then(result).isNotNull();
    then(result.getName()).isEqualTo("test");
}
```

---

## Mock 使用规范

### 何时 Mock

| 场景 | 建议 | 原因 |
|------|------|------|
| 外部服务调用 | ✅ Mock | 避免依赖外部系统 |
| 数据库操作（单元测试） | ✅ Mock | 单元测试不依赖数据库 |
| 数据库操作（集成测试） | ❌ 不 Mock | 使用 TestContainers |
| 内部服务调用 | ⚠️ 视情况 | 简单逻辑可直接调用 |
| 静态方法 | ⚠️ 尽量避免 | 考虑重构为实例方法 |

### Mock 粒度

| 粒度 | 说明 | 适用场景 |
|------|------|----------|
| Mock 接口 | 只 Mock 依赖的接口 | 推荐 |
| Mock 具体类 | Mock 具体实现 | 无法修改接口时 |
| Spy | 部分 Mock | 需要真实调用部分方法 |

---

## 断言规范

### 断言粒度

```java
// ❌ 不推荐：断言太少，无法发现问题
assertThat(result).isNotNull();

// ✅ 推荐：完整断言关键字段
assertThat(result).isNotNull();
assertThat(result.getId()).isEqualTo(expected.getId());
assertThat(result.getName()).isEqualTo(expected.getName());

// ✅ 推荐：使用完整对象比较
assertThat(result).usingRecursiveComparison().isEqualTo(expected);
```

### 断言库使用

| 场景 | 推荐方式 |
|------|----------|
| 相等比较 | `assertThat(actual).isEqualTo(expected)` |
| 空值检查 | `assertThat(result).isNotNull()` / `isNull()` |
| 集合检查 | `assertThat(list).hasSize(3).contains(item)` |
| 异常检查 | `assertThatThrownBy(() -> ...).isInstanceOf(...)` |
| 字符串检查 | `assertThat(str).startsWith("prefix")` |

---

## 测试数据规范

### 工厂模式

```java
// 测试数据工厂
public class UserFactory {
    public static User createUser() {
        return new User(1L, "test-user", "test@example.com");
    }

    public static User createUser(Long id, String name) {
        return new User(id, name, "test@example.com");
    }
}
```

### 数据规则

| 规则 | 说明 |
|------|------|
| 使用有意义的测试数据 | 不用 `aaa`、`test123` 等无意义数据 |
| 每个测试独立 | 不依赖其他测试的数据 |
| 测试后清理 | 使用 `@AfterEach` 清理 |

---

## 覆盖率规范

### 覆盖率目标

| 层次 | 目标 | 说明 |
|------|------|------|
| 行覆盖率 | {target}% | 代码执行覆盖 |
| 分支覆盖率 | {target}% | 条件分支覆盖 |
| 核心模块 | 90%+ | 关键业务逻辑 |

### 排除规则

以下内容不计入覆盖率:
- 配置类（`*Config.java`）
- 常量类（`*Constants.java`）
- DTO/VO/Entity（纯数据类）
- 启动类（`Application.java`）
