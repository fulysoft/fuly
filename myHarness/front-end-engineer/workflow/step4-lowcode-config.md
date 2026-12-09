# Step 4: 低代码平台配置

> 返回主控: [master.md](../master.md) 前置: [Step 3: 任务拆解](step3-task-breakdown.md) 完成 📱 端类型: 查阅 CLAUDE.md `<!-- fuly-harness:device-profile -->` 区块

---

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
| --- | --- | --- |
| Step 3 产出 | 任务拆分文档（含 lowcode 任务清单） | `workflow/{REQ-ID}-task-breakdown.md` |
| Step 2 产出 | 技术方案文档（含低代码页面设计、多语言 Key 清单） | `workflow/{REQ-ID}-tech-doc.md` |
| 项目文档 | 低代码平台使用指南 | `.claude/LOWCODE.md` |

### 本阶段产出

| 产物 | 路径 | 用途 |
| --- | --- | --- |
| 低代码平台页面配置 | 低代码平台（远端） | 筛选区、表格、卡片、按钮等配置 |
| 多语言翻译 | 低代码平台（远端） | 所有区域字段的"显示名称"对应的翻译 |

### 传递给下一阶段的关键信息

- 新建页面的 FC 编码（pageCode，由平台返回）
- 已配置的字段清单和列定义
- 多语言 Key 与翻译对照

### 📌 上下文清理

进入 Step 5 时，可释放：
- 低代码平台 API 交互细节（保留 FC 编码和配置结论）

---

## 目标

按任务拆分文档中的 lowcode 类型任务，在低代码平台上完成**多语言翻译**和**页面配置**，为 Step 5 编码阶段提供 FC 编码和配置基础。

> ⚠️ **本步骤仅针对任务拆分中存在 `lowcode` 类型任务的需求执行。** 如无 lowcode 任务，直接跳到 Step 5。

---

## 输入

1. 任务拆分文档中的 lowcode 任务清单
2. 技术方案中的多语言 Key 清单和区域配置方案
3. `.claude/LOWCODE.md`（低代码平台使用指南）

---

## 执行步骤

### Step 4.1: 确认 lowcode 任务

读取任务拆分文档，提取所有 `lowcode` 类型任务：

```bash
cat workflow/{REQ-ID}-task-breakdown.md
```

如无 lowcode 类型任务 → **跳过本步骤，直接进入 Step 5**。

如有 lowcode 任务 → 确认 lowcode MCP 可用：

```
调用工具：lowcode_ping()
```

如认证失败 → 向用户索要账号密码，调用 `lowcode_login(username, password)`。

---

### Step 4.2: 获取业务模块

如需新建页面（LC-001），先获取可选业务模块：

```
调用工具：lowcode_get_usable_data_modules()
```

向用户展示模块列表，确认 `dataModuleId`。

---

### Step 4.3: 收集多语言 Key（从 Step 3 结果）

从任务拆分文档和技术方案中，扫描**所有 3 种区域类型**的"显示名称"字段，提取全部 lanKey：

| 区域类型 | 代码 | 多语言 Key 位置 |
| --- | --- | --- |
| **基础表单** | `BASE_SEARCH` / `BASE_FORM` | 筛选字段的 label |
| **基础表格** | `BASE_TABLE` | 列标题（title） |
| **基础卡片** | `BASE_CARD` | 卡片字段标题 |

汇总为待处理清单：

```
多语言 Key 清单（从 Step 3 结果提取）:
  BASE_SEARCH:
    • c.260722010 → 日期范围
    • c.260722011 → 衣架号
  BASE_TABLE:
    • c.260722001 → 修改时间
    • c.260722002 → 生产订单号
    • m.25090030 → 款号
  BASE_CARD:
    • c.260722020 → 基础信息
    • c.260722021 → 修改详情
```

---

### Step 4.4: 批量创建/复用多语言翻译

对 Step 4.3 收集的每个 lanKey，调用写入工具：

```
调用工具：lowcode_save_multi_language(
  lan_key="c.260722001",
  zh_cn="修改时间"
)
```

> **不需要传 `client_type`**——工具会自动从 `.claude/project-info/01-project-info.md` 读取端类型。
>
> 工具内部执行逻辑： 1. 查重：调两次 `listByZhCn`（当前端 + global），任一命中则复用 2. 未命中：新建记录（带 clientType）

逐个处理，汇总结果：

```
多语言翻译配置结果:
  BASE_SEARCH:
    • c.260722010 → "日期范围" ✅ 已创建
    • c.260722011 → "衣架号" ✅ 已复用（已有相同翻译）
  BASE_TABLE:
    • c.260722001 → "修改时间" ✅ 已创建
    • c.260722002 → "生产订单号" ✅ 已创建
    • m.25090030 → "款号" ✅ 已复用（全局已有）
  BASE_CARD:
    • c.260722020 → "基础信息" ✅ 已创建
    • c.260722021 → "修改详情" ✅ 已创建
  共 {N} 个 Key，创建 {X} 个，复用 {Y} 个
```

---

### Step 4.5: 创建页面配置

所有多语言翻译就绪后，创建页面配置。**所有区域的字段"显示名称"直接填 lanKey。**

#### 新建页面

参照 `.claude/LOWCODE.md` 的模板选择指南，按技术方案中的设计创建页面：

```
调用工具：lowcode_save_page_config(
  page_title="{页面标题}",
  data_module_id="{业务模块ID}",
  area_param_list=[
    {
      "areaCode": "RECORD_SEARCH",
      "areaName": "基础",
      "areaType": "BASE_SEARCH",
      "fields": [
        {"fieldName": "date", "title": "c.260722010", "component": "RangePicker"},
        {"fieldName": "rackNo", "title": "c.260722011", "component": "VirtualInput"}
      ]
    },
    {
      "areaCode": "RECORD_TABLE",
      "areaName": "基础表格",
      "areaType": "BASE_TABLE",
      "columns": [
        {"fieldName": "createTime", "title": "c.260722001", "width": 160, "standbyEnable": false},
        {"fieldName": "productionOrderCode", "title": "c.260722002", "width": 140, "standbyEnable": false},
        {"fieldName": "styleCode", "title": "m.25090030", "width": 120, "standbyEnable": false}
      ]
    },
    {
      "areaCode": "RECORD_CARD",
      "areaName": "基础卡片",
      "areaType": "BASE_CARD",
      "fields": [
        {"fieldName": "basicInfo", "title": "c.260722020"},
        {"fieldName": "modifyDetail", "title": "c.260722021"}
      ]
    }
  ],
  template="{模板类型}"
)
```

> `client_type` 不传则自动从 `.claude/project-info/01-project-info.md` 读取。

**3 种区域类型都必须包含**：

- `BASE_SEARCH`：筛选字段（字段名 + 标题 lanKey + 组件类型）
- `BASE_TABLE`：列定义（字段名 + 标题 lanKey + 宽度 + 是否备用列）
- `BASE_CARD`：卡片字段（字段名 + 标题 lanKey）

创建成功后，**记录返回的 pageCode**（如 `CF260722001`），填入薄壳组件中。

#### 修改已有页面

先查询现有配置：

```
调用工具：lowcode_get_page_config(page_code="{FC编码}")
```

基于现有配置设计修改方案，向用户确认后执行：

```
调用工具：lowcode_update_page_config(page_code="...", area_param_list=[...])
```

或按区域操作：

```
调用工具：lowcode_save_page_area(page_code="...", area_code="...", area_param={...})
```

修改后验证：

```
调用工具：lowcode_get_page_config(page_code="{FC编码}")
```

---

### Step 4.6: 验证

```
调用工具：lowcode_get_page_config(page_code="{FC编码}")
```

确认：
- [ ] 所有区域已创建（BASE_SEARCH / BASE_TABLE / BASE_CARD）
- [ ] 所有字段的 title 已填入正确的 lanKey
- [ ] 备用列 `standbyEnable` 设置正确

抽样验证多语言翻译：

```
调用工具：lowcode_get_multi_language(lan_key="c.260722001")
```

确认返回的 `zh_CN` 值与预期一致。

---

### Step 4.7: 汇总记录

```
═══════════════════════════════════════════════════
  低代码平台配置完成
═══════════════════════════════════════════════════

页面配置:
  • 页面标题: {pageTitle}
  • FC 编码: {pageCode}
  • 模板类型: {template}
  • 区域: BASE_SEARCH({N}字段) + BASE_TABLE({N}列) + BASE_CARD({N}字段)

多语言:
  • BASE_SEARCH: {N} 个 Key（创建 {X}，复用 {Y}）
  • BASE_TABLE: {N} 个 Key（创建 {X}，复用 {Y}）
  • BASE_CARD: {N} 个 Key（创建 {X}，复用 {Y}）
  • 合计: {N} 个 Key

备用列:
  • {列名}: standbyEnable = true

═══════════════════════════════════════════════════
```

**FC 编码必须记录到任务拆分文档**，供 Step 5 薄壳组件开发使用。

---

## 产出物

| 产物 | 说明 |
| --- | --- |
| 低代码页面配置 | 在平台上创建/更新，含 BASE_SEARCH + BASE_TABLE + BASE_CARD + BASE_BUTTON |
| FC 编码（pageCode） | 新建页面由平台返回，记录到任务拆分文档 |
| 多语言翻译 | 所有区域的"显示名称"对应的翻译，通过 `lowcode_save_multi_language` 配置 |

---

## 完成标志

- [ ] 所有 lowcode 类型任务已执行
- [ ] 页面配置已在低代码平台创建/更新（含所有 3 种区域类型）
- [ ] FC 编码已获取并记录
- [ ] 所有区域的多语言 Key 已通过 `lowcode_save_multi_language` 配置并验证
- [ ] 备用列已配置（如有需要）
- [ ] 配置结果已验证（`lowcode_get_page_config` 确认）

---

## 注意事项

1. **LOWCODE.md 优先**：操作低代码平台前，先阅读 `.claude/LOWCODE.md` 了解模板类型、区域配置和 JSON 结构
2. **先多语言后页面**：必须先完成所有多语言翻译，再创建页面配置。页面配置中字段 title 直接填 lanKey
3. **3 种区域全覆盖**：BASE_SEARCH、BASE_TABLE、BASE_CARD 中的"显示名称"都要回填 lanKey
4. **写入前必须确认**：`lowcode_save_page_config` 和 `lowcode_update_page_config` 是写入操作，必须先向用户展示操作摘要并获得确认
5. **FC 编码传递**：新建页面后必须将 pageCode 记录到任务拆分文档，Step 5 薄壳组件需要这个编码
6. **验证闭环**：每次写入后用 `lowcode_get_page_config` 验证页面配置结果，用 `lowcode_get_multi_language` 验证翻译写入结果

---

## 异常处理

### lowcode MCP 未登录

```
低代码平台未登录，无法执行页面配置操作。
请提供账号密码，调用 lowcode_login 后重试。
```

### 业务模块不存在

```
未找到匹配的业务模块。请确认：
  1. 后端是否已创建对应的数据模块
  2. 业务模块名称是否正确
```

### 页面配置创建失败

```
页面配置创建失败：{错误信息}

常见原因：
  1. dataModuleId 无效 → 重新调用 lowcode_get_usable_data_modules()
  2. 模板类型与端类型不匹配 → 参照 LOWCODE.md §1 模板选择指南
  3. 区域配置格式错误 → 参照 LOWCODE.md §3 页面配置 JSON 结构
```

---

→ **Step 4 已完成** → 进入 [Step 5: Coding](step5-coding.md)
