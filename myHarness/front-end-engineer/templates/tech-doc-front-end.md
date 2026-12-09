# {REQ-ID} 技术方案

> 需求标题: {需求标题} 端类型: {PC / PAD / PDA} 作者: {知识库作者} 设计人: Claude (前端工程师) 设计日期: {date}

---

## 概述

| 项 | 值 |
| --- | --- |
| 需求 ID | {REQ-ID} |
| 作者 | {知识库作者} |
| 需求标题 | {title} |
| 端类型 | {PC / PAD / PDA} |
| 关联 Gap 分析 | `workflow/{REQ-ID}-gap-analysis.md` |

### 方案摘要

{一段话概述技术方案的核心思路}

---

## 组件设计

### 组件树

```
{PageName}Page
├── {Header}
│   ├── {Logo}
│   └── {Navigation}
├── {MainContent}
│   ├── {ComponentA}
│   └── {ComponentB}
│       ├── {SubComponent1}
│       └── {SubComponent2}
└── {Footer}
```

### 组件清单

| 组件名 | 类型 | 路径 | 说明 | Props 概要 |
| --- | --- | --- | --- | --- |
| {ComponentName} | 页面/业务/UI | `src/...` | {说明} | `{props}` |

### Props 设计

```tsx
// {ComponentName}
interface {ComponentName}Props {
  /** {属性说明} */
  {prop1}: {type};
  /** {属性说明} */
  {prop2}?: {type};
}
```

---

## 状态管理

| 状态 | 类型 | 管理方式 | 作用域 | 说明 |
| --- | --- | --- | --- | --- |
| {stateName} | 局部/全局/API缓存 | useState/Store/Query | {组件/页面} | {说明} |

### 状态流转

```
用户操作 → Component Action → State Update → UI Re-render
```

---

## 路由设计

| 路径 | 组件 | 权限 | 懒加载 | 说明 |
| --- | --- | --- | --- | --- |
| `/{path}` | {PageComponent} | {权限要求} | 是/否 | {说明} |

### 路由参数

| 路由 | 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- | --- |
| `/{path}/:id` | `id` | `string` | 是 | {说明} |

---

## 样式方案

### 端类型适配

| 维度 | 方案 |
| --- | --- |
| 布局 | {Grid / 响应式 / 单列流式} |
| 断点 | {断点定义} |
| 交互 | {hover / tap} |
| 动画 | {方案} |

### 设计 Token 使用

| Token | 值 | 用途 |
| --- | --- | --- |
| `{tokenName}` | `{value}` | {用途} |

---

## API 对接

| 接口 | 方法 | 路径 | 请求参数 | 响应类型 | 说明 |
| --- | --- | --- | --- | --- | --- |
| {接口名} | GET/POST/PUT/DELETE | `/{path}` | `{params}` | `{response}` | {说明} |

### 数据转换

```tsx
// API 响应 → 前端类型
interface {EntityName} {
  id: string;
  {field}: {type};
}

// 转换逻辑
const transformResponse = (apiData: Api{EntityName}): {EntityName} => ({
  id: apiData.id,
  {field}: apiData.{field},
});
```

### 错误处理

| 错误类型 | 处理方式 | 用户提示 |
| --- | --- | --- |
| 网络错误 | 重试 + 提示 | {提示文案} |
| 业务错误 | 展示错误信息 | {提示文案} |
| 权限错误 | 跳转登录 | {提示文案} |

---

## 端类型适配方案

| 维度 | 当前项目（{PC/PAD/PDA}）方案 |
| --- | --- |
| 布局实现 | {具体实现方式} |
| 交互实现 | {具体实现方式} |
| 性能优化 | {具体优化策略} |
| 降级策略 | {弱设备/弱网降级方案} |

---

## 低代码平台配置

> 需求涉及低代码平台时填写。列出所有需要操作的多语言 Key 和页面配置，明确操作类型和端类型。 端类型从 `01-project-info.md` 项目概述中获取。

### 多语言翻译清单

| ID | i18n Key | 中文内容 | 英文内容 | 操作 | 端类型 | 来源 |
| --- | --- | --- | --- | --- | --- | --- |
| ML-001 | {c.xxxxxxxx} | {中文} | {英文} | 复用/新增/修改 | {PC/PAD/PDA} | {需求描述/页面位置} |

**强制规范**:

- **复用**: 调用 `lowcode_save_multi_language` 前先查重，已有相同翻译则复用 Key
- **新增**: 调用 `lowcode_save_multi_language` 新建，必须带 `client_type`（从 01-project-info.md 获取）
- **修改**: 调用 `lowcode_save_multi_language` 更新已有 Key 的翻译
- **查重范围**: 当前端类型 + 全局

### 低代码页面配置清单（仅 PC/PAD）

| ID | 页面编码 | 操作 | 端类型 | 变更内容 | 来源 |
| --- | --- | --- | --- | --- | --- |
| FC-001 | {CFxxxxxx} | 复用/新增/修改 | {PC/PAD} | {区域/字段/按钮变更说明} | {需求描述} |

**强制规范**:

- **复用**: 页面配置已存在且满足需求，记录编码备查
- **新增**: 调用 `lowcode_save_page_config` 创建新页面
- **修改**: 调用 `lowcode_update_page_config` 或 `lowcode_save_page_area` 调整配置

---

## 非功能需求

| 维度 | 要求 | 方案 |
| --- | --- | --- |
| 性能 | {要求} | {方案} |
| 可访问性 | {要求} | {方案} |
| 浏览器兼容 | {要求} | {方案} |
| 国际化 | {要求} | {方案} |

---

## 待确认项

- [ ] {待确认事项1}
- [ ] {待确认事项2}

---

## 变更记录

| 日期 | 变更内容 | 变更人 |
| --- | --- | --- |
| {date} | 初始版本 | Claude |

---

## 审核记录

| 日期 | 审核人 | 结论 | 备注 |
| --- | --- | --- | --- |
| {date} | {name} | {通过/需修改} | {备注} |

---

## 上传记录

| 日期 | 上传目标 | 标签 | 状态 |
| --- | --- | --- | --- |
| {date} | {知识库路径} | {tags} | {成功/失败} |
