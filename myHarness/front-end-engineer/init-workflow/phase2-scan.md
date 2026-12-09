# Phase 2: 项目扫描与分析

> 返回主控: [../master.md](../master.md)
> 前置: Phase 1 完成（项目已确认）

---

## 目标

全面扫描前端项目代码，提取 6 个维度的关键信息，为 Phase 3 模板生成提供数据基础。

---

## 扫描维度与步骤

### Step 2.1: 技术栈识别

**扫描对象**: package.json、构建配置、框架配置

```bash
# 检查关键文件
cat package.json
cat vite.config.ts 2>/dev/null || cat webpack.config.js 2>/dev/null || cat next.config.js 2>/dev/null
cat tsconfig.json 2>/dev/null
cat .eslintrc* 2>/dev/null || cat eslint.config.* 2>/dev/null
```

**提取信息**:

| 维度 | 提取内容 | 扫描方法 |
|------|---------|---------|
| 框架 | React / Vue / Angular / Svelte | package.json dependencies |
| UI 库 | Ant Design / MUI / Element Plus / Tailwind 等 | dependencies |
| 状态管理 | Redux / Zustand / Pinia / Vuex / MobX | dependencies |
| 路由 | React Router / Vue Router / Next.js Routing | dependencies |
| 请求库 | Axios / Fetch / SWR / React Query | dependencies |
| 构建工具 | Vite / Webpack / Turbopack / esbuild | 配置文件 |
| 测试框架 | Jest / Vitest / Cypress / Playwright | devDependencies |
| CSS 方案 | CSS Modules / Styled-components / Tailwind / SCSS | 配置文件 + 代码 |
| 代码规范 | ESLint / Prettier / Stylelint | 配置文件 |
| 类型检查 | TypeScript / Flow | tsconfig / dependencies |
| 国际化 | i18next / vue-i18n / react-intl | dependencies |
| 图表库 | ECharts / Chart.js / D3 / Recharts | dependencies |

**输出格式**:

```markdown
### 技术栈清单

| 层次 | 技术 | 版本 | 用途 | 备注 |
|------|------|------|------|------|
| 框架 | React | 18.2.0 | UI 框架 | — |
| UI 库 | Ant Design | 5.12.0 | 组件库 | — |
| 状态管理 | Zustand | 4.4.7 | 全局状态 | — |
| ... | ... | ... | ... | ... |
```

---

### Step 2.2: 项目结构分析

**扫描对象**: 目录树、模块结构

```bash
# 获取项目目录结构（忽略依赖和构建产物）
find {target_dir}/src -type d \
  -not -path '*/node_modules/*' \
  -not -path '*/dist/*' \
  -not -path '*/build/*' \
  -not -path '*/.next/*' \
  | head -100
```

**分析要点**:

1. **目录组织**: pages / views / components / hooks / utils / services / stores
2. **路由结构**: 文件路由 vs 配置路由
3. **组件划分**: 原子组件 / 业务组件 / 页面组件
4. **资源管理**: 图片、字体、静态资源存放位置
5. **样式组织**: 全局样式 / 组件样式 / 主题变量

**输出格式**:

```markdown
### 项目目录结构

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
│   └── styles/         # 全局样式
├── public/             # 静态资源
└── ...
```

---

### Step 2.3: 组件架构提取

**扫描对象**: 组件文件（抽样 5-10 个代表性组件）

**分析方法**:

1. 找到基础 UI 组件，分析 Props 定义方式
2. 找到业务组件，分析数据获取和状态管理
3. 找到页面组件，分析布局组织方式
4. 找到 Hooks，分析逻辑复用模式

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| 组件分层 | 基础组件 / 业务组件 / 页面组件 |
| Props 设计 | TypeScript 接口定义 / 默认值处理 |
| 状态管理 | useState / useReducer / 外部 Store |
| 数据获取 | useEffect / React Query / SWR |
| 事件处理 | 回调函数命名 / 事件冒泡处理 |
| 副作用管理 | useEffect 依赖 / 清理函数 |
| 组件复用 | HOC / Render Props / Hooks 抽取 |
| 性能优化 | memo / useMemo / useCallback |

**抽样方法**: 从 components、pages、hooks 各选取 2-3 个有代表性的文件精读。

---

### Step 2.4: 样式方案发现

**扫描对象**: 样式文件、主题配置

**提取要点**:

| 维度 | 关注内容 |
|------|---------|
| CSS 方案 | CSS Modules / Styled-components / Tailwind / SCSS |
| 主题系统 | CSS 变量 / Theme Provider / Design Token |
| 响应式 | 断点定义 / 媒体查询 / 移动端适配 |
| 动画 | 过渡效果 / 动画库 / Framer Motion |
| 图标 | SVG 组件 / Icon Font / 图标库 |
| 字体 | 字体加载 / 自定义字体 |

---

### Step 2.5: 构建与部署分析

**扫描对象**: 构建配置、环境变量、CI/CD 配置

```bash
# 检查构建和部署相关文件
ls {target_dir}/.env* 2>/dev/null
ls {target_dir}/.github/workflows/ 2>/dev/null
ls {target_dir}/.gitlab-ci.yml 2>/dev/null
ls {target_dir}/Dockerfile 2>/dev/null
ls {target_dir}/vercel.json 2>/dev/null
ls {target_dir}/netlify.toml 2>/dev/null
```

**提取要点**:
- 构建命令（npm run build / yarn build）
- 开发命令（npm run dev）
- 测试命令（npm run test）
- 环境变量配置方式（.env / VITE_* / REACT_APP_*）
- 部署平台（Vercel / Netlify / 自建）
- CI/CD 流水线阶段

---

### Step 2.6: Git 工作流分析

**扫描对象**: Git 分支、Commit 历史、标签

```bash
# 分支信息
git branch -a                          # 所有分支
git log --oneline -20                  # 最近 20 条提交
git tag                                # 标签列表

# Commit 消息模式分析
git log --format="%s" -50              # 最近 50 条提交消息
```

**提取要点**:
- 分支策略（Gitflow / GitHub Flow / Trunk-based）
- Commit 消息格式（Conventional Commits / 自定义）
- 发布流程（Tag / Release 分支）
- 多人协作模式

---

## 分析结果汇总

Phase 2 结束后，输出结构化的分析摘要：

```markdown
## 项目分析摘要

### 基本信息
- 项目名称: {name}
- 框架: {framework} {version}
- UI 库: {ui_library}
- 状态管理: {state_management}
- 构建工具: {build_tool}

### 架构概要
- 目录结构: {structure_pattern}
- 组件分层: {component_layers}
- 路由方式: {routing_approach}
- 样式方案: {styling_approach}

### 编码特征
- 语言: TypeScript / JavaScript
- 代码规范: {linter} + {formatter}
- 测试框架: {test_framework}

### 关键发现
1. {发现1}
2. {发现2}
3. {发现3}

### 待确认项
- [ ] {需要用户确认的信息1}
- [ ] {需要用户确认的信息2}
```

**如有关键不确定项，在此暂停询问用户后继续。**

---

## 注意事项

1. **性能优先**: 大项目不要逐文件扫描，用抽样 + 关键文件定位
2. **尊重现状**: 分析项目实际模式，不强推特定架构或规范
3. **标记不确定**: 无法确定的信息标记为 `{待确认}`，Phase 3 中保留占位符
4. **保留证据**: 关键结论标注来源文件路径，便于用户验证
