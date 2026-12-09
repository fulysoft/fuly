# Step 2: 技术文档

> 返回主控: [master.md](../master.md) 前置: [Step 1: 输入与 Gap 分析](step1-requirement-and-gap-analysis.md) 完成 📱 端类型: 查阅 CLAUDE.md `<!-- fuly-harness:device-profile -->` 区块

---

## 上下文交接

### 本阶段输入

> ⚠️ 以下均为**强制依赖**，缺一不可，否则不得进入技术方案设计。

| 来源 | 内容 | 获取方式 |
| --- | --- | --- |
| **Step 1 产出（强制）** | Gap 分析文档 | `workflow/{REQ-ID}-gap-analysis.md`（**文件不存在则阻断**） |
| 项目信息 | 技术栈、组件库、目录结构 | `02-tech-stack.md` + `04-architecture.md` |
| 编码约定 | 组件模板、Hook 模板、样式规范 | `04-coding-conventions.md` |
| 端类型配置 | 布局规范、交互模式、性能重点 | CLAUDE.md `<!-- fuly-harness:device-profile -->` |

### 本阶段产出

| 产物 | 路径 | 用途 |
| --- | --- | --- |
| 技术方案文档 | `{项目根}/workflow/{REQ-ID}-tech-doc.md` | 组件设计、状态管理、路由、样式、API 对接方案 |
| 审核记录 | 技术方案文档末尾 | 人工确认通过后方可进入下一步 |

### 传递给下一阶段的关键信息

- 新增/修改的组件树和 Props 设计
- 状态管理方案（局部状态 / 全局状态 / API 缓存）
- 路由变更清单
- API 对接接口清单
- 样式实现方案

### 📌 上下文清理

进入 Step 3 时，可释放：
- Gap 分析的原始细节（保留结论即可）
- 技术方案的备选方案（保留最终方案）

---

## 目标

基于 Gap 分析结果，设计前端技术方案，输出结构化的技术方案文档。

---

## 输入

> ⚠️ 以下均为**强制依赖**，缺一不可。

1. **Gap 分析文档**（`workflow/{REQ-ID}-gap-analysis.md`，文件不存在则阻断）
2. 项目技术栈和架构信息
3. 编码约定模板
4. 端类型配置

---

## 执行步骤

### Step 2.1: 回顾 Gap 分析与端类型约束

#### 1. 读取 Gap 分析文档

```bash
cat workflow/{REQ-ID}-gap-analysis.md
```

#### 2. 确认端类型约束

结合端类型索引，确认：
- 布局约束（Grid / 响应式 / 单列流式）
- 交互约束（hover / tap / 扫码）
- 性能约束（首屏渲染 / 包体积 / 触摸响应）

### Step 2.2: 组件设计

设计新增/修改的组件：

| 维度 | 设计内容 |
| --- | --- |
| 组件树 | 页面 → 业务组件 → UI 组件的层级关系 |
| Props 定义 | 每个组件的 TypeScript 接口 |
| 状态归属 | 哪些状态在哪个组件管理 |
| 事件设计 | 组件间的回调和数据流 |
| 复用策略 | 哪些组件可抽取为通用组件 |

**组件设计原则**:

- 遵循项目现有的组件分层模式（从 `04-architecture.md` 获取）
- Props 接口使用 `interface`，包含 JSDoc 注释
- 组件命名遵循项目约定

### Step 2.3: 状态管理方案

| 状态类型 | 方案选择 |
| --- | --- |
| 组件局部状态 | `useState` / `useReducer` |
| 跨组件共享 | Context / 轻量 Store（Zustand / Pinia） |
| 服务端数据缓存 | React Query / SWR / 等效方案 |
| 表单状态 | 受控组件 / 表单库（React Hook Form 等） |

**设计要点**:

- 优先使用局部状态，避免过早引入全局状态
- 服务端数据与客户端状态分离
- 遵循项目现有的状态管理模式

### Step 2.4: 路由设计

| 维度 | 设计内容 |
| --- | --- |
| 新增路由 | 路径、组件映射、权限要求 |
| 路由参数 | 动态参数定义、类型约束 |
| 导航守卫 | 权限检查、登录跳转 |
| 懒加载 | 路由级代码分割 |

### Step 2.4.5: 低代码平台方案设计（按需）

当需求涉及**新增页面**且端类型为 **PC / PAD** 时，评估是否适合使用低代码平台方式实现。

> **PDA 端类型**：不使用低代码页面配置，跳过本步骤。PDA 页面通过常规编码方式开发，多语言 Key 通过 `lowcode_get_multi_language` 获取。
>
> 设计低代码页面时，阅读 `.claude/LOWCODE.md` 了解模板选择、区域类型和页面配置 JSON 结构。
>
> ⚠️ **本步骤仅做查询和方案设计，禁止在低代码平台上执行任何创建/更新操作。实操在 Step 4 中执行。**

#### 1. 评估是否适用低代码

向用户咨询：

```
本次需求涉及新增页面，是否需要通过低代码平台方式配置？

  是 → 进入低代码方案设计
  否 → 按常规编码方式开发
```

适用低代码的典型场景：
- 标准 CRUD 列表页 / 详情页
- 表单配置页
- 字段/按钮可通过 JSON 配置描述的页面

不适用低代码的典型场景：
- 高度定制化的交互页面
- 复杂的自定义渲染逻辑
- 大量自定义组件组合的页面

#### 2. 检查后端接口是否支持低代码接入

读取后端技术文档，确认：
- 后端是否提供了低代码平台所需的通用数据接口（`list-tree-usable`、`getByKey` 等）
- 页面配置 API（`save` / `update` / `detailByCode`）是否可用

如后端接口不支持低代码接入，告知用户：
```
后端技术文档中未发现低代码平台所需的接口支持。
如需使用低代码方式，请先与后端工程师确认接口设计。
```

#### 3. 查询现有页面（避免重复创建）

调用 lowcode MCP 查询已有页面，确认是否有可复用的配置：

```
调用工具：lowcode_list_page_configs(client_type="{PC/PAD}")
```

如已存在相同功能的页面，向用户确认是复用还是新建。

#### 4. 查询可用业务模块

```
调用工具：lowcode_get_usable_data_modules()
```

向用户展示模块列表，确认 `dataModuleId`。

#### 5. 设计页面区域配置方案

参照 `.claude/LOWCODE.md` §2 区域类型，设计完整的页面配置方案，写入技术方案文档：

```markdown
### 低代码页面配置方案

| 项 | 值 |
|----|-----|
| 页面标题 | {pageTitle} |
| 模板类型 | COMPOSITE_PAGE |
| 端类型 | {PC/PAD} |
| 业务模块 | {dataModuleId} |

#### 区域配置清单

| 区域类型 | 区域名称 | 说明 |
|---------|---------|------|
| BASE_SEARCH | 搜索区 | {N} 个筛选字段：{field1}, {field2}, ... |
| BASE_TABLE | 数据表格 | {N} 列 + 操作列（{按钮1}, {按钮2}） |
| BASE_BTNS | 顶部按钮 | {新增}, {导出} |
| BASE_MODAL | 新增/编辑弹窗 | 内嵌 BASE_FORM |
| BASE_FORM | 表单 | {N} 个字段 |

#### 字段配置详情

| 区域 | 字段名 | 字段标题 | 组件类型 | 必填 | 字典编码 | 备注 |
|------|--------|---------|---------|------|---------|------|
| BASE_SEARCH | orderNo | 生产订单号 | Input | — | — | 模糊搜索 |
| BASE_SEARCH | status | 状态 | Select | — | order_status | — |
| BASE_TABLE | orderNo | 生产订单号 | — | — | — | 可排序 |
| BASE_TABLE | status | 状态 | — | — | — | 字典渲染 |
| BASE_FORM | orderNo | 生产订单号 | Input | ✅ | — | — |

#### 按钮配置

| 区域 | 按钮名称 | 按钮事件 | API 路径 | 权限码 |
|------|---------|---------|---------|--------|
| BASE_BTNS | 新增 | MODAL_ADD | — | {permission} |
| BASE_BTNS | 导出 | BASE_EXPORT | {exportApi} | {permission} |
| BASE_TABLE 操作列 | 编辑 | ROW_EDIT | — | {permission} |
| BASE_TABLE 操作列 | 删除 | ROW_DELETE | {deleteApi} | {permission} |

#### 多语言 Key 清单

| Key | 中文 | 用途 |
|-----|------|------|
| c.{xxx} | {pageTitle} | 页面标题 |
| c.{xxx} | {areaName} | 区域名称 |
| c.{xxx} | {fieldName} | 字段标题 |

> ⚠️ 以上为方案设计，具体创建操作在 Step 4（低代码平台配置）中执行。
```

#### 6. 查询已有低代码页面（如需修改）

如需求涉及修改已有低代码页面，查询现有配置作为方案依据：

```
调用工具：lowcode_get_page_config(page_code="{FC编码}")
```

基于现有配置设计修改方案，写入技术方案文档，**不执行更新操作**。

#### 7. 查询多语言翻译

对方案中涉及的 i18n Key，查询是否已有翻译：

```
调用工具：lowcode_get_multi_language(lan_key="c.{xxx}")
```

将未翻译的 Key 记录到方案中，标注需要在 Step 4 中新增。

**低代码配置清单（必须输出）**：

在技术方案文档中，**必须**包含低代码平台配置清单，明确每条记录的操作类型和端类型。多语言 Key 必须按 3 种区域类型分组列出：

```markdown
## 低代码平台配置

### 多语言翻译清单（按区域类型分组）

BASE_SEARCH（基础表单）:
| ID | i18n Key | 中文内容 | 操作 | 端类型 | 来源字段 |
|----|---------|---------|------|--------|---------|
| ML-001 | c.260722010 | 日期范围 | 新增 | PAD | date 字段标签 |
| ML-002 | c.260722011 | 衣架号 | 复用 | PAD | rackNo 字段标签 |

BASE_TABLE（基础表格）:
| ID | i18n Key | 中文内容 | 操作 | 端类型 | 来源字段 |
|----|---------|---------|------|--------|---------|
| ML-003 | c.260722001 | 修改时间 | 新增 | PAD | createTime 列标题 |
| ML-004 | c.260722002 | 生产订单号 | 新增 | PAD | productionOrderCode 列标题 |
| ML-005 | m.25090030 | 款号 | 复用 | PAD | styleCode 列标题 |

BASE_CARD（基础卡片）:
| ID | i18n Key | 中文内容 | 操作 | 端类型 | 来源字段 |
|----|---------|---------|------|--------|---------|
| ML-006 | c.260722020 | 基础信息 | 新增 | PAD | basicInfo 字段标题 |

### 低代码页面配置清单（仅 PC/PAD）

| ID | 页面编码 | 操作 | 端类型 | 变更内容 | 来源 |
|----|---------|------|--------|---------|------|
| FC-001 | CF260526001 | 复用 | PAD | 无变更 | 已有页面 |
| FC-002 | CF26070001 | 新增 | PAD | 新建布种管理页面 | 需求描述第1条 |
```

**强制规范**：

- **操作类型**（复用/新增/修改）：每条记录必须明确标注
- **端类型**：从 `01-project-info.md` 项目概述中获取，新增/修改记录必须归属正确的端类型
- **复用判定**：标注"复用"的多语言 Key 必须已通过 `lowcode_save_multi_language` 查重确认
- **3 种区域全覆盖**：BASE_SEARCH、BASE_TABLE、BASE_CARD 中的"显示名称"都要列出对应的 lanKey
- **端类型与操作对应**：PAD 项目 → 新增记录 clientType=PAD；PC 项目 → clientType=PC；PDA 项目 → 只查多语言，不操作页面配置

### Step 2.5: 样式方案

结合端类型配置设计样式方案：

| 维度 | 设计内容 |
| --- | --- |
| CSS 方案 | 与项目一致（CSS Modules / Styled-components / Tailwind） |
| 响应式策略 | 断点定义、媒体查询方案 |
| 设计 Token | 颜色/字体/间距是否复用现有 Token |
| 动画方案 | 过渡效果、动画库选择 |

**端类型适配**:

- **PC**: 关注多列布局、hover 效果、大数据表格
- **PAD**: 关注横竖屏适配、触摸目标尺寸（≥44px）
- **PDA**: 关注单列布局、大按钮（≥48px）、底部导航

### Step 2.6: API 对接方案

| 维度 | 设计内容 |
| --- | --- |
| 接口清单 | 需要对接的 API 列表 |
| 数据转换 | API 响应 → 前端类型的映射 |
| 错误处理 | 统一错误处理策略 |
| 加载状态 | loading / error / empty 状态处理 |

### Step 2.7: 编写技术方案文档

按 `templates/tech-doc-front-end.md` 模板编写，写入：

```
{项目根}/workflow/{REQ-ID}-tech-doc.md
```

### Step 2.8: 审核请求（强制）

> ⚠️ **必须人工审核，不可跳过**

向用户提交审核：

```
技术方案文档已生成：workflow/{REQ-ID}-tech-doc.md

方案概要：
  • 新增组件: {数量} 个
  • 修改组件: {数量} 个
  • 新增路由: {数量} 条
  • API 对接: {数量} 个接口
  • 状态管理: {方案}

请审核：
  1. 通过 → 进入 Step 3: 任务拆分
  2. 需要修改 → 请说明修改意见
```

### Step 2.9: 上传知识库

> 前置条件：审核已通过，用户已明确确认"通过"。

#### 强制命名规范

> ⚠️ **知识库上传文件名必须严格遵守以下格式，不得自定义命名。**

| 字段 | 格式 | 说明 |
| --- | --- | --- |
| REQ-ID | 纯数字 | 去掉 `REQ-` 前缀，如 `3908` |
| doc_type | `tech-doc-front-end` | 固定值，含角色后缀 |
| server_name | 从 `.claude/project-info/02-tech-stack.md` 的**项目服务信息 > 主服务名称**获取 | 如 `ims-pad`、`mes-production-sewing` |
| version | `v{主版本}.{次版本}` | 首次上传为 `v1.0` |

**文件名格式**：`{REQ-ID}_tech-doc-front-end_{server_name}_{version}.md`

**正确示例**：

- ✅ `3908_tech-doc-front-end_ims-pad_v1.0.md`
- ✅ `3908_tech-doc-front-end_mes-production-sewing_v1.0.md`

**错误示例**：

- ❌ `3908_tech-doc-front-end_v1.0.md`（缺少 `server_name`）
- ❌ `3908_tech-doc_前端技术方案_v1.0.md`（缺少角色后缀和服务名）
- ❌ `3908_tech-doc-front-end_web-platform_v1.0.md`（`web-platform` 是项目名，不是主服务名称）

> ⚠️ `server_name` 必须从 `.claude/project-info/02-tech-stack.md` 的**项目服务信息 > 主服务名称**字段获取，不要用 package.json 的 name 或项目目录名代替。调用 `knowledge_write_doc` 时**禁止传 `desc` 参数**，只传 `server_name`。

#### 上传执行

调用知识库 MCP 上传技术文档定稿：

```
调用工具：knowledge_write_doc(
  requirement_id={REQ-ID},
  iteration={iteration},
  doc_type=tech-doc,
  role=front-end,
  server_name={server-name},
  version={version},
  content={技术文档内容},
  input_docs={上游文档路径和版本}
)
```

> 遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)和[产出物通用审核原则](../../KNOWLEDGE.md#51-产出物通用审核原则)。

---

## 产出物

### 前端技术方案文档

**输出路径**: `<project>/workflow/{REQ-ID}-tech-doc.md`

**上传知识库**：本产出物需上传到知识库，遵循[统一上传规则](../../KNOWLEDGE.md#5-统一上传规则)和[产出物通用审核原则](../../KNOWLEDGE.md#51-产出物通用审核原则)（本地草稿 → 人工评审 Loop → 审核记录 → 上传定稿）。

> ⚠️ **重要**：必须在技术文档**审核通过并上传知识库定稿后**，才能进入 Step 3。定稿是进入下一步的必要条件。

使用模板: [../templates/tech-doc-front-end.md](../templates/tech-doc-front-end.md)

**知识库命名格式**：`{REQ-ID}_tech-doc-front-end_{server_name}_{version}.md`

正确示例：
- ✅ `3908_tech-doc-front-end_ims-pad_v1.0.md`

错误示例：
- ❌ `3908_tech-doc-front-end_v1.0.md`（缺少 `server_name`）
- ❌ `3908_tech-doc_前端技术方案_v1.0.md`（缺少角色后缀和服务名）

---

## 完成标志

- [ ] 所有必含章节已完整填写
- [ ] 每个 Gap 都有对应的设计方案
- [ ] 每个组件都有完整的 Props 定义和使用示例
- [ ] 状态管理方案已确定
- [ ] 路由设计已完成
- [ ] 样式方案已确定（含端类型适配）
- [ ] API 对接方案已确定（含接口清单）
- [ ] 文档已自检无矛盾点
- [ ] **已执行审核请求**，用户已明确确认"通过"（非自行推断）
- [ ] **用户已审核通过**（遵循[产出物通用审核原则](../../KNOWLEDGE.md#51-产出物通用审核原则)）
- [ ] **审核记录已填写**（记录审核轮次、用户反馈、修改内容、最终结论）
- [ ] **技术文档已上传知识库定稿**（命名符合 `{REQ-ID}_tech-doc-front-end_{server_name}_{version}.md` 规范）
- [ ] **上传成功后才能进入 Step 3**（定稿是进入下一步的必要条件，不可跳过）

---

## 注意事项

1. **端类型驱动**: 组件设计和样式方案必须符合端类型索引中的约束
2. **复用优先**: 优先使用现有组件和 UI 库，减少重复造轮子
3. **类型安全**: 所有 Props、API 响应、状态必须有 TypeScript 类型定义
4. **渐进增强**: 考虑弱网/低端设备场景（尤其 PDA 端类型）

---

## 异常处理

### API 接口未定义

```
以下接口尚未定义：
  • {接口1}
  • {接口2}

建议：
  1. 与后端确认接口设计
  2. 先定义前端 Mock 数据，后续替换
```

### 技术方案存在分歧

```
以下设计存在多种方案：
  • {分歧点1}: 方案 A / 方案 B

建议：
  1. 列出各方案优劣
  2. 推荐一个方案并说明理由
  3. 请用户决策
```

---

→ **Step 2 已完成** → 进入 [Step 3: 任务拆分](step3-task-breakdown.md)
