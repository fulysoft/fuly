# {序号} - 技术栈

> 返回主入口: [CLAUDE.md](../../CLAUDE.md)

---

## 项目服务信息

| 字段 | 值 |
|------|------|
| 主服务名称 | `{server_name}` |

> `server_name` 用于知识库文件命名（如 `{REQ-ID}_gap-analysis-back-end_{server_name}_v1.0.md`），初始化时必须向用户确认。

---

## 核心依赖

| 层次 | 技术 | 版本 | 用途 | 注意事项 |
|------|------|------|------|----------|
| **语言** | {language} | {version} | — | {注意事项} |
| **框架** | {framework} | {version} | {用途} | {注意事项} |
| **ORM** | {orm} | {version} | {用途} | {注意事项} |
| **数据库** | {database} | {version} | {用途} | {注意事项} |
| **缓存** | {cache} | {version} | {用途} | {注意事项} |
| **测试** | {test_framework} | {version} | {用途} | {注意事项} |

---

## 关键配置

```yaml
{从项目配置文件中提取的核心配置内容}
```

---

## 项目模块结构

```
{project_root}/
├── {module_a}/          # {模块说明}
│   ├── src/
│   └── {config}
├── {module_b}/          # {模块说明}
└── {common}/            # {公共模块说明}
```

---

## 中间件用途清单

| 用途 | Key/Topic 格式 | 说明 |
|------|---------------|------|
| {用途1} | `{pattern}` | {说明} |
| {用途2} | `{pattern}` | {说明} |

---

## 构建与运行

```bash
# 安装依赖
{install_command}

# 构建
{build_command}

# 运行
{run_command}

# 测试
{test_command}
```

---

## 新增依赖流程

```
1. {步骤1}
2. {步骤2}
3. {步骤3}
4. 更新本文件的依赖表
```
