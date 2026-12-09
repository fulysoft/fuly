# 05 - 测试编码约定

> 返回主入口: [CLAUDE.md](../CLAUDE.md)
> 前置阅读: `templates/04-architecture.md`

---

## 单元测试模板

### Java (JUnit 5)

```java
@ExtendWith(MockitoExtension.class)
class {ServiceName}Test {

    @Mock
    private {Dependency} {dependency};

    @InjectMocks
    private {ServiceName} {service};

    @Test
    void should_{expected}_when_{condition}() {
        // Arrange
        {Arrange code}

        // Act
        {result} = {service}.{method}({args});

        // Assert
        assertThat({result}).{assertion};
        verify({dependency}).{method}({args});
    }

    @Test
    void should_throw_exception_when_{condition}() {
        // Arrange
        given({dependency}.{method}({args})).willThrow(new {Exception}());

        // Act & Assert
        assertThatThrownBy(() -> {service}.{method}({args}))
            .isInstanceOf({Exception}.class)
            .hasMessage("{message}");
    }
}
```

### Python (pytest)

```python
import pytest
from unittest.mock import Mock, patch

class Test{ServiceName}:
    
    @pytest.fixture
    def service(self):
        """初始化被测服务"""
        {dependency} = Mock()
        return {ServiceName}({dependency})
    
    def test_should_{expected}_when_{condition}(self, service):
        # Arrange
        {arrange code}
        
        # Act
        result = service.{method}({args})
        
        # Assert
        assert result == {expected}
    
    def test_should_raise_exception_when_{condition}(self, service):
        # Arrange
        service.{dependency}.{method}.side_effect = {Exception}()
        
        # Act & Assert
        with pytest.raises({Exception}):
            service.{method}({args})
```

### Node.js (Jest)

```typescript
describe('{ServiceName}', () => {
  let service: {ServiceName};
  let {dependency}: jest.Mocked<{Dependency}>;

  beforeEach(() => {
    {dependency} = {
      {method}: jest.fn(),
    } as jest.Mocked<{Dependency}>;
    
    service = new {ServiceName}({dependency});
  });

  it('should {expected} when {condition}', async () => {
    // Arrange
    {dependency}.{method}.mockResolvedValue({mockValue});

    // Act
    const result = await service.{method}({args});

    // Assert
    expect(result).toEqual({expected});
    expect({dependency}.{method}).toHaveBeenCalledWith({args});
  });

  it('should throw error when {condition}', async () => {
    // Arrange
    {dependency}.{method}.mockRejectedValue(new Error('{message}'));

    // Act & Assert
    await expect(service.{method}({args})).rejects.toThrow('{message}');
  });
});
```

---

## 集成测试模板

### Java (Spring Boot Test)

```java
@SpringBootTest
@ActiveProfiles("test")
class {ServiceName}IntegrationTest {

    @Autowired
    private {ServiceName} {service};

    @Autowired
    private {Repository} {repository};

    @BeforeEach
    void setUp() {
        // 准备测试数据
        {repository}.deleteAll();
        {entity} = {repository}.save({testData});
    }

    @Test
    void should_{expected}_when_{condition}() {
        // Act
        var result = {service}.{method}({entity}.getId());

        // Assert
        assertThat(result).isNotNull();
        assertThat(result.{field}).isEqualTo({expected});
    }
}
```

### Python (pytest + database)

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def db_session():
    """创建测试数据库会话"""
    engine = create_engine('sqlite:///:memory:')
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # 创建表
    Base.metadata.create_all(engine)
    
    yield session
    
    # 清理
    session.close()

def test_{scenario}(db_session):
    # Arrange
    {setup data}
    
    # Act
    result = service.{method}({args})
    
    # Assert
    assert result == {expected}
```

---

## Mock 使用模板

### Mock 配置

```java
// Mock 返回值
when({mock}.{method}({args})).thenReturn({returnValue});

// Mock 异常
when({mock}.{method}({args})).thenThrow(new {Exception}());

// Mock 多次调用
when({mock}.{method}({args}))
    .thenReturn({first})
    .thenReturn({second});

// 验证调用
verify({mock}, times(1)).{method}({args});
verify({mock}, never()).{method}({anyArgs});
verifyNoMoreInteractions({mock});
```

### Mock 参数匹配

```java
// 精确匹配
when({mock}.{method}("exact")).thenReturn({value});

// 任意参数
when({mock}.{method}(any())).thenReturn({value});
when({mock}.{method}(anyLong())).thenReturn({value});

// 参数捕获
ArgumentCaptor<{Type}> captor = ArgumentCaptor.forClass({Type}.class);
verify({mock}).{method}(captor.capture());
assertThat(captor.getValue()).isEqualTo({expected});
```

---

## 测试数据工厂模板

```java
/**
 * {Entity}测试数据工厂
 */
public class {Entity}Factory {
    
    public static {Entity} create() {
        return create(1L);
    }
    
    public static {Entity} create(Long id) {
        {Entity} {entity} = new {Entity}();
        {entity}.setId(id);
        {entity}.setName("test-{entity}-" + id);
        {entity}.setCreatedAt(LocalDateTime.now());
        return {entity};
    }
    
    public static {Entity} createWith(Long id, String name) {
        {Entity} {entity} = create(id);
        {entity}.setName(name);
        return {entity};
    }
}
```

**使用示例**:

```java
@Test
void should_return_user_when_exists() {
    // Arrange
    User user = UserFactory.create(1L);
    when(userRepository.findById(1L)).thenReturn(Optional.of(user));
    
    // Act
    User result = userService.getUser(1L);
    
    // Assert
    assertThat(result.getName()).isEqualTo(user.getName());
}
```

---

## 硬性规则

### 必须做 ✅

| 规则 | 说明 |
|------|------|
| 每个测试只测一件事 | 一个测试方法验证一个行为 |
| 测试独立 | 不依赖其他测试的执行顺序或数据 |
| 有意义的断言 | 不只断言 `isNotNull()`，验证关键值 |
| 测试命名清晰 | 从名字就能看出测试什么 |
| 测试后清理 | 使用 `@AfterEach` 清理状态 |
| Mock 外部依赖 | 单元测试不依赖数据库、网络 |

### 禁止做 ❌

| 规则 | 说明 |
|------|------|
| 禁止测试互相依赖 | 测试 B 不能依赖测试 A 的结果 |
| 禁止在测试中使用条件逻辑 | 测试代码不应该有 `if/else` |
| 禁止测试私有方法 | 通过公有方法间接测试 |
| 禁止硬编码时间 | 使用可注入的时间源 |
| 禁止忽略测试失败 | 修复或标记 `@Disabled` 并说明原因 |
| 禁止在测试中打印日志 | 使用断言而非 `System.out` |

---

## 新增测试 Checklist

### 单元测试

- [ ] 测试类命名: `{Class}Test`
- [ ] 使用合适的注解 (`@ExtendWith`, `@SpringBootTest`)
- [ ] Mock 外部依赖
- [ ] 测试方法命名清晰
- [ ] 遵循 AAA / Given-When-Then 结构
- [ ] 覆盖正常场景
- [ ] 覆盖异常场景
- [ ] 覆盖边界场景
- [ ] 断言完整（不只 `isNotNull()`）
- [ ] 本地运行通过

### 集成测试

- [ ] 使用测试数据库（TestContainers / H2）
- [ ] 测试前清理数据
- [ ] 测试真实的数据交互
- [ ] 验证数据库状态
- [ ] 标记为 `@IntegrationTest`（如适用）

### 提交前检查

- [ ] 运行所有测试: `{test_command}`
- [ ] 检查覆盖率: `{coverage_command}`
- [ ] 代码检查通过: `{lint_command}`
