# Step 5: Coding

> 返回主控: [master.md](../master.md) 前置: [Step 4: 低代码平台配置](step4-lowcode-config.md) 完成（如无 lowcode 任务则为 Step 3 完成） 📱 端类型: 查阅 CLAUDE.md `<!-- fuly-harness:device-profile -->` 区块

---

## 上下文交接

### 本阶段输入

| 来源 | 内容 | 获取方式 |
| --- | --- | --- |
| Step 4 产出 | FC 编码（pageCode）、低代码页面配置结果 | `workflow/{REQ-ID}-task-breakdown.md` 中记录 |
| Step 3 产出 | 任务拆分文档 | `workflow/{REQ-ID}-task-breakdown.md` |
| Step 2 产出 | 技术方案文档 | `workflow/{REQ-ID}-tech-doc.md` |
| 编码约定 | 代码模板、硬性规则 | `04-coding-conventions.md` |
| 端类型配置 | 布局规范、交互模式、性能重点 | CLAUDE.md `<!-- fuly-harness:device-profile -->` |

### 本阶段产出

| 产物 | 路径 | 用途 |
| --- | --- | --- |
| 源代码 | `src/` 下对应文件 | 功能实现 |
| 类型定义 | `src/types/` 下对应文件 | TypeScript 类型 |

### 传递给下一阶段的关键信息

- 已实现的代码文件清单
- 自测要点
- 已知限制或待优化项

### 📌 上下文清理

进入 Step 5 时，可释放：
- 任务拆分文档的详细描述（保留任务清单）
- 技术方案的备选方案

---

## 目标

按任务拆分文档和技术方案，逐一完成编码开发。

---

## 输入

1. 任务拆分文档（`workflow/{REQ-ID}-task-breakdown.md`）
2. 技术方案文档（`workflow/{REQ-ID}-tech-doc.md`）
3. 编码约定（`04-coding-conventions.md`）
4. 端类型配置

---

## 执行步骤

### Step 5.0: 准备工作环境与分支校验

> 📌 分支策略见 `.claude/project-info/03-git-workflow.md`。

**校验迭代工作分支是否存在，不存在则从最源头基础分支创建并推送远端**：

```bash
# 1. 拉取最新远端状态
git fetch origin

# 2. 校验迭代工作分支是否存在（本地或远端）
#    不存在 → 从最源头基础分支 checkout 并推送到远端
if ! git rev-parse --verify {integration_branch} >/dev/null 2>&1 && \
   ! git rev-parse --verify origin/{integration_branch} >/dev/null 2>&1; then
  echo "迭代工作分支不存在，从 {base_branch} 创建..."
  git checkout -b {integration_branch} origin/{base_branch}
  git push -u origin {integration_branch}
else
  git checkout {integration_branch}
  git pull origin {integration_branch}
fi

# 3. 从迭代工作分支创建个人研发分支
git checkout -b feature/{iteration}/{req-id}-{user}-{desc}
```

> ⚠️ **强制门禁**：迭代工作分支不存在时，**必须**从 `{base_branch}` 创建并 `git push -u origin` 推送到远端，不得跳过推送步骤。

**准备工作**：
- 确认本地构建通过：`npm run build` 或对应命令
- 同步 Harness 模板到当前分支

### Step 5.1: 确认开发顺序

按任务拆分文档的依赖关系，确定开发顺序：

```
推荐开发顺序：
  1. config → 2. service → 3. hook → 4. component → 5. page → 6. style → 7. test
```

优先开发底层依赖（service、hook），再开发上层组件和页面。

### Step 5.2: 逐任务开发

每个任务按以下流程执行：

```
对于任务 {TASK-ID}: {任务名}
  1. 阅读技术方案中对应的设计
  2. 查阅编码约定中的代码模板
  3. 确认端类型约束（布局/交互/性能）
  4. 编写代码
  5. 自查硬性规则
  6. 标记任务完成
```

### Step 5.3: 编码规范检查

每个文件完成后，自查：

**通用规则**:

- [ ] 使用函数式组件，不用 Class 组件
- [ ] Props 定义使用 `interface`
- [ ] 类型导入使用 `import type`
- [ ] 无 `any` 类型
- [ ] 异步操作处理了 loading/error 状态

**端类型适配**:

- [ ] 布局符合端类型规范（PC=Grid / PAD=响应式 / PDA=单列）
- [ ] 交互模式正确（PC=hover / PAD+PDA=tap）
- [ ] 触摸目标尺寸满足要求（PAD≥44px / PDA≥48px）

**样式规范**:

- [ ] 使用项目统一的 CSS 方案
- [ ] 颜色/字体/间距使用设计 Token
- [ ] 响应式断点与项目一致

### Step 5.4: 实时构建检查

```bash
# 类型检查
npx tsc --noEmit

# Lint 检查
npx eslint src/{changed_files}

# 样式检查（如有 Stylelint）
npx stylelint "src/**/*.{css,scss,less}"
```

### Step 5.5: 增量提交代码

按任务类型**分层提交**，每个层次一个 commit，便于审查和回滚：

```
推荐提交顺序和 scope 命名：
  1. feat(config): 配置文件变更
  2. feat(service): API 请求层
  3. feat(hook): 自定义 Hooks
  4. feat(component): 组件（UI 组件 → 业务组件）
  5. feat(page): 页面组件
  6. feat(style): 样式文件
  7. test: 测试用例
```

每个 commit 遵循以下原则：
- **一个 commit 只做一件事**：不要混合多个无关变更
- **commit message 遵循 `03-git-workflow.md` 规范**
- **提交前运行类型检查**：`npx tsc --noEmit`
- **提交前运行 lint**：`npm run lint`

```bash
# 示例：提交 service 层
git add src/services/{entity}.ts
git commit -m "feat(service): 新增 {entity} API 请求封装"

# 示例：提交组件
git add src/components/{ComponentName}.tsx src/components/{ComponentName}.module.css
git commit -m "feat(component): 新增 {ComponentName} 组件"
```

> 如果任务数量多，可以按功能模块分批提交，但必须保持每个 commit 的原子性。

---

## 产出物

| 产物 | 路径 | 说明 |
| --- | --- | --- |
| 源代码 | `src/` 下对应文件 | 功能实现代码 |
| 类型定义 | `src/types/` 下对应文件 | TypeScript 类型 |
| 样式文件 | 对应组件旁的 `.module.css` 等 | 组件样式 |

---

## 完成标志

- [ ] 所有任务已完成
- [ ] TypeScript 编译无错误
- [ ] ESLint 检查无错误
- [ ] 样式检查无错误（如适用）
- [ ] 代码已提交
- [ ] 端类型适配已验证

---

## 注意事项

1. **端类型约束**: 编码过程中始终以端类型索引为基准，不做与端类型矛盾的实现
2. **模板先行**: 新建组件/Hook/Service 时，先复制 `04-coding-conventions.md` 中的代码模板
3. **增量验证**: 每完成一个任务就运行一次类型检查和 Lint，不要等到全部完成
4. **不偏离方案**: 严格按照技术方案实现，如需调整先记录偏差原因

---

## 异常处理

### 技术方案与实际不符

```
开发中发现技术方案有以下问题：
  • {问题描述}

建议：
  1. 记录偏差，继续开发
  2. 更新技术方案文档
  3. 在 Step 6 Lint & Build 中验证
```

### 构建或 Lint 报错

```
以下文件存在错误：
  • {文件1}: {错误描述}
  • {文件2}: {错误描述}

处理：
  1. 自动修复: npx eslint --fix {files}
  2. 手动修复后重新检查
```

### 依赖包缺失

```
以下依赖包未安装：
  • {package1}
  • {package2}

处理：
  1. 确认是否需要安装: npm install {package}
  2. 通知用户确认（涉及新依赖）
```

---

→ **Step 5 已完成** → 进入 [Step 6: Lint & Build](step6-lint-build.md)
