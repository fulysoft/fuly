# Step 6: Lint & Build

> 返回主控: [master.md](../master.md) 前置: [Step 5: Coding](step5-coding.md) 完成 📱 端类型: 查阅 CLAUDE.md `<!-- fuly-harness:device-profile -->` 区块

---

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
| --- | --- | --- |
| Step 5 产出 | 已编写的源代码 | `src/` 下对应文件 |
| Step 5 产出 | 自测要点、已知限制 | Step 5 上下文交接信息 |
| 端类型配置 | 布局规范、交互模式、性能重点 | CLAUDE.md `<!-- fuly-harness:device-profile -->` |

### 本阶段产出

| 产物 | 路径 | 用途 |
| --- | --- | --- |
| Lint 检查报告 | 终端输出 | ESLint / Stylelint / TSLint 检查结果 |
| 构建产物 | `dist/` | 生产构建产物 |
| 检查报告 | 终端输出 | 类型/构建结果 |

### 传递给下一阶段的关键信息

- Lint 是否全部通过
- 构建是否通过
- 发现的问题及修复情况
- 构建产物路径

### 📌 上下文清理

进入 Step 6 时，可释放：
- 具体代码实现细节（保留变更文件清单）

---

## 目标

对 Step 5 产出的代码执行 **Lint 检查**（ESLint、Stylelint、TSLint）和**生产构建**，确保代码规范达标、项目能编译通过、产物完整。

---

## 输入

1. Step 5 产出的源代码
2. 项目构建配置（`vite.config.ts` / `tsconfig.json` 等）
3. 项目 Lint 配置（`.eslintrc*` / `.stylelintrc*` / `tslint.json` 等）
4. 端类型配置

---

## 执行步骤

### Step 6.1: 类型检查

```bash
# TypeScript 类型检查（不生成文件）
npx tsc --noEmit
```

如有类型错误，记录并修复后重新检查。

### Step 6.2: Lint 检查

Lint 检查按以下顺序执行，**全部通过后才进入构建阶段**：

#### 6.2.1 ESLint（JavaScript / TypeScript 代码规范）

```bash
# ESLint 检查（JS/TS/TSX/JSX 文件）
npm run lint

# 自动修复可修复的问题
npm run lint -- --fix
```

> 如果项目使用 `eslint` 但未配置 npm script： ```bash npx eslint "src/**/*.{ts,tsx,js,jsx}" ```

#### 6.2.2 Stylelint（样式文件规范）

```bash
# Stylelint 检查（CSS/SCSS/Less 文件）
npm run stylelint

# 自动修复可修复的问题
npm run stylelint -- --fix
```

> 如果项目未配置 npm script： ```bash npx stylelint "src/**/*.{css,scss,less}" ```

#### 6.2.3 TSLint（旧项目兼容）

```bash
# TSLint 检查（仅当项目使用 tslint 时执行）
npm run tslint

# 自动修复可修复的问题
npm run tslint -- --fix
```

> ⚠️ **TSLint 已废弃**，仅当项目尚未迁移到 ESLint 时使用。如果项目同时存在 `tslint.json` 和 `.eslintrc*`，**优先使用 ESLint**。
>
> 如果项目未配置 npm script： ```bash npx tslint -c tslint.json "src/**/*.{ts,tsx}" ```

### Step 6.3: 生产构建

```bash
npm run build
```

构建完成后确认产物目录完整。

### Step 6.4: 构建产物验证

```bash
# 确认产物目录存在且非空
ls -la dist/

# 检查入口文件
ls dist/index.html dist/assets/*.js dist/assets/*.css
```

确认产物包含：
- `index.html`
- JS 入口文件
- CSS 文件（如有）

### Step 6.5: 性能验证

```bash
# 检查产物体积
ls -lh dist/assets/*.js | sort -k5 -h

# 如有 Lighthouse CI
npx lighthouse-ci --collect --assert
```

| 检查项 | 指标 | 阈值参考 |
| --- | --- | --- |
| JS 单文件体积 | 单 chunk ≤ 250KB（gzip 后） | 超过需拆分或按需加载 |
| 首屏 LCP | ≤ 2.5s（PC）/ ≤ 3.0s（PAD/PDA） | 超出需优化关键资源 |
| CLS | ≤ 0.1 | 超出需排查布局偏移 |
| TBT | ≤ 200ms | 超出需拆分长任务 |

> 性能阈值根据端类型调整：PDA 要求更严格的包体积和加载时间。

### Step 6.6: 可访问性（a11y）与响应式验证

```bash
# Lighthouse a11y 审计
npx lighthouse dist/index.html --category=accessibility --chrome-flags="--headless"

# 或使用 axe-core
npx axe-cli dist/index.html
```

| 检查项 | 验证方式 |
| --- | --- |
| a11y 评分 | Lighthouse Accessibility ≥ 90 |
| 语义化标签 | 页面使用正确的 heading 层级、 landmark 区域 |
| 颜色对比度 | 文本对比度 ≥ 4.5:1（AA 级） |
| 触摸目标尺寸 | PAD ≥ 44px、PDA ≥ 48px |
| 响应式断点 | 在 PC（1280px）、PAD（768px）、PDA（375px）视口下检查布局 |

```bash
# 响应式验证（如有 Playwright）
# 在各视口尺寸下截图对比
npx playwright screenshot --viewport-size="1280,800" http://localhost:3000 pc.png
npx playwright screenshot --viewport-size="768,1024" http://localhost:3000 pad.png
npx playwright screenshot --viewport-size="375,812" http://localhost:3000 pda.png
```

### Step 6.7: 问题处理

```
发现问题：
  • {错误类型}: {文件} — {错误描述}

处理：
  1. 类型错误 → 返回 Step 5 修复类型定义
  2. ESLint 错误 → 直接修复（不改变逻辑）
  3. Stylelint 错误 → 直接修复样式代码
  4. TSLint 错误 → 直接修复（不改变逻辑）
  5. 构建失败 → 检查配置和依赖
  6. 修复后重新执行 Step 6.1-6.3
```

---

## 产出物

| 产物 | 说明 |
| --- | --- |
| Lint 检查全部通过 | ESLint / Stylelint / TSLint 无错误 |
| `dist/` 构建产物 | 生产构建输出 |
| 类型/构建检查通过 | 终端输出无错误 |

---

## 完成标志

- [ ] TypeScript 类型检查无错误
- [ ] **ESLint 检查无错误**
- [ ] **Stylelint 检查无错误**
- [ ] **TSLint 检查无错误**（如项目使用 TSLint）
- [ ] `npm run build` 构建成功
- [ ] `dist/` 产物完整（含 index.html、JS、CSS）
- [ ] 产物体积在合理范围（单 chunk ≤ 250KB gzip）
- [ ] 性能指标达标（LCP / CLS / TBT 在阈值内）
- [ ] Lighthouse Accessibility 评分 ≥ 90
- [ ] 响应式断点验证通过（PC / PAD / PDA 视口布局正常）
- [ ] 构建过程中发现的问题已修复

---

## 注意事项

1. **增量检查**: 如果 Step 5 开发过程中已持续做类型和 Lint 检查，此步骤侧重最终确认
2. **不改变逻辑**: 此步骤只做检查和构建，不修改业务逻辑；如需修改逻辑，返回 Step 5
3. **端类型产物**: 如有多端构建配置，分别构建并验证
4. **Lint 工具优先级**: 如项目同时存在 TSLint 和 ESLint 配置，优先使用 ESLint（TSLint 已废弃）

---

## 异常处理

### 构建失败但本地无错误

```
本地 tsc --noEmit 和 lint 均通过，但 npm run build 失败。

排查：
  1. 检查构建配置（vite.config.ts）是否有环境相关设置
  2. 检查是否有仅在生产模式下触发的错误
  3. 清理缓存后重试: rm -rf node_modules/.vite && npm run build
```

### 依赖缺失

```
以下依赖未安装：
  • {package}

处理：
  1. npm install {package}
  2. 通知用户确认（涉及新依赖）
  3. 重新执行构建
```

### Lint 工具未配置

```
项目缺少 Lint 配置：
  • ESLint: 未找到 .eslintrc* 或 eslint.config.*
  • Stylelint: 未找到 .stylelintrc* 或 stylelint.config.*
  • TSLint: 未找到 tslint.json

处理：
  1. 确认项目中是否已安装对应工具（检查 package.json）
  2. 如未安装，询问用户是否需要初始化 Lint 配置
  3. 跳过未配置的 Lint 工具，在产出中注明
```

---

→ **Step 6 已完成** → 进入 [Step 7: Submit MR](step7-submit-mr.md)
