# 外部系统参考

> 本文档集中记录所有外部系统、URL、Git 仓库和 MCP 服务依赖。
> 工作流步骤文件中不再引用外部 URL，统一通过本文档查阅。

---

## 1. 禅道 (Zentao)

| 项目 | 值 |
|------|-----|
| 地址 | `http://zentao.dtsimple.pro/zentao/my.html` |
| 用途 | 需求管理、缺陷跟踪 |
| 关联 MCP | Zentao MCP Server |

### MCP 工具

| 工具 | 用途 |
|------|------|
| `zentao_get_story(story_id=<编号>)` | 获取需求详情 |
| `zentao_get_tasks(story_id=<编号>)` | 获取开发任务列表 |
| `zentao_create_bug(...)` | 创建缺陷单 |
| `zentao_search(keyword)` | 搜索需求 |

---

## 2. 知识库 (Knowledge Base)

| 项目 | 值 |
|------|-----|
| 用途 | 需求文档、技术方案、测试产出物存储 |
| 关联 MCP | 知识库 MCP |

### MCP 工具

| 工具 | 用途 |
|------|------|
| `knowledge_get_requirement(requirement_id, iteration)` | 获取需求及关联文档列表 |
| `knowledge_get_doc(doc_path)` | 读取文档内容 |
| `knowledge_write_doc(...)` | 上传文档到知识库 |
| `knowledge_list_requirements(iteration)` | 列出迭代下所有需求 |

---

## 3. IMS 平台环境

### 3.1 环境列表

| 环境 Key | 类型 | PC URL | 企业选择器 | 配置文件 |
|----------|------|--------|-----------|----------|
| sit | 标准测试 | `http://test.fj.dtsimple.pro` | 有 (13个企业) | `environments/sit.yaml` |
| uat | 验收环境 | `http://uat.fj.dtsimple.pro` | 有 (6个企业) | `environments/uat.yaml` |
| xinji | 客户模拟生产 | `http://bak.xinji.dtsimple.pro` | 无 | `environments/xinji.yaml` |
| jingmen | 客户模拟生产 | `http://bak.jmym.dtsimple.pro` | 无 | `environments/jingmen.yaml` |
| ajn | 客户模拟生产 | `http://bak.ajn.dtsimple.pro` | 无 | `environments/ajn.yaml` |
| kan | 客户模拟生产 | `http://bak.kan.dtsimple.pro` | 无 | `environments/kan.yaml` |
| hetai | 客户模拟生产 | `http://bak.hetai.dtsimple.pro` | 无 | `environments/hetai.yaml` |

### 3.2 多终端 URL

| 环境 Key | PC (Web业务终端) | PAD (平板/产线) | PDA (手持/扫码) |
|----------|-----------------|-----------------|-----------------|
| sit | `http://test.fj.dtsimple.pro/` | `http://test.fj.dtsimple.pro:81/#` | `http://test.fj.dtsimple.pro:84/#/` |
| uat | `http://uat.fj.dtsimple.pro/#/` | `http://uat.fj.dtsimple.pro:81/#/` | `http://uat.fj.dtsimple.pro:84/#/` |
| xinji | `http://bak.xinji.dtsimple.pro/` | `http://bak.xinji.dtsimple.pro:8181/` | `http://bak.xinji.dtsimple.pro:84` |
| jingmen | `http://bak.jmym.dtsimple.pro/` | `http://bak.ymjm.dtsimple.pro:8181/` | `http://bak.ymjm.dtsimple.pro:84` |
| ajn | `http://bak.ajn.dtsimple.pro/` | `http://bak.ajn.dtsimple.pro:8181/` | `http://bak.ajn.dtsimple.pro:84` |
| kan | `http://bak.kan.dtsimple.pro/` | `http://bak.kan.dtsimple.pro:8181/` | `http://bak.kan.dtsimple.pro:84` |
| hetai | `http://bak.hetai.dtsimple.pro/#/login` | `http://bak.hetai.dtsimple.pro:8181/` | `http://bak.hetai.dtsimple.pro:84` |

> 📌 jingmen 环境的 PAD/PDA 域名为 `bak.ymjm` (非 `bak.jmym`)。

### 环境凭证变量

| 环境 | 用户名变量 | 密码变量 | 备注 |
|------|-----------|----------|------|
| sit | `SIT_USERNAME` | `SIT_PASSWORD` | 所有企业统一 admin/fuly2660 |
| uat | `UAT_USERNAME` | `UAT_PASSWORD` | 最佳智造独立密码(qwe123): `UAT_BEST_MAKER_USERNAME` / `UAT_BEST_MAKER_PASSWORD` |
| xinji | `XINJI_USERNAME` | `XINJI_PASSWORD` | 用户名 666888（非 admin） |
| jingmen | `JINGMEN_USERNAME` | `JINGMEN_PASSWORD` | 密码 ym5579 |
| ajn | `AJN_USERNAME` | `AJN_PASSWORD` | 密码 oglla6888 |
| kan | `KAN_USERNAME` | `KAN_PASSWORD` | 密码 fuly2660 |
| hetai | `HETAI_USERNAME` | `HETAI_PASSWORD` | 密码 fuly2660 |

> ⚠️ 凭证值通过环境变量注入，绝不硬编码在文档或代码中。
> 完整账号体系参见 `.claude/config/accounts.yaml`。

---

## 4. 项目 Harness 文件

以下文件位于项目根目录的 `.claude/` 下，由 `/init-harness` 初始化生成：

| 文件 | 用途 |
|------|------|
| `.claude/templates/01-project-info.md` | 项目基本信息 |
| `.claude/templates/09-test-tech-stack.md` | 测试技术栈配置 |
| `.claude/templates/10-test-architecture.md` | 测试架构规范 |
| `.claude/templates/11-test-coding-conventions.md` | 测试编码约定 |
| `.claude/templates/12-test-environment-config.md` | 测试环境配置规范 |

模板文件详情参见 [template-mapping.md](template-mapping.md)。
