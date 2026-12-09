# 低代码平台使用指南

低代码平台提供页面配置的可视化编辑能力。前端工程师通过组装功能区域（筛选、表格、表单、卡片、按钮、弹窗等）构建完整页面，配置数据由渲染引擎消费。

---

## 1. 模板类型

根据端类型和功能需求选择合适的模板：

| 模板 | 适用端类型 | 场景 | 说明 |
| --- | --- | --- | --- |
| `COMPOSITE_PAGE` | PC / PAD | **推荐**，通用组合页面 | 区块组合灵活，支持内嵌弹窗，适合大多数业务页面 |
| `LIST_PAGE` | PC / PAD | 标准列表页 | 搜索 + 表格结构，支持主从联动 |
| `PAGE_ITEM` | PC / PAD | 标准详情页 | 详情展示 + 操作按钮 |
| `PAGE_FORM` | PC / PAD | 标准表单页 | 表单录入 + 提交 |
| `PDA_PAGE` | PDA | PDA 端专用页面 | 3 种区域（FORM / TABLE / CARD），clientType 锁定 PDA |

**选择原则**：

- 新项目默认选 `COMPOSITE_PAGE`
- 需要图表（DATA_CHART）或主从联动（TAB_TABLE）时选 `LIST_PAGE`
- PDA 端固定使用 `PDA_PAGE`

---

## 2. 区域类型与配置字段

### COMPOSITE_PAGE（推荐，7 种区域）

#### BASE_SEARCH — 搜索区

| 区域配置字段 | 说明 |
| --- | --- |
| `modelId` | 数据模型 ID |
| `columnSpan` | 栅格列宽 |
| `layout` | 布局方式 |
| `filterModalEnable` | 是否启用筛选弹窗 |
| `jsonSchema` | 扩展配置 |

| 字段表格列 | 说明 |
| --- | --- |
| `field` | 字段名（对应 API 返回 key） |
| `title` / `titleT` | 列标题 / 多语言 Key |
| `fieldComp` | 组件类型（输入框/下拉/日期等） |
| `dataTypeCode` | 字典编码（下拉选项来源） |
| `quickerFieldEnable` | 快捷筛选开关 |
| `triggerSearch` | 字段变更时触发搜索 |
| `standbyEnable` | 备用字段开关 |

#### BASE_TABLE — 表格区

| 区域配置字段 | 说明 |
| --- | --- |
| `modelId` | 数据模型 ID |
| `fetchApi` | 数据获取接口 |
| `selectMode` | 选择模式（单选/多选） |
| `batchBarEnable` | 批量操作栏 |
| `hidePagination` | 隐藏分页 |
| `columnSetting` | 列设置 |

| 字段表格列 | 说明 |
| --- | --- |
| `field` / `title` | 字段名 / 标题 |
| `width` / `align` | 列宽 / 对齐方式 |
| `sorter` | 是否可排序 |
| `filter` | 是否可筛选 |
| `total` | 是否汇总 |
| `standbyEnable` | 备用列（默认隐藏，可按工厂开启） |
| `batchEnable` | 批量操作开关 |

**操作列**：`actionColumnEnable` + 按钮表格（`btnName`、`apiPath`、`btnEvent`、`auth` 等）

#### BASE_FORM — 表单区

| 区域配置字段 | 说明 |
| --- | --- |
| `modelId` | 数据模型 ID |
| `fetchApi` | 数据获取接口 |
| `layout` | 布局方式 |
| `columnSpan` | 栅格列宽 |

| 字段表格列 | 说明 |
| --- | --- |
| `field` / `title` | 字段名 / 标题 |
| `fieldComp` | 组件类型 |
| `fieldRequired` | 是否必填 |
| `hidden` / `disabled` | 隐藏/禁用 |
| `fieldShowIn` | 显示场景（新增/详情） |
| `columnSpan` | 字段列宽 |

#### BASE_CARD — 卡片区

| 区域配置字段 | 说明 |
| --- | --- |
| `modelId` | 数据模型 ID |
| `cardLayout` | 卡片布局（vertical / horizontal） |
| `cardActionKey` | 卡片点击动作（关联操作列按钮） |
| `arrowActionKey` | 箭头动作 |
| `deleteActionKey` | 删除动作 |
| `hidePagination` | 隐藏分页 |

#### BASE_BTNS — 按钮区

| 按钮表格列 | 说明 |
| --- | --- |
| `btnType` | 按钮类型 |
| `btnName` / `btnNameT` | 按钮名 / 多语言 Key |
| `btnColor` | 按钮颜色 |
| `apiPath` | 触发接口 |
| `btnEvent` | 按钮事件 |
| `auth` | 权限码 |
| `routePath` | 跳转路由 |
| `linkArea` | 关联区域（弹窗目标） |
| `templateCode` | 模板编码 |
| `asyncTaskCode` | 异步任务编码 |

#### BASE_MODAL — 内嵌弹窗

| 区域配置字段 | 说明 |
| --- | --- |
| `insideAreaCode` | 内嵌区域编码（引用页面内已有的 BASE_FORM/BASE_TABLE/BASE_CARD） |
| `modalSize` | 弹窗尺寸（small / middle / large / fullscreen） |
| `fetchDoneApi` | 操作完成回调接口 |

> `insideAreaCode` 的可选项由当前页面已配置的 BASE_FORM / BASE_TABLE / BASE_CARD 区域动态生成。

#### PAGE_MODAL — 外链弹窗

| 区域配置字段 | 说明 |
| --- | --- |
| `linkPageCode` | 外链页面 FC 编码 |
| `modalSize` | 弹窗尺寸 |
| `fetchDoneApi` | 操作完成回调接口 |

---

### LIST_PAGE / PAGE_ITEM（8 种区域）

在 COMPOSITE_PAGE 基础上额外支持：

| 区域类型 | 说明 | 与 COMPOSITE 的差异 |
| --- | --- | --- |
| `HEADER_BTNS` | 顶部按钮区 | 对应 BASE_BTNS，位于页面顶部 |
| `DATA_SEARCH` | 数据搜索区 | 对应 BASE_SEARCH |
| `DATA_TABLE` | 数据表格区 | 对应 BASE_TABLE |
| `PAGE_FORM` | 主表表单区 | 对应 BASE_FORM，被 TAB_TABLE 依赖 |
| `TAB_TABLE` | **子表表格区** | COMPOSITE 无此区域，支持主从联动 |
| `DATA_CHART` | 图表展示区 | 通过 JSON Schema 编辑器配置 |
| `PAGE_MODAL` | 弹窗页面区 | 同 COMPOSITE |
| `BASE_FORM` | 基础表单区 | 复用 composite 的 BaseFormArea |

#### TAB_TABLE 主从联动机制

1. 通过 `props.getAreaDataByType('PAGE_FORM')` 获取主表的 `modelId`
2. `watch(mainModelId)` → 调用 `API.getSubModelList` 加载子模型列表
3. 子模型数据含 `relationKey` 时自动设置关联键
4. 通过事件总线 `cfEmitter` 监听主表 `modelId` 变化

---

### PDA_PAGE（3 种区域）

| 区域类型 | 说明 |
| --- | --- |
| `PDA_FORM` | PDA 表单，clientType 锁定 PDA |
| `PDA_TABLE` | PDA 表格 |
| `PDA_CARD` | PDA 卡片 |

---

## 3. 页面配置 JSON 结构

### 顶层结构

```json
{
  "pageTitle": "页面标题",
  "template": "COMPOSITE_PAGE",
  "clientType": "PC",
  "dataModuleId": "业务模块ID",
  "areaParamList": [ ... ]
}
```

### areaParamList — 区域列表

每个区域的核心字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `areaType` | string | 区域类型（如 `BASE_TABLE`） |
| `areaName` | string | 区域名称（i18n Key） |
| `areaCode` | string | 区域唯一编码 |
| `fields` | array | 字段配置列表 |
| `buttons` | array | 按钮配置列表 |
| `actions` | array | 操作配置列表 |
| `api` | string | 接口路径 |

### fields — 字段配置

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `field` | string | 字段名（对应 API 返回的 key） |
| `title` | string | 列标题（i18n Key） |
| `required` | boolean | 是否必填 |
| `standbyEnable` | boolean | 是否启用为备用列（默认隐藏，可按工厂开启） |
| `hiddenAdd` | boolean | 新增时隐藏 |
| `hiddenEdit` | boolean | 编辑时隐藏 |

### buttons — 按钮配置

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 按钮名称（i18n Key） |
| `apiPath` | string | 按钮触发的 API 路径 |
| `permissionCode` | string | 权限码 |
| `actionType` | string | 动作类型（`link` / `api` / `modal`） |

---

## 4. lowcode MCP 工具与平台操作对照

| 平台操作 | MCP 工具 | 说明 |
| --- | --- | --- |
| 查询页面列表（查重） | `lowcode_list_page_configs(page_code?, page_title?, client_type?, template?, data_module_id?)` | 按条件查询已有页面，用于创建前查重。`client_type` 不传则自动从 `01-project-info.md` 读取 |
| 查询页面配置 | `lowcode_get_page_config(page_code, version?, client_type?)` | 按 FC 编码查询完整配置，返回 areaDTOList、字段、按钮等 |
| 获取可用业务模块 | `lowcode_get_usable_data_modules()` | 新建页面时获取 `dataModuleId` 候选列表 |
| 查询多语言翻译 | `lowcode_get_multi_language(lan_key?, lang?, client_type?)` | 指定 Key 查翻译（默认 zh-CN），不传 Key 返回全量语言包。`lang` 通过 HTTP Header 传递 |
| 查询字典选项 | `lowcode_get_dict_options(data_type_code)` | 获取下拉框候选值 |
| 新增页面配置 | `lowcode_save_page_config(page_title, data_module_id, area_param_list, client_type?, template?, json_schema?, force?)` | 创建新页面，`pageCode` 由后端自动生成。**自动查重**：按 `pageTitle + clientType` 检查重复，发现重复默认拒绝创建；传 `force=True` 跳过查重 |
| 更新页面配置 | `lowcode_update_page_config(page_code, page_title?, area_param_list?, json_schema?)` | 按 `pageCode` 部分更新（不可改 template / clientType） |
| 新增/更新区域 | `lowcode_save_page_area(page_code, area_code, area_param)` | 按 pageCode + areaCode 操作单个区域，areaCode 匹配则更新，不匹配则新增 |
| 新增/更新多语言翻译 | `lowcode_save_multi_language(lan_key, zh_cn, client_type?, en_us?)` | **三步查重**：①按中文翻译查已有 Key（当前端 + 全局），相同则复用；②查 lanKey 是否已存在，存在则更新；③不存在则新建。`client_type` 不传则自动读取 |

> **参数自动读取规则**：多个工具的 `client_type` 参数不传时，自动从 `.claude/project-info/01-project-info.md` 的端类型字段读取（PC / PAD / PDA）。

### 典型操作流程

> ⚠️ 查询工具可在 step2（方案设计）中使用，写入工具**仅在 step4（平台配置）中执行**。

**Step 2 — 方案设计（仅查询）**：
```
1. lowcode_list_page_configs(client_type)  → 查询已有页面，避免重复
2. lowcode_get_usable_data_modules()        → 选择 dataModuleId
3. lowcode_get_page_config(page_code)       → 查已有页面配置（如需修改）
4. lowcode_get_multi_language(lan_key)      → 查翻译
5. 设计 areaParamList（筛选区 + 表格 + 按钮）→ 写入技术方案文档
```

**Step 4 — 平台配置（查询 + 写入）**：
```
1. lowcode_get_usable_data_modules()        → 选择 dataModuleId
2. lowcode_save_page_config(...)            → 创建新页面，获得 pageCode
3. lowcode_save_page_area(...)              → 新增/更新区域
4. lowcode_update_page_config(...)          → 更新页面
5. lowcode_save_multi_language(key, zh_cn)  → 新增/更新翻译（查重 → 查已有Key → 新建/更新）
6. lowcode_get_page_config(page_code)       → 验证结果
```

**修改已有页面**：
```
1. lowcode_get_page_config(page_code) → 获取现有配置
2. 设计修改方案（新增字段 / 修改按钮 / 调整区域）
3. lowcode_update_page_config(page_code, ...) 或 lowcode_save_page_area(...)
4. lowcode_get_page_config(page_code) → 验证修改结果
```

---

## 5. 薄壳组件开发模式（Pattern A）

当页面主要通过低代码平台配置时，前端只需创建薄壳 Vue 组件：

```
低代码平台                          前端代码
┌─────────────────┐              ┌──────────────────────┐
│ FC 页面配置      │              │ HangerModifyRecord.vue│
│  - BASE_SEARCH  │   useBase    │  - import useBaseSchema│
│  - BASE_TABLE   │ ←──────────  │  - 传入 FC 编码        │
│  - API 路径     │   Schema     │  - 暴露 loadData/refresh│
│  - 字段/按钮    │              │  - 无业务逻辑          │
└─────────────────┘              └──────────────────────┘
```

### 5.1 渲染引擎（@mts/render）

PageConfig 后端配置 → Vue 运行时组件树的全链路：**转换**（converter）→ **构建**（helper）→ **解析**（parser）。

**核心使用模式**：

| 模式 | 适用模板 | 入口 |
| --- | --- | --- |
| CFRender 声明式渲染 | LIST_PAGE / PAGE_ITEM | `<CFRender :page-code="'CF260000001'" />` |
| useBaseSchema 按区域获取 | COMPOSITE_PAGE | `const { getSearchTableProps } = useBaseSchema('CF260000002')` |
| 手动工具函数 | 自定义页面 | `SchemaConverter.listPage(pageConfig)` → `parsePageSchema(schema)` |

**关键 Hook**：

| Hook | 用途 |
| --- | --- |
| `useCFSchema(pageCode)` | 标准页面 Schema 获取（LIST_PAGE / PAGE_ITEM），内部 SWR 缓存 |
| `useBaseSchema(pageCode)` | 组合页面 Schema + 7 个 byCode 方法（支持 delay 延迟加载） |
| `useActionHandler(props)` | 按钮事件分发（22 种事件类型） |
| `usePageModal(name?)` | 弹窗管理（showModal / getModalById） |

**useBaseSchema 返回方法**：

| 方法 | 用途 |
| --- | --- |
| `getSearchTableProps(tableCode, searchCode, btnsCode)` | 获取搜索+表格+按钮的完整 Props |
| `getFormPropsByCode(formCode)` | 获取表单 Props |
| `getBaseModalProps(modalCode)` | 获取弹窗 Props |
| `getFormListByCode(code)` | 获取表单列表 Props |

**核心数据流**：

```
PageConfig (后端 JSON)
  → api/worker.ts (SWR 缓存 + Web Worker 预加载)
    → useBaseSchema(pageCode) 获取配置
      → converter (PageConfig → Factory Schema)
        → helper (AreaPane.fields → 表单/表格/按钮配置)
          → parser (字符串→函数，API 包装)
            → Vue 组件渲染
              → useActionHandler (用户交互 → API 调用)
```

### 5.2 薄壳组件职责

- 引入 `useBaseSchema` Hook，传入 FC 编码
- 将返回的 Props 注入 `SimpleSearchTable` 等框架组件
- 暴露 `loadData` 方法和 `refreshDone` 事件
- **不包含**任何业务逻辑、字段定义、列配置

### 5.3 jsonSchema 拓展配置速查

每个区域/字段的 `jsonSchema` 字段可配置以下拓展能力：

#### 接口传参

| 场景 | 配置值 |
| --- | --- |
| 指定请求方法 | 路径前加 `GET` / `PUT` / `DELETE`（默认 POST） |
| 扁平传参 | 开启 `flatParam` |
| 接口前钩子 | `{ "beforeApiFn": "return {...data, status: 1}" }` |
| 接口后钩子 | `{ "afterApiFn": "console.log(data, context)" }` |

#### 表单字段显隐与禁用

| 场景 | 配置值 | 可用变量 |
| --- | --- | --- |
| 动态显隐 | `{ "ifShow": "return values.status === '1'" }` | `schema`, `values`, `model`, `field`, `route`, `sysConfig` |
| 动态禁用 | `{ "dynamicDisabled": "return !record.allowEdit" }` | 同上 |
| 必填校验 | `{ "required": true }` | — |

#### 下拉框配置

| 场景 | 配置值 |
| --- | --- |
| value 取 id | `{ "componentProps": { "valueField": "id" } }` |
| label 取 name | `{ "componentProps": { "labelField": "name" } }` |
| 取消立即请求 | `{ "componentProps": { "immediate": false } }` |
| 联动字段 | `{ "relateFields": ["brandId"] }` |

#### 表格配置

| 场景 | 配置值 |
| --- | --- |
| 列动态显隐 | `{ "ifShow": "return record.status === '0'" }` |
| 前端排序 | `{ "sorter": "return a.count - b.count" }` |
| 单元格合并 | `{ "mergeCellBy": "styleCode" }` |
| 操作按钮显隐 | `{ "ifBtnShow": "return !record.done" }` |
| 关闭分页 | `{ "pagination": false }` |
| 默认分页数 | `{ "pagination": { "defaultPageSize": 100 } }` |

#### 按钮事件生命周期

```
checkSelect → beforeApiFn → (有弹窗? → 打开弹窗 → tableActionFn)
                           → (无弹窗) → 接口执行 → afterApiFn → 路由跳转 → fallbackFn
```

| 阶段 | 配置 | 说明 |
| --- | --- | --- |
| 行选择检查 | `{ "checkSelect": true }` | 批量按钮检查数据行是否已选择 |
| 接口前钩子 | `{ "beforeApiFn": "return data;" }` | 可修改 data 或 `return false` 拦截 |
| 接口后钩子 | `{ "afterApiFn": "..." }` | 接口执行成功后回调 |
| 路由跳转 | `"/xxx/{id}?mode=Edit"` | 支持 `replace@`、`go@-1` |

#### 默认值

| 场景 | 配置值 |
| --- | --- |
| 当天（日期区间） | `RANGE_DATE\ | TODAY` |
| 近 30 天 | `RANGE_DATE\ | NEAREST_30_DAYS` |
| 当前用户 ID | `CUR_USER\ | ID` |
| 系统配置 | `SYS\ | production:report_mode` |

#### 弹窗传参

```json
{
  "modalPayload": {
    "searchInfo": { "status": "20" },
    "formValue": { "type": "A" },
    "fieldsDisabled": ["code"]
  }
}
```

### 5.4 两种渲染模式对比

|  | CFRender（标准） | useBaseSchema（组合页面） |
| --- | --- | --- |
| 模板 | LIST_PAGE / PAGE_ITEM | COMPOSITE_PAGE |
| 获取 | `useCFSchema` | `useBaseSchema` |
| 消费 | 一次性获取完整 Schema | 按区域编码逐个获取（7 个 byCode 方法） |

### 5.5 注意事项

- **`useCFSchema` 优先用 callback**：`schema` ref 多语言变更不会自动更新
- **`useActionHandler` 表格通道优先**：RECORD_ADD/COPY/DELETE 先走 `tableActionHandler`
- **字典三级缓存**：Worker 全量 → 内存请求 → 接口兜底
- **jsonSchema 合并跳过元数据**：deleted/createBy/createTime 等不参与合并
- **PAGE_MODAL 递归**：弹窗内可再打开弹窗

---

## 6. 多语言 Key 规范

页面配置中的标题、列名、按钮名均使用 i18n Key（格式 `c.{数字}`），通过低代码平台翻译管理维护：

```
示例：
  c.25100160 → "衣架修改记录"
  c.25100161 → "修改时间"
  c.25100162 → "改前成衣色称"
```

使用 `lowcode_get_multi_language(lan_key)` 查询 Key 对应的翻译内容。

---

## 7. 共享核心机制

### 7.1 通用 Hook：`useCFPageAreas`

被 config / composite / pdaConfig 三个子模块共用，接管页面核心状态和操作：

| 返回值 | 说明 |
| --- | --- |
| `curBizAppName` | 当前接口服务名称 |
| `dictList` | 字典选项列表 |
| `modelApiList` | 模型可用接口列表 |
| `setAreaData(tabIndex, key, value)` | 更新指定 Tab 的区域数据 |
| `getAreaDataByType(areaType)` | 按区域类型筛选区域列表 |
| `onTabEdit(targetKey, action)` | Tab 新增/删除处理 |
| `saveConfig()` | 表单校验 + 保存整个页面配置 |

### 7.2 事件总线：`cfEmitter`

跨区域通信，基于 mitt 实现：

| 事件 | 触发时机 | 监听方 |
| --- | --- | --- |
| `areaDataChanged` | `setAreaData()` 调用时 | TAB_TABLE（监听 PAGE_FORM 的 modelId 变化实现主从联动） |
| `apiListChanged` | 模型接口列表加载完成 | 所有区域更新 api 下拉选项 |

### 7.3 模型字段同步

| 方式 | 函数 | 触发条件 |
| --- | --- | --- |
| 自动同步 | `watchModelId()` | 模型变更时，若表格为空则自动拉取字段 |
| 手动同步 | `syncModelFields()` | 点击 SyncBtn，将新字段插入表格头部 |
| 字段获取 | `getModelFields()` | 调用 `API.getModelFieldListAll`，映射为 `{field, title, required, ...}` |

同步策略：新字段插入表格头部，已有字段保留不覆盖。

### 7.4 字段格式转换（`fieldConverter`）

处理 hidden / disabled 字段在编辑态和存储态之间的格式转换：

| 方向 | 方法 | 格式 |
| --- | --- | --- |
| 加载（存储 → 编辑） | `toEdit()` | `{hiddenAdd: true, hiddenEdit: true}` → `['hiddenAdd', 'hiddenEdit']` |
| 保存（编辑 → 存储） | `toSave()` | `['hiddenAdd', 'hiddenEdit']` → `{hiddenAdd: true, hiddenEdit: true}` |

### 7.5 区域拖拽排序

利用 `@mts/hooks/web/useSortable` 对 Tabs 启用横向拖拽排序，`onEnd` 时通过 splice 重排 `tabPanes` 数组。

---

## 8. 源码目录参考

```
src/views/lowcode/containerConfig/
├── index.vue                     # 入口列表页（查看/新增/编辑/删除/预览/导入导出）
├── hook.ts                       # 共享核心逻辑（useCFPageAreas、AreaRenderer、cfEmitter）
├── README.md                     # 总体架构文档
│
├── config/                       # 标准页面配置（LIST_PAGE / PAGE_ITEM / PAGE_FORM）
│   ├── index.vue
│   ├── README.md                 # config 子模块详细文档
│   └── components/               # 8 个区域组件
│       ├── HeaderBtnsArea.vue
│       ├── DataSearchArea.vue
│       ├── DataTableArea.vue
│       ├── PageFormArea.vue
│       ├── PageModalArea.vue
│       └── TabTableArea.vue      # 最复杂，含主从联动
│
├── composite/                    # 组合页面配置（COMPOSITE_PAGE）
│   ├── index.vue
│   ├── README.md                 # composite 子模块详细文档
│   └── components/               # 7 个区域组件
│       ├── BaseFormArea.vue      # 被 config 复用
│       ├── BaseSearchArea.vue
│       ├── BaseTableArea.vue
│       ├── BaseCardArea.vue
│       ├── BaseBtnsArea.vue
│       ├── BaseModalArea.vue
│       └── PageModalArea.vue
│
├── pdaConfig/                    # PDA 端页面配置（PDA_PAGE）
│   ├── index.vue
│   └── components/               # 3 个区域组件
│
└── block/                        # 单区块页面配置（已废弃）
```

> 完整源码文档：`src/views/lowcode/containerConfig/README.md`（总体）、`config/README.md`、`composite/README.md`
