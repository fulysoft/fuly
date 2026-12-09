# 02 - 技术栈

> 返回主入口: [CLAUDE.md](../CLAUDE.md)

---

## 项目服务信息

| 项 | 值 |
|----|-----|
| 主服务名称 | `{server_name}` |

> **必须向用户确认主服务名称**（如 `ims-pad`、`ims-web`）。该名称用于知识库文件命名（`{REQ-ID}_gap-analysis-front-end_{server_name}_v1.0.md`），不可用项目名（package.json 的 name）代替。

---

## 核心依赖

| 层次 | 技术 | 版本 | 用途 | 备注 |
|------|------|------|------|------|
| 框架 | {React/Vue/Angular} | {version} | UI 框架 | — |
| UI 库 | {Ant Design/MUI/Element} | {version} | 组件库 | — |
| 状态管理 | {Zustand/Pinia/Redux} | {version} | 全局状态 | — |
| 路由 | {React Router/Vue Router} | {version} | 页面路由 | — |
| 请求库 | {Axios/SWR/React Query} | {version} | HTTP 请求 | — |
| ... | ... | ... | ... | ... |

---

## 开发依赖

| 技术 | 版本 | 用途 | 配置位置 |
|------|------|------|----------|
| TypeScript | {version} | 类型检查 | tsconfig.json |
| Vite | {version} | 构建工具 | vite.config.ts |
| ESLint | {version} | 代码检查 | eslint.config.* |
| Prettier | {version} | 代码格式化 | .prettierrc |
| {测试框架} | {version} | 单元测试 | {配置位置} |
| ... | ... | ... | ... |

---

## 关键配置

### 构建配置 (vite.config.ts / webpack.config.js)

```typescript
// {关键配置摘要}
```

### TypeScript 配置 (tsconfig.json)

```json
// {关键配置摘要}
```

---

## 环境变量

| 变量名 | 说明 | 示例值 |
|--------|------|--------|
| `VITE_API_BASE_URL` | API 基础地址 | `http://localhost:3000` |
| `VITE_APP_TITLE` | 应用标题 | `{应用名}` |
| {变量名} | {说明} | {示例值} |

---

## 命令

| 命令 | 用途 |
|------|------|
| `npm run dev` | 启动开发服务器 |
| `npm run build` | 构建生产版本 |
| `npm run preview` | 预览生产构建 |
| `npm run test` | 运行单元测试 |
| `npm run lint` | 代码检查 |
| `npm run format` | 代码格式化 |

---

## 目录结构

```
{project}/
├── src/
│   ├── components/     # 公共组件
│   │   ├── ui/         # 基础 UI 组件
│   │   └── business/   # 业务组件
│   ├── pages/          # 页面组件
│   ├── hooks/          # 自定义 Hooks
│   ├── stores/         # 状态管理
│   ├── services/       # API 请求
│   ├── utils/          # 工具函数
│   ├── types/          # TypeScript 类型
│   ├── styles/         # 全局样式
│   ├── assets/         # 静态资源
│   └── App.tsx         # 根组件
├── public/             # 静态资源（不经过构建）
├── package.json
├── tsconfig.json
└── vite.config.ts
```
