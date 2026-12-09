# 02 - 测试技术栈

> 返回主入口: [CLAUDE.md](../CLAUDE.md)

---

## 测试框架清单

| 层次 | 技术 | 版本 | 用途 | 备注 |
|------|------|------|------|------|
| 单元测试 | {JUnit 5 / pytest / Jest} | {version} | 单元测试框架 | — |
| Mock 工具 | {Mockito / unittest.mock / MSW} | {version} | 对象模拟 | — |
| 断言库 | {AssertJ / chai / pytest} | {version} | 断言增强 | — |
| 集成测试 | {TestContainers / pytest-django} | {version} | 集成测试 | — |
| E2E 测试 | {Cypress / Playwright} | {version} | 端到端测试 | — |
| 覆盖率 | {JaCoCo / coverage.py / Istanbul} | {version} | 覆盖率统计 | — |
| 测试报告 | {Allure / JUnit XML} | {version} | 报告生成 | — |

---

## 工具链配置

### 测试框架配置

```json
// {配置文件名: jest.config.js / pytest.ini / etc.}
{配置内容}
```

### 覆盖率配置

```json
// 覆盖率配置
{配置内容}
```

---

## 测试命令

| 命令 | 用途 | 说明 |
|------|------|------|
| `{command}` | 运行所有测试 | — |
| `{command}` | 运行单元测试 | — |
| `{command}` | 运行集成测试 | — |
| `{command}` | 运行 E2E 测试 | — |
| `{command}` | 生成覆盖率报告 | — |
| `{command}` | 运行指定测试文件 | `{file}` |
| `{command}` | 监听模式运行测试 | — |

---

## Mock 工具使用

### Mock 方式

```{language}
// Mock 对象示例
{代码示例}
```

### Mock 策略

| 场景 | Mock 方式 | 说明 |
|------|----------|------|
| 外部服务 | {Mock 方式} | {说明} |
| 数据库 | {Mock 方式} | {说明} |
| 缓存 | {Mock 方式} | {说明} |

---

## 测试数据管理

### 数据工厂

```{language}
// 测试数据工厂示例
{代码示例}
```

### 数据源

| 来源 | 用途 | 示例 |
|------|------|------|
| 硬编码 | 简单测试 | `{}` |
| 工厂模式 | 复杂对象 | `{}` |
| 外部文件 | 批量数据 | `{}` |
| Fixture | 数据库初始化 | `{}` |

---

## 测试报告

### 报告格式

| 格式 | 用途 | 生成命令 |
|------|------|----------|
| JUnit XML | CI 集成 | `{command}` |
| HTML | 本地查看 | `{command}` |
| Allure | 详细报告 | `{command}` |

### 报告存储

- 本地路径: `{path}`
- CI 归档: `{配置}`
