# Step 6: 自动化测试

> 📋 返回导航: [工作流总览](../references/README.md)
> 前置: [Step 5: API 测试](step5-api-test.md) 完成
> 📋 测试角色: 质量保证工程师
> 📚 相关规范: [自动化测试规范](../skills/automation-test-spec.md)
> 🔧 辅助工具: [IMS 选择器收集](../skills/ims-selector-collection.md)

---

## 上下文交接

### 本阶段输入

> ⚠️ 以下均为**强制依赖**，缺一不可，否则不得进入自动化测试。

| 来源 | 内容 | 获取方式 |
|------|------|----------|
| **Step 2 产出（强制）** | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` |
| **Step 4 产出（强制）** | 测试数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` |
| **Step 5 产出（强制）** | API 测试脚本（可复用） | `workflow/{REQ-ID}/{REQ-ID}-api-tests/` |
| QA SKILL | 自动化测试规范 | [自动化测试规范](../skills/automation-test-spec.md) |
| 项目 Harness | 测试技术栈 | [模板文件映射](../references/template-mapping.md) |

### 本阶段产出

| 产物 | 路径 | 用途 |
|------|------|------|
| 自动化测试脚本（文件夹） | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-automation-tests/` | 可重复执行的 E2E 测试代码，以文件夹形式上传知识库，命名 `{REQ-ID}_qa-automation/` |
| 自动化测试报告 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md` | 测试结果报告（本地产物，不上传知识库） |
| 自动化测试 Bug 汇总表 | `{项目根}/workflow/{REQ-ID}/{REQ-ID}-automation-bug-summary.md` | 自动化测试阶段发现的 Bug 跟踪汇总（含禅道 Bug ID） |

### 传递给下一阶段的关键信息

- 自动化测试覆盖率（有效覆盖率 + 实际实施率）
- 完全可实现的自动化用例清单
- 可部分实现自动化的用例清单（含未自动化部分说明）
- 无法实现自动化的用例清单（含原因和替代方案）
- 测试脚本可复用性
- 失败用例清单（含禅道 Bug ID）
- 自动化测试 Bug 汇总表（供 Step 7 统一管理）

### 📌 上下文清理

进入 Step 7 时，可释放：
- 具体的测试代码实现（保留测试报告）
- Page Object 的详细结构（保留页面清单）

---

## 目标

按照自动化测试规范，编写和执行端到端自动化测试，覆盖核心业务流程。

---

## 输入

> ⚠️ 以下均为**强制依赖**，缺一不可。

1. **测试用例文档**（`workflow/{REQ-ID}/{REQ-ID}-test-cases.md`）
2. **测试数据**（`workflow/{REQ-ID}/{REQ-ID}-test-data/`）
3. **API 测试脚本**（`workflow/{REQ-ID}/{REQ-ID}-api-tests/`，可复用部分代码）
4. **自动化测试规范**（参见 [自动化测试规范](../skills/automation-test-spec.md)）
5. 项目测试技术栈

---

## ⛓️ 前置步骤完成确认（强制）

> ⚠️ **阻断规则**：本步骤开始执行前，必须先确认 Step 2、Step 4 和 Step 5 已全部完成。任一条件不满足则**阻断**，必须先完成前置步骤。

### 前置步骤产出物检查

| 前置步骤 | 必检产出物 | 检查方式 | 状态 |
|---------|-----------|---------|:----:|
| Step 2 | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` **文件存在** | ⬜ |
| Step 4 | 测试数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` 目录存在，数据文件齐全 | ⬜ |
| Step 5 | API 测试脚本 | `workflow/{REQ-ID}/{REQ-ID}-api-tests/` 目录存在 | ⬜ |
| Step 5 | API 测试报告 | `workflow/{REQ-ID}/{REQ-ID}-api-test-report.md` **文件存在** | ⬜ |
| Step 5 | 审核记录 | API 测试报告末尾审核记录，结论为"✅ 通过" | ⬜ |

### 通过标准

- [ ] Step 2 测试用例文档存在（自动化范围来源）
- [ ] Step 4 测试数据已准备完毕
- [ ] Step 5 API 测试脚本可复用
- [ ] Step 5 API 测试报告已生成且审核通过

### 阻断处理

如果上述检查未通过：
1. **立即停止**本步骤执行
2. 输出缺失的产出物清单及对应的前置步骤
3. 给出明确的返回指引：
   - Step 2 未完成 → 返回 [Step 2: 测试用例设计](step2-test-case-design.md)
   - Step 4 未完成 → 返回 [Step 4: 测试准备](step4-test-preparation.md)
   - Step 5 未完成 → 返回 [Step 5: API 测试](step5-api-test.md)
4. 所有前置步骤完成后，重新执行本检查

### 🔐 人工确认门禁（强制）

> ⚠️ **必须人工确认，不得自动跳过。** 用户未明确确认前，不得执行本步骤的任何操作。

在执行本步骤之前，必须向用户提交确认请求：

```
═══════════════════════════════════════════════════════
  Step 6: 自动化测试 — 执行确认
═══════════════════════════════════════════════════════

前置步骤完成情况：
  ✅ / ❌ Step 2: 测试用例文档 — 已就绪
  ✅ / ❌ Step 4: 测试数据 — 已准备完毕
  ✅ / ❌ Step 5: API 测试报告 — 已审核通过

本步骤将执行：
  • 读取自动化测试规范
  • 确定自动化范围（筛选适合自动化的用例）
  • 设计自动化框架（Page Object + 目录结构）
  • IMS 统一数据驱动框架搭建
  • 编写 Playwright/pytest 自动化脚本
  • 集成测试数据
  • 执行测试 → 分析失败用例
  • 编写自动化测试报告
  • 人工审核通过

请确认是否开始执行 Step 6：
  1. ✅ 确认开始 → 进入自动化测试
  2. ❌ 暂不执行 → 保留当前状态
  3. ↩️ 返回 Step 5 → 完善 API 测试
```

**确认规则**：
- 用户未明确回复"确认"/"开始"/"✅"/"yes"/"y"前，**不得执行本步骤的任何操作**
- 用户选择"暂不执行"时，保留所有产出物，等待用户后续指令
- 用户选择"返回 Step 5"时，跳转到 [Step 5: API 测试](step5-api-test.md)

---

## 执行步骤

### Step 6.0: 环境与数据前置校验（Preflight）⭐ 新增

> ⚠️ **设计原则**：每个测试执行步骤必须独立验证自己的环境和数据，不依赖"Step 4/4.5 已经跑过了"这一假设。
> 本 Preflight 适用于**首次执行**和**重跑**两种场景，确保每次 Step 6 启动时，环境和数据状态都是确定且可验证的。

#### 6.0.1 环境确认

##### 1. 读取环境信息

从以下两个来源交叉验证当前测试环境：

| 来源 | 文件/字段 | 内容 |
|------|----------|------|
| 环境标记文件 | `workflow/{REQ-ID}/.current_env` | `env`、`url`、`enterprise` |
| 运行状态文件 | `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml` → `environment.selected` | 当前环境 key |

**校验规则**：
- 两个来源的 `env` 必须一致
- 若任一来源缺失，阻断并引导用户执行环境确认
- 若两者不一致，以 `.current_env` 为准，更新 `run-state.yaml`

##### 2. 输出环境确认摘要

```
═══════════════════════════════════════════════════════
  Step 6 自动化测试 — 环境确认
═══════════════════════════════════════════════════════

当前测试环境: {env_key} ({env_url})
目标企业:     {enterprise_name} / 无需选择
浏览器 URL:   {env_url}
执行模式:     {mode} (第 {run_number} 次执行)
配置来源:     workflow/{REQ-ID}/{REQ-ID}-test-config.yaml

✅ 环境信息一致，继续执行
如需切换环境，请返回 master.md 重新路由
```

##### 3. 异常处理

| 异常场景 | 处理方式 |
|----------|---------|
| `.current_env` 不存在 | 阻断，引导返回 [Step 4: 测试准备](step4-test-preparation.md) 执行环境选择 |
| `run-state.yaml` 缺失 | 阻断，引导返回 [Step 1: 需求分析](step1-requirement-analysis.md) 初始化运行状态 |
| 两者 `env` 不一致 | 输出差异对比，询问用户以哪个为准 |

#### 6.0.2 测试数据就绪检查

##### 1. 数据目录完整性

检查 `workflow/{REQ-ID}/{REQ-ID}-test-data/` 目录结构：

| 检查项 | 路径 | 通过标准 |
|--------|------|---------|
| 数据目录存在 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` | 目录存在 |
| 基础数据 | `test-data/base/` | 至少 1 个 JSON 文件 |
| 参数化数据 | `test-data/params/` | 至少 1 个数据文件（CSV/JSON） |
| 配置数据 | `test-data/config/` | `test_config.yaml` 存在 |
| 数据工厂 | `test-data/factory/` | `base_factory.py` 存在 |

##### 2. 自动化测试数据对照

根据自动化测试范围的用例，逐项对照所需数据：

```markdown
### 自动化测试数据就绪检查

| 用例 ID | 测试页面 | 所需数据文件 | 状态 | 备注 |
|---------|---------|------------|:---:|------|
| TC-LOGIN-001 | 登录页 | test-data/base/users.json | ✅ | — |
| TC-ORDER-001 | 订单页 | test-data/base/orders.json | ✅ | — |
| TC-SEARCH-001 | 搜索页 | test-data/params/search_params.json | ❌ | 文件缺失 |
```

##### 3. UI 自动化特有数据检查

| 检查项 | 来源 | 通过标准 |
|--------|------|---------|
| 登录账号 | `test-data/base/users.json` 或环境变量 | 至少 1 个可用账号 |
| 测试页面 URL | `environments/{env}.yaml` 中的 `modules` 配置 | 目标模块页面路径已知 |
| 浏览器环境变量 | 系统 PATH 或 Playwright 配置 | `playwright` 可执行 |

##### 4. 校验结果处理

```
测试数据就绪检查结果：
  ✅ 数据目录完整 (5/5 子目录)
  ✅ 自动化测试数据覆盖: {n}/{m} 个用例
  ❌ 缺失数据: {列出缺失文件}

若存在缺失：
  1. ↩️ 返回 Step 4 → 补充测试数据
  2. ⚡ 跳过缺失用例 → 仅执行数据齐全的测试，缺失用例标记为"阻塞"
  3. 📥 从知识库恢复 → 如上次已上传数据备份
```

#### 6.0.3 浏览器/Playwright 环境检查

##### 1. Playwright 可用性

```bash
# 检查 Playwright 是否安装
python -c "from playwright.sync_api import sync_playwright; print('Playwright OK')"

# 确保浏览器已安装
playwright install chromium
```

##### 2. 页面可访问性快速验证

```python
# 最小化页面验证 — 确认目标环境页面可达
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("{base_url}", wait_until='domcontentloaded')
    assert page.wait_for_selector('input[type="text"], .login-form', timeout=10000)
    browser.close()
    print("✅ 页面可访问")
```

##### 3. 验证结果

| 检查项 | 状态 | 耗时 | 备注 |
|--------|:---:|:---:|------|
| Playwright 可用 | ✅/❌ | — | |
| 浏览器已安装 | ✅/❌ | — | |
| 页面可访问 | ✅/❌ | __ms | |
| 登录表单可见 | ✅/❌ | — | |

> ⚠️ 任一检查失败 → 查阅 [debug-playbook.yaml](../../config/debug-playbook.yaml) → 修复后重新执行 Preflight → 全部通过后才进入 Step 6.1。

#### 6.0.4 Preflight 通过确认

所有检查通过后，输出汇总并更新运行状态：

```
═══════════════════════════════════════════════════════
  Step 6 自动化测试 — Preflight 通过 ✅
═══════════════════════════════════════════════════════

环境确认:   ✅ sit (http://test.fj.dtsimple.pro)
数据就绪:   ✅ {n}/{n} 数据文件完整
浏览器检查: ✅ Playwright + Chromium 就绪，页面可访问

→ 进入 Step 6.1: 读取自动化测试规范
```

**更新 run-state.yaml**：

```yaml
environment:
  confirmed_by_preflight:
    step6:
      checked_at: "{当前时间}"
      status: "passed"
test_data:
  last_validated_at: "{当前时间}"
  integrity_check: "passed"
```

---

### Step 6.1: 读取自动化测试规范

#### 1. 检查规范文件

参见 [自动化测试规范](../skills/automation-test-spec.md) 了解完整的框架选择、Page Object 模式、数据驱动方式和 IMS 专项策略。

**规范核心内容**：
- 测试框架选择（Playwright / Cypress / pytest）
- Page Object 模式规范
- 测试数据驱动方式
- 断言规范
- IMS 统一数据驱动框架

#### 2. 规范不可用时的处理

如果规范文件不完整，使用 [自动化测试规范](../skills/automation-test-spec.md) 中内置的默认规范。

**默认规范要点**（当规范文件不完整时使用）：

| 维度 | 默认规范 |
|------|---------|
| 测试框架 | Playwright（推荐）或 pytest |
| 设计模式 | Page Object 模式 |
| 数据驱动 | CSV/JSON 参数化 |
| 断言方式 | 使用框架内置断言 |
| 报告格式 | HTML 报告 + JUnit XML |

---

### Step 6.2: 确定自动化范围

#### 1. 从测试用例中筛选

从测试用例文档中逐个评估每个用例的自动化可行性：

**自动化筛选标准**：

| 标准 | 说明 | 优先级 |
|------|------|--------|
| 执行频率高 | 每次构建/发布都要执行 | P0 |
| 业务流程核心 | 核心业务路径 | P0 |
| 稳定性高 | 功能稳定，不易变更 | P1 |
| 回归价值高 | 回归测试价值大 | P1 |
| 手动成本高 | 手动执行耗时较长 | P2 |

**不适合自动化的场景**：

| 场景 | 原因 |
|------|------|
| UI 频繁变更 | 维护成本高 |
| 一次性测试 | 自动化投入产出比低 |
| 探索性测试 | 无法预定义步骤 |
| 视觉验证 | 需要人工判断 |
| 外部硬件依赖 | 无法通过软件模拟 |
| 第三方系统回调 | 无法控制外部系统行为 |
| 验证码/生物认证 | 设计上禁止自动化绕过 |

#### 2. 三分类评估框架（强制）

> ⚠️ **必须对测试用例文档中的每一个用例进行自动化可行性分类**，不得遗漏。分类结果为自动化测试报告的必要组成部分。

对每个用例按以下三类进行归类：

##### A. 完全可实现的自动化用例 ✅

**判定标准**（需**全部满足**）：

| 序号 | 条件 | 验证方式 |
|:---:|------|---------|
| 1 | 操作步骤可程序化定义 | 所有步骤可映射为 Playwright/pytest 操作 |
| 2 | 预期结果可程序化断言 | 结果可量化为布尔值、字符串匹配、数值比较等 |
| 3 | 测试数据可准备 | Step 4 已提供或可自动生成所需数据 |
| 4 | 环境条件满足 | 目标页面/接口可访问，无需特殊硬件 |
| 5 | 无外部依赖阻塞 | 不依赖第三方回调、人工审批等不可控因素 |
| 6 | 用例稳定性高 | 功能已稳定，未来 2 个迭代内无重大变更计划 |

##### B. 可部分实现自动化的用例 🔧

**判定标准**（满足以下**任一**条件）：

| 序号 | 条件 | 示例 |
|:---:|------|------|
| 1 | 部分步骤可自动化，部分需人工 | 数据填充可自动化，但图表视觉验证需人工 |
| 2 | 正向流程可自动化，异常分支难模拟 | 正常提交可自动化，但网络断连模拟不稳定 |
| 3 | 当前可自动化，但依赖即将变更 | 页面 2 周后重构，当前脚本生命周期短 |
| 4 | 需要特殊环境条件 | 需特定账号权限，普通测试环境不满足 |
| 5 | 断言部分可量化，部分需人工判断 | 提交成功可断言，但"界面布局合理"需人眼 |

##### C. 无法实现自动化的用例 ❌

**判定标准**（满足以下**任一**条件）：

| 序号 | 条件 | 示例 |
|:---:|------|------|
| 1 | 探索性测试 | "尝试各种操作组合，观察系统行为" |
| 2 | 一次性验证 | "确认本次数据迁移结果" |
| 3 | 纯视觉/听觉验证 | "验证按钮颜色为 #1890ff"、"验证提示音播放正确" |
| 4 | 外部硬件依赖 | 扫码枪、指纹仪、打印机等物理设备 |
| 5 | 第三方系统回调 | 支付回调、短信回执等外部异步通知 |
| 6 | 验证码/生物认证 | 图形验证码、人脸识别（设计上禁止自动化） |
| 7 | 人工审批流程 | 需要特定人员登录审批 |
| 8 | UI 频繁变更 | 需求明确标注 UI 即将大改 |

#### 3. 自动化范围清单（强制输出）

> ⚠️ 以下三张表为**自动化测试报告的强制组成部分**，必须在 Step 6.8 报告中逐项列出。

##### 3.1 完全可实现的自动化用例

```markdown
### 完全可实现的自动化用例

| 用例 ID | 用例标题 | 优先级 | 自动化类型 | 目标脚本文件 | 所需测试数据 | 备注 |
|---------|---------|:---:|-----------|-------------|-------------|------|
| TC-LOGIN-001 | 用户登录成功 | P0 | E2E | test_login.py | users.json | 核心流程 |
| TC-LOGIN-002 | 密码错误提示 | P1 | E2E | test_login.py | users.json | 异常场景 |
| TC-ORDER-001 | 创建销售订单 | P0 | E2E | test_order.py | orders.json | 核心业务 |
| TC-API-001 | 登录接口-正常 | P0 | API | test_api.py | users.json | 复用 Step 5 |
```

##### 3.2 可部分实现自动化的用例

```markdown
### 可部分实现自动化的用例

| 用例 ID | 用例标题 | 优先级 | 可自动化部分 | 不可自动化部分 | 原因 | 替代方案 |
|---------|---------|:---:|-------------|---------------|------|---------|
| TC-DASH-001 | 仪表盘数据展示 | P1 | 页面加载+数据断言 | 图表颜色/布局验证 | 视觉元素需人工判断 | 自动化验证数据接口 + 人工截图对比 |
| TC-EXPORT-001 | 导出 Excel 校验 | P1 | 触发导出+文件存在性 | 单元格样式/合并校验 | 样式验证需人工 | 自动化文件生成+格式校验，人工复核样式 |
| TC-PRINT-001 | 打印预览 | P2 | 打开预览页面 | 打印输出内容 | 浏览器打印对话框不可控 | 转为手动测试 |
```

##### 3.3 无法实现自动化的用例

```markdown
### 无法实现自动化的用例

| 用例 ID | 用例标题 | 优先级 | 无法自动化原因 | 分类依据 | 建议替代方案 |
|---------|---------|:---:|---------------|---------|-------------|
| TC-EXPLORE-001 | 探索性测试-组合操作 | P3 | 探索性测试 | C-1 | 转为手动探索测试 |
| TC-SCAN-001 | 扫码枪入库 | P1 | 外部硬件依赖 | C-4 | 手动测试或使用 API 模拟 |
| TC-CAPTCHA-001 | 登录验证码校验 | P1 | 验证码机制 | C-6 | API 层绕过验证码测试 |
| TC-CALLBACK-001 | 支付回调通知 | P0 | 第三方系统回调 | C-5 | Mock 回调接口测试 |
| TC-VISUAL-001 | 主题色一致性检查 | P2 | 纯视觉验证 | C-3 | 转为视觉回归测试（截图对比） |
```

#### 4. 自动化覆盖率统计

```markdown
### 自动化覆盖率统计

| 分类 | 用例数 | 占比 | 说明 |
|------|:---:|:---:|------|
| ✅ 完全可自动化 | {n} | {pct}% | 全部实现自动化 |
| 🔧 可部分自动化 | {n} | {pct}% | 自动化可覆盖部分 + 人工补充 |
| ❌ 无法自动化 | {n} | {pct}% | 保留手动测试 |
| **总计** | **{total}** | **100%** | — |
| **有效自动化覆盖率** | **{full + partial}** | **{pct}%** | 完全 + 部分可自动化 / 总计 |

> 📌 **有效自动化覆盖率** = (完全可自动化用例数 + 可部分自动化用例数) / 总用例数 × 100%
> 📌 **实际自动化实施率** = 实际编写脚本并发执行的用例数 / 总用例数 × 100%（在当前步骤执行后填入）
```

---

### Step 6.3: 设计自动化框架

#### 1. 测试框架选择

根据项目技术栈选择测试框架：

| 项目类型 | 推荐框架 | 说明 |
|----------|---------|------|
| Web 前端 | Playwright | 跨浏览器、高性能 |
| Web 前端（备选） | Cypress | 开发体验好 |
| Python 后端 | pytest + requests | 接口测试 |
| Java 后端 | JUnit + RestAssured | 接口测试 |
| 移动端 | Appium | 移动应用 |

#### 2. 目录结构设计

```
workflow/{REQ-ID}/{REQ-ID}-automation-tests/
├── conftest.py              # pytest 配置
├── pytest.ini               # pytest 配置
├── pages/                   # Page Object
│   ├── base_page.py         # 基础页面
│   ├── login_page.py        # 登录页面
│   ├── home_page.py         # 首页
│   └── order_page.py        # 订单页面
├── tests/                   # 测试用例
│   ├── test_login.py        # 登录测试
│   ├── test_order.py        # 订单测试
│   └── test_search.py       # 搜索测试
├── utils/                   # 工具类
│   ├── browser.py           # 浏览器封装
│   ├── data_loader.py       # 数据加载
│   └── assertions.py        # 自定义断言
├── data/                    # 测试数据（软链接到 Step 4 产出的 test-data/）
│   └── -> ../{REQ-ID}-test-data/
├── reports/                 # 测试报告
└── screenshots/             # 失败截图
```

---

### Step 6.3.1: IMS 统一数据驱动框架

#### 1. 六组件架构

```
数据提取 → 静态 Parametrize → DataValidator → Fixture 注入 → 生命周期(s→e→t) → 调试采集
```

#### 2. 项目结构

```
erp_tests/
├── conftest.py                 # Fixtures: browser, login, test_dataset
├── test_smoke.py               # P0 tests
├── test_functional.py          # P1 parametrized tests
├── test_boundary.py            # P2 boundary tests
├── test_integration.py         # P3 integration tests
├── test_api.py                 # API tests
├── test_quarantine.py          # Quarantined flaky tests
├── pages/base_page.py          # Page Object Model
├── utils/
│   ├── test_data_loader.py     # CSV/JSON → pytest parametrize
│   ├── test_data_extractor.py  # 实时抓取 → 分类 → 数据集
│   ├── test_data_generator.py  # 生成 Excel → 导入 → 前置计算
│   ├── data_validator.py       # 数据质量校验
│   └── debug_capture.py        # 失败时自动采集调试信息
├── test_data/
│   ├── module_config.json      # 模块配置
│   └── test_data.json          # 静态边界数据集
├── pytest.ini
└── run_tests.sh / run_tests.ps1
```

#### 3. Flaky Test 策略（必做）

1. `pytest.ini` 含 `--reruns 2 --reruns-delay 5`
2. `test_quarantine.py` 含 `@pytest.mark.skip` 隔离模板
3. `README.md` 含 `## Flaky Test Strategy` 章节

#### 4. Test Data Lifecycle

所有自动化测试遵循统一的三步流水线：

```
┌─ setup (运行前检查与准备) ─────────────────────────────────────┐
│  1. 清理旧数据: 按业务唯一键删除目标模块已有测试数据           │
│  2. 生成测试数据: 新建数据 (非模板复制)，无残留行              │
│  3. 导入/创建: 通过 UI 或 API 将测试数据写入系统               │
│  4. 前置计算/审批: 触发模块所需的预处理流程                    │
└──────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─ pytest erp_tests/ ──────────────────────────────────────────┐
│  5. test_dataset fixture: 提取数据 → 分类 → 缓存             │
│  6. 全量测试执行 (P0~P3)                                     │
└──────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─ pytest_sessionfinish hook ───────────────────────────────────┐
│  7. 自动清理: 删除本次导入/创建的所有测试数据                  │
└──────────────────────────────────────────────────────────────┘
```

#### 5. IMS UI 自动化注意事项

| 陷阱 | 表现 | 解决 |
|------|------|------|
| Ant Design 表格 td 比 th 多一列 | 数据提取永远返回 0 | `cells = cells[len(cells)-len(headers):]` |
| 按钮选择器 `.ant-btn-primary` 误匹配 | 点击了弹窗按钮而非查询按钮 | 遍历 `button:visible` + 文本匹配 |
| DatePicker 是 readonly input | `fill()` 超时 | `fill(value, force=True)` |
| Excel 导入字段列映射错位 | 预览报错/按钮 disabled | 确认字段列顺序与系统导入模板一致 |
| 异步任务进度不在预期容器 | 轮询永远找不到完成标记 | 搜索 `body` 全文 |

---

### Step 6.4: 编写自动化脚本

#### 1. 基础页面类

```python
# workflow/{REQ-ID}/{REQ-ID}-automation-tests/pages/base_page.py
"""基础页面类"""

from playwright.sync_api import Page

class BasePage:
    """基础页面"""

    def __init__(self, page: Page):
        self.page = page

    def navigate(self, url: str):
        """导航到指定 URL"""
        self.page.goto(url)

    def click(self, selector: str):
        """点击元素"""
        self.page.click(selector)

    def fill(self, selector: str, value: str):
        """填充输入框"""
        self.page.fill(selector, value)

    def get_text(self, selector: str) -> str:
        """获取文本"""
        return self.page.text_content(selector)

    def is_visible(self, selector: str) -> bool:
        """检查元素是否可见"""
        return self.page.is_visible(selector)

    def wait_for_selector(self, selector: str, timeout: int = 30000):
        """等待元素出现"""
        self.page.wait_for_selector(selector, timeout=timeout)

    def screenshot(self, path: str):
        """截图"""
        self.page.screenshot(path=path)
```

#### 2. 登录页面

```python
# workflow/{REQ-ID}/{REQ-ID}-automation-tests/pages/login_page.py
"""登录页面"""

from .base_page import BasePage

class LoginPage(BasePage):
    """登录页面"""

    # 元素选择器
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_MESSAGE = ".error-message"
    USER_AVATAR = ".user-avatar"

    def __init__(self, page):
        super().__init__(page)
        self.url = "/login"

    def login(self, username: str, password: str):
        """执行登录操作"""
        self.navigate(self.url)
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    def get_error_message(self) -> str:
        """获取错误信息"""
        self.wait_for_selector(self.ERROR_MESSAGE)
        return self.get_text(self.ERROR_MESSAGE)

    def is_login_success(self) -> bool:
        """检查是否登录成功"""
        return self.is_visible(self.USER_AVATAR)
```

#### 3. 测试用例

```python
# workflow/{REQ-ID}/{REQ-ID}-automation-tests/tests/test_login.py
"""登录测试"""

import pytest
from pages.login_page import LoginPage

class TestLogin:
    """登录测试"""

    def test_login_success(self, page, test_users):
        """测试登录成功"""
        user = test_users[0]
        login_page = LoginPage(page)

        login_page.login(user['username'], user['password'])

        assert login_page.is_login_success(), "登录失败"

    def test_login_wrong_password(self, page, test_users):
        """测试密码错误"""
        user = test_users[0]
        login_page = LoginPage(page)

        login_page.login(user['username'], "wrong_password")

        error_msg = login_page.get_error_message()
        assert "密码错误" in error_msg

    def test_login_empty_username(self, page):
        """测试用户名为空"""
        login_page = LoginPage(page)

        login_page.login("", "password")

        error_msg = login_page.get_error_message()
        assert "用户名不能为空" in error_msg
```

#### 4. 数据驱动测试

```python
# workflow/{REQ-ID}/{REQ-ID}-automation-tests/tests/test_search.py
"""搜索测试 - 数据驱动"""

import pytest
import json
from pages.search_page import SearchPage

def load_test_data():
    """加载测试数据"""
    with open('../test-data/params/search_params.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['test_cases']

class TestSearch:
    """搜索测试"""

    @pytest.mark.parametrize("test_case", load_test_data())
    def test_search(self, page, test_case):
        """数据驱动搜索测试"""
        search_page = SearchPage(page)

        # 执行搜索
        search_page.search(test_case['input']['keyword'])

        # 验证结果
        if test_case['expected']['status_code'] == 200:
            results = search_page.get_results()
            assert len(results) > 0
        else:
            error_msg = search_page.get_error_message()
            assert error_msg is not None
```

---

### Step 6.5: 集成测试数据

将 Step 4 的测试数据集成到自动化脚本，使用项目共享模块 `claude_tests` 统一配置管理和浏览器参数：

> 📌 **共享模块说明**: `.claude/claude_tests/` 提供了配置加载器（`get_config`）和全局开关（headless、viewport、超时等）。详见 [配置抽离方案](../references/config-extraction-plan.md)。

```python
# workflow/{REQ-ID}/{REQ-ID}-automation-tests/conftest.py
"""pytest 配置 — 使用 claude_tests 共享模块"""

import sys
import json
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright

# 将 .claude/ 加入 Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '.claude'))

from claude_tests import get_config

# 加载需求级配置
CONFIG = get_config("workflow/{REQ-ID}/{REQ-ID}-test-config.yaml")


@pytest.fixture(scope="session")
def browser():
    """浏览器 fixture — 从 global-config.yaml 读取 headless/viewport 配置"""
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=CONFIG.headless,
            slow_mo=CONFIG._global.get("browser", {}).get("slow_mo_ms", 0),
        )
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    """页面 fixture — 应用 viewport 配置"""
    viewport = CONFIG.viewport
    context = browser.new_context(
        viewport={"width": viewport["width"], "height": viewport["height"]}
    )
    page = context.new_page()
    # 设置全局超时
    page.set_default_timeout(CONFIG.page_load_timeout_ms)
    yield page
    context.close()


@pytest.fixture(scope="session")
def test_config():
    """测试配置（返回共享模块单例）"""
    return CONFIG


@pytest.fixture(scope="session")
def test_users():
    """加载测试用户数据"""
    data_path = Path(__file__).resolve().parent.parent / 'test-data' / 'base' / 'users.json'
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['users']


@pytest.fixture(scope="session")
def base_url(test_config):
    """获取目标环境的 URL — 从 environments/{env}.yaml 加载"""
    env_name = test_config.env_name
    env_file = Path(__file__).resolve().parent.parent / 'environments' / f'{env_name}.yaml'
    if env_file.exists():
        import yaml
        with open(env_file, 'r', encoding='utf-8') as f:
            env_data = yaml.safe_load(f)
        return env_data.get('url', '')
    return ''


@pytest.fixture(scope="session")
def test_credentials():
    """获取当前环境当前账号类型的凭证（不暴露明文，仅返回变量引用）"""
    account_type = CONFIG.get_requirement_overrides().get("account_type", "pc")
    return CONFIG.get_account_config(account_type)


# pytest 配置项（从 global-config.yaml 读取）
def pytest_configure(config):
    pytest_cfg = CONFIG.get_pytest_config()
    config.option.reruns = pytest_cfg.get("reruns", 2)
    config.option.reruns_delay = pytest_cfg.get("reruns_delay", 5)
```

---

### Step 6.6: 执行自动化测试

#### 1. 运行测试

```bash
cd workflow/{REQ-ID}/{REQ-ID}-automation-tests

# 运行所有测试
pytest -v

# 运行特定测试
pytest tests/test_login.py -v

# 生成 HTML 报告
pytest --html=reports/automation-test-report.html --self-contained-html

# 生成 JUnit XML 报告
pytest --junitxml=reports/junit.xml

# 失败时截图
pytest --screenshot=on-failure
```

#### 2. 收集测试结果

```markdown
### 测试结果汇总

| 测试类 | 用例数 | 通过 | 失败 | 跳过 | 通过率 |
|--------|--------|------|------|------|--------|
| TestLogin | 5 | 5 | 0 | 0 | 100% |
| TestSearch | 10 | 9 | 1 | 0 | 90% |
| TestOrder | 8 | 7 | 1 | 0 | 87.5% |
| **总计** | **23** | **21** | **2** | **0** | **91.3%** |
```

---

### Step 6.6.1: 失败用例自动提单到禅道

> ⚠️ **关键步骤**：自动化测试执行完成后，立即将失败用例通过 MCP 工具自动提交到禅道系统，避免遗漏。

#### 1. 提单前置检查

在提单前，确认禅道连接正常：

```
zentao_ping()
```

**如果连接失败**：提示用户完成 [前置 P2: 禅道凭证配置](../../../init-workflow/phase2-zentao-setup.md)，**阻断提单流程**。

#### 2. 失败用例提取与分类

从自动化测试执行结果中提取所有失败用例，收集失败截图和日志，按严重程度分类：

| 失败类型 | 判定标准 | 严重程度映射 | 优先级映射 |
|----------|---------|:----------:|:---------:|
| 页面崩溃/白屏 | 核心页面不可用 | 致命 (1) | 紧急 (1) |
| 核心业务流程中断 | P0 用例失败 | 严重 (2) | 高 (2) |
| 表单提交失败 | P1 用例失败 | 一般 (3) | 中 (3) |
| UI 展示异常 | 非核心功能 | 轻微 (4) | 低 (4) |

#### 3. 收集失败现场信息

针对每个失败用例，收集以下信息用于提单：

| 信息项 | 来源 | 用途 |
|--------|------|------|
| 失败截图 | `screenshots/` 目录 | 作为附件或描述 |
| 错误日志 | pytest 输出 / 浏览器 console | 写入 steps |
| 页面 URL | Playwright `page.url` | 复现步骤 |
| 操作步骤 | 测试用例中的操作流程 | 复现步骤 |
| 测试数据 | 参数化测试的输入数据 | 复现步骤 |

#### 4. 重复 Bug 检测（防重复提单）

> ⚠️ 提单前必须先检查是否已存在相同 Bug，避免重复提单。

```
# 拉取需求下已有 Bug 列表（含 Step 5 已提交的 Bug）
zentao_list_bugs_by_story(story_id = {需求ID})
```

**去重策略**：
- 遍历已有 Bug 列表，按 `title` 与待提单的失败用例标题进行相似度比较
- 如果已存在相同标题（或标题相似度 > 80%）的 Bug，**跳过提单**，在汇总表中标注"已存在 Bug #{id}"
- **特别注意**：Step 5 API 测试可能已经为同一功能缺陷提交了 Bug，避免重复提单

#### 5. 逐个失败用例提单

对每个需要提单的失败用例，调用 `zentao_create_bug()`：

```
zentao_create_bug(
    story_id   = {从 Step 1 获取的禅道需求 ID},
    title      = "[E2E] {页面/模块} - {失败场景摘要}",
    severity   = {根据失败类型映射},
    pri        = {根据用例优先级映射},
    steps      = "{复现步骤 HTML（含截图路径）}",
    assigned_to = "{开发负责人禅道账号（可选）}"
)
```

**title 命名规范**: `[E2E] {页面/模块名} - {失败场景摘要}`

**steps 格式**（HTML，含截图路径）:

```html
<b>测试用例 ID:</b> {用例ID}<br>
<b>页面 URL:</b> {page_url}<br>
<b>测试场景:</b> {场景描述}<br>
<b>操作步骤:</b><br>
1. {步骤1}<br>
2. {步骤2}<br>
3. {步骤3}<br>
<b>预期结果:</b> {预期结果}<br>
<b>实际结果:</b> {实际结果}<br>
<b>错误信息:</b><br>
<pre>{错误消息}</pre><br>
<b>失败截图:</b> screenshots/{screenshot_filename}.png<br>
<b>测试数据:</b> {test_data}
```

**调用示例**：

```
zentao_create_bug(
    story_id = 3968,
    title = "[E2E] 搜索页面 - 特殊字符搜索导致前端报错",
    severity = 3,
    pri = 2,
    steps = "<b>测试用例 ID:</b> TC-SEARCH-005<br><b>页面 URL:</b> /search<br><b>测试场景:</b> 搜索特殊字符<br><b>操作步骤:</b><br>1. 进入搜索页面<br>2. 输入特殊字符 '&lt;script&gt;'<br>3. 点击搜索按钮<br><b>预期结果:</b> 返回空结果或提示<br><b>实际结果:</b> 页面报错 TypeError: Cannot read property 'map' of undefined<br><b>错误信息:</b><br><pre>TypeError: Cannot read property 'map' of undefined at SearchResults.render</pre><br><b>失败截图:</b> screenshots/test_search_special_chars.png<br><b>测试数据:</b> keyword=&lt;script&gt;"
)
```

**返回结果记录**：

```json
{
  "success": true,
  "bug_id": 12347,
  "story_id": 3968,
  "message": "成功创建 Bug #12347，已关联需求 #3968：[E2E] 搜索页面 - 特殊字符搜索导致前端报错"
}
```

#### 6. 提单异常处理

| 异常场景 | 处理方式 |
|----------|---------|
| `success: false` + 连接错误 | 在汇总表"备注"列标记"⚠️ 提单失败：连接异常"，保留失败信息，**继续下一个用例** |
| `success: false` + 缺少必填字段 | 检查 `product_id`/`project`/`execution` 是否缺失，提示从需求详情获取 |
| 已存在相同标题 Bug | 跳过提单，在汇总表标注"已存在 Bug #{id}"（可能来自 Step 5） |
| 禅道服务不可达 | 标记所有失败用例为"⚠️ 待手动提单"，阻断后续提单，**不阻塞报告生成** |

#### 7. 提单结果记录

将每个失败用例的提单结果记录到汇总表：

```markdown
### 自动化测试 Bug 提单结果

| 序号 | 用例 ID | 页面/模块 | 失败场景摘要 | 禅道 Bug ID | 严重程度 | 提单状态 | 备注 |
|------|---------|----------|-------------|:----------:|:-------:|:------:|------|
| 1 | TC-SEARCH-005 | 搜索页面 | 特殊字符搜索前端报错 | 12347 | 一般(3) | ✅ 已提单 | — |
| 2 | TC-ORDER-008 | 订单页面 | 订单提交按钮无响应 | 12348 | 严重(2) | ✅ 已提单 | — |
| 3 | TC-LOGIN-003 | 登录页面 | 验证码刷新失败 | — | 轻微(4) | ⚠️ 跳过 | 已存在 Bug #12300 (Step 5 已提单) |
| 4 | TC-HOME-002 | 首页 | 图表加载超时 | — | 一般(3) | ❌ 提单失败 | 连接超时，需手动提单 |
```

#### 8. 生成自动化测试 Bug 汇总表

写入文件 `{项目根}/workflow/{REQ-ID}/{REQ-ID}-automation-bug-summary.md`：

```markdown
# {REQ-ID} 自动化测试 Bug 汇总表

> 数据来源: zentao_create_bug() 提单结果 + zentao_list_bugs_by_story() 验证
> 创建时间: YYYY-MM-DD HH:mm
> 禅道需求 ID: {story_id}

## 1. Bug 提单汇总

| 序号 | 禅道 Bug ID | 用例 ID | 页面/模块 | Bug 标题 | 严重程度 | 优先级 | 提单状态 | 备注 |
|------|:----------:|---------|----------|----------|:-------:|:-----:|:------:|------|
| 1 | 12347 | TC-SEARCH-005 | 搜索页面 | [E2E] 搜索页面 - 特殊字符搜索前端报错 | 一般(3) | 中(2) | ✅ | — |
| 2 | 12348 | TC-ORDER-008 | 订单页面 | [E2E] 订单页面 - 提交按钮无响应 | 严重(2) | 高(2) | ✅ | — |

## 2. 统计摘要

| 统计项 | 数值 |
|--------|------|
| 失败用例总数 | {n} |
| 成功提单 | {n} |
| 跳过（已存在） | {n} |
| 提单失败（需手动处理） | {n} |
| 提单成功率 | {pct}% |

## 3. 跨阶段重复 Bug（跳过提单）

> 以下 Bug 与其他测试阶段（Step 5 API 测试或其他）重复，已跳过提单。

| 用例 ID | 页面/模块 | 关联已有 Bug ID | 来源阶段 | 说明 |
|---------|----------|:-------------:|:------:|------|
| TC-LOGIN-003 | 登录页面 | 12300 | Step 5 | 同一接口缺陷已在 API 测试阶段提单 |

## 4. 提单失败记录（需手动处理）

| 用例 ID | 页面/模块 | 失败原因 | 建议操作 |
|---------|----------|---------|---------|
| TC-HOME-002 | 首页 | 连接超时 | 检查禅道服务后手动提单 |

## 5. 交付给 Step 7 的关键信息

- 本阶段已提交 {n} 个 Bug 到禅道
- Bug ID 列表: {id_list}
- 可通过 `zentao_list_bugs_by_story(story_id={需求ID})` 拉取完整列表
- 待手动提单: {n} 个（详见第4节）
- **注意**：Step 5 API 测试也已提交 {n} 个 Bug，Step 7 需合并管理
```

> 📌 **注意**：本汇总表为自动化测试阶段产出，Step 7 将拉取禅道最新状态，与 Step 5 的 Bug 汇总表合并统一管理回归验证和关闭。

---

#### 1. 失败用例分析

```markdown
### 失败用例分析

#### 失败用例 1

- **用例 ID**: TC-SEARCH-005
- **测试场景**: 搜索特殊字符
- **预期结果**: 返回空结果
- **实际结果**: 页面报错
- **错误信息**: TypeError: Cannot read property 'map' of undefined
- **截图**: screenshots/test_search_special_chars.png
- **原因分析**: 前端未处理空结果情况
- **禅道 Bug ID**: 12347

#### 失败用例 2

...
```

#### 2. 性能分析

```markdown
### 性能分析

| 页面 | 加载时间 | 首屏时间 | 是否达标 |
|------|---------|---------|---------|
| 登录页 | 1.2s | 0.8s | ✅ |
| 首页 | 2.5s | 1.8s | ✅ |
| 订单页 | 3.1s | 2.3s | ⚠️ 偏慢 |
```

---

### Step 6.8: 编写自动化测试报告

按 [模板文件映射](../references/template-mapping.md) 中的 `06-automation-test-report` 模板编写，写入：

```
{项目根}/workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md
```

**文档结构**：

```markdown
# {REQ-ID} 自动化测试报告

## 1. 测试概览

| 统计项 | 数值 |
|--------|------|
| 总用例数（来自测试用例文档） | {数量} |
| 完全可自动化用例数 | {数量} |
| 可部分自动化用例数 | {数量} |
| 无法自动化用例数 | {数量} |
| 实际编写自动化脚本数 | {数量} |
| 实际执行用例数 | {数量} |
| 通过用例 | {数量} |
| 失败用例 | {数量} |
| 跳过用例 | {数量} |
| 通过率 | {百分比} |
| 执行时间 | {时间} |
| 有效自动化覆盖率 | {百分比} |
| 实际自动化实施率 | {百分比} |

## 2. 自动化可行性分类（强制）

> ⚠️ 对测试用例文档中的**每一个用例**进行自动化可行性分类，不得遗漏。

### 2.1 完全可实现的自动化用例 ✅

| 用例 ID | 用例标题 | 优先级 | 自动化类型 | 目标脚本文件 | 实际脚本状态 | 执行结果 | 备注 |
|---------|---------|:---:|-----------|-------------|:---:|:---:|------|
| TC-LOGIN-001 | 用户登录成功 | P0 | E2E | test_login.py | ✅ 已实现 | ✅ 通过 | 核心流程 |
| TC-ORDER-001 | 创建销售订单 | P0 | E2E | test_order.py | ✅ 已实现 | ✅ 通过 | 核心业务 |
| TC-API-001 | 登录接口-正常 | P0 | API | test_api.py | ✅ 已实现 | ❌ 失败 | Bug #12347 |

### 2.2 可部分实现自动化的用例及原因 🔧

| 用例 ID | 用例标题 | 优先级 | 已自动化部分 | 未自动化部分 | 不可完全自动化原因 | 脚本文件 | 人工补充步骤 | 备注 |
|---------|---------|:---:|-------------|-------------|-------------------|---------|-------------|------|
| TC-DASH-001 | 仪表盘数据展示 | P1 | 页面加载+数据接口断言 | 图表颜色/布局核验 | 视觉元素需人工判断，无法程序化验证 | test_dashboard.py | 人工截图对比布局 | — |
| TC-EXPORT-001 | 导出文件校验 | P1 | 触发导出+文件存在性 | 单元格样式/合并 | 样式验证需人工逐项对比 | test_export.py | 人工打开文件逐项核对 | — |

### 2.3 无法实现自动化的用例及原因 ❌

| 用例 ID | 用例标题 | 优先级 | 无法自动化原因 | 分类依据 | 建议替代方案 | 对应手动测试人 |
|---------|---------|:---:|---------------|---------|-------------|:---:|
| TC-EXPLORE-001 | 探索性测试-组合操作 | P3 | 无法预定义步骤 | C-1 探索性测试 | 转为手动探索测试 | ____ |
| TC-SCAN-001 | 扫码枪入库 | P1 | 需物理扫码设备 | C-4 外部硬件依赖 | API 模拟扫码数据 | ____ |
| TC-CAPTCHA-001 | 登录验证码校验 | P1 | 设计上禁止自动化绕过 | C-6 验证码机制 | API 层测试绕过 | ____ |
| TC-CALLBACK-001 | 支付回调通知 | P0 | 第三方系统异步回调不可控 | C-5 第三方回调 | Mock 回调接口测试 | ____ |
| TC-VISUAL-001 | 主题色一致性检查 | P2 | 颜色值需人眼比对 | C-3 纯视觉验证 | 视觉回归测试（截图对比工具） | ____ |

### 2.4 自动化覆盖率统计

| 分类 | 用例数 | 占比 | 说明 |
|------|:---:|:---:|------|
| ✅ 完全可自动化 | {n} | {pct}% | 已全部编写脚本并执行 |
| 🔧 可部分自动化 | {n} | {pct}% | 已实现可自动化部分 |
| ❌ 无法自动化 | {n} | {pct}% | 保留手动测试，已指定测试人 |
| **总计** | **{total}** | **100%** | — |
| **有效自动化覆盖率** | **{full+partial}** | **{pct}%** | (完全 + 部分) / 总计 |
| **实际自动化实施率** | **{executed}** | **{pct}%** | 已执行自动化用例 / 总计 |

## 3. 测试执行范围

| 模块 | 用例数 | 通过 | 失败 | 跳过 | 覆盖率 |
|------|--------|------|------|------|--------|
| 登录模块 | 5 | 5 | 0 | 0 | 100% |
| 搜索模块 | 10 | 9 | 1 | 0 | 90% |
| 订单模块 | 8 | 7 | 1 | 0 | 87.5% |

## 4. 失败用例分析

### 4.1 失败用例 1

- **用例 ID**: TC-SEARCH-005
- **测试场景**: {场景描述}
- **预期结果**: {预期}
- **实际结果**: {实际}
- **错误信息**: {错误}
- **截图**: {截图路径}
- **禅道 Bug ID**: 12347

## 5. 性能测试结果

| 页面 | 加载时间 | 首屏时间 | 是否达标 |
|------|---------|---------|---------|

## 6. 测试脚本清单

| 脚本文件 | 用例数 | 对应用例 ID | 说明 |
|----------|--------|------------|------|
| test_login.py | 5 | TC-LOGIN-001~005 | 登录测试 |
| test_search.py | 10 | TC-SEARCH-001~010 | 搜索测试 |
| test_order.py | 8 | TC-ORDER-001~008 | 订单测试 |

## 7. 测试结论

### 7.1 质量评估

| 指标 | 当前值 | 目标值 | 是否达标 |
|------|--------|--------|:---:|
| 自动化通过率 | {pct}% | ≥ 90% | ✅ / ❌ |
| 有效自动化覆盖率 | {pct}% | ≥ 50% | ✅ / ❌ |
| 实际自动化实施率 | {pct}% | ≥ 40% | ✅ / ❌ |

### 7.2 发布建议

- [ ] 可以发布（所有指标达标）
- [ ] 有条件发布（需修复缺陷）
- [ ] 不建议发布（存在多个严重问题）

## 8. 审核记录

| 字段 | 内容 |
|------|------|
| 产出物名称 | {REQ-ID}-automation-test-report |
| 审核时间 | YYYY-MM-DD HH:mm |
| 审核轮次 | N |
| 主要修改 | {简要描述修改内容} |
| 审核结论 | ✅ 通过 |
```

---

### Step 6.9: 审核请求（强制）

> ⚠️ **必须人工审核，不可跳过**

> ⚠️ **提交前强制校验**：向用户提交审核前，必须执行[产出物规范校验方案](../references/output-compliance-checklist.md)的阶段 B 自检，尤其确认 G-2 数字交叉验证和 Step 6 专项校验项全部通过。任一检查项不通过，不得提交。

向用户提交审核：

```
自动化测试报告已生成：workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md
自动化测试脚本位于：workflow/{REQ-ID}/{REQ-ID}-automation-tests/

测试统计：
  • 总用例数（来自测试用例文档）: {总数}
  • 完全可自动化用例: {数量}（已全部编写脚本）
  • 可部分自动化用例: {数量}（已实现可自动化部分）
  • 无法自动化用例: {数量}（已说明原因和替代方案）
  • 有效自动化覆盖率: {百分比}
  • 实际自动化实施率: {百分比}
  • 通过用例: {数量}
  • 失败用例: {数量}
  • 通过率: {百分比}

请审核：
  1. 通过 → 审核通过后上传知识库，然后进入 Step 7: 测试执行与缺陷
  2. 需要修改 → 请说明修改意见
```

---

### Step 6.10: 上传知识库

> 前置条件：审核已通过，用户已明确确认"通过"。

#### 强制命名规范

> ⚠️ **知识库上传文件夹命名必须严格遵守以下格式，不得自定义命名。**

| 字段 | 格式 | 说明 |
|------|------|------|
| REQ-ID | 纯数字 | 去掉 `REQ-` 前缀，如 `3908` |
| doc_type | `qa-automation` | 固定值，含角色后缀 |

**文件夹命名格式**：`{REQ-ID}_qa-automation/`

**正确示例**：
- ✅ `3908_qa-automation/`

**错误示例**：
- ❌ `3908_qa-automation_v1.0/`（文件夹不加版本号）
- ❌ `3908_自动化测试/`（使用中文描述）
- ❌ `qa-automation/`（缺少 REQ-ID）

#### 上传执行

自动化测试脚本以**文件夹**形式整体上传到知识库中对应需求的目录下：

```
features/{iteration-version}/{REQ-ID}/{REQ-ID}_qa-automation/
├── conftest.py
├── pytest.ini
├── pages/
│   ├── base_page.py
│   ├── login_page.py
│   └── ...
├── tests/
│   ├── test_login.py
│   └── ...
├── utils/
│   └── ...
├── data/                    # 测试数据（指向 Step 4 的软链接）
├── reports/
└── screenshots/
```

**上传方式**：

1. 调用知识库 MCP 工具，将本地 `workflow/{REQ-ID}/{REQ-ID}-automation-tests/` 目录下的所有文件逐个写入知识库对应路径
2. 知识库中的目标路径：`features/{iteration-version}/{REQ-ID}/{REQ-ID}_qa-automation/`
3. 每个文件通过 `knowledge_write_doc` 上传，`doc_type` 统一使用 `qa-automation`

```
调用工具：knowledge_write_doc(
  requirement_id={REQ-ID},
  iteration={iteration},
  doc_type=qa-automation,
  role=qa,
  content={单个脚本文件内容},
  file_path={文件在 qa-automation 文件夹下的相对路径}
)
```

> 📌 **注意**：`qa-automation` 为文件夹类型产出物，与单文件文档（如 `qa-case`、`qa-report`）不同。上传时需确保文件夹内所有文件（.py、.json、.yaml、.ini 等）均写入知识库，形成完整的可执行测试套件。

> 🔄 **重跑行为**：重跑时（mode 为 `same_env_full_rerun` / `same_env_test_only` / `different_env`），`qa-automation/` 文件夹为**原地覆盖更新**（无版本号）。`knowledge_write_doc` 工具的同名文件重写即为覆盖，无需额外操作。

#### 更新运行状态

上传成功后，更新 `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml`：

```yaml
kb_uploads:
  qa_automation:
    doc_type: qa-automation
    folder_name: "{REQ-ID}_qa-automation/"
    uploaded_at: "{当前时间}"
    status: completed
    file_count: {上传文件数}

step_completion:
  step6:
    status: completed
    completed_at: "{当前时间}"
```

---

## 产出物

| 产物 | 路径 | 说明 |
|------|------|------|
| 自动化测试脚本（文件夹） | `workflow/{REQ-ID}/{REQ-ID}-automation-tests/` | 可重复执行的测试代码，以文件夹形式上传知识库，命名 `{REQ-ID}_qa-automation/` |
| 自动化测试报告 | `workflow/{REQ-ID}/{REQ-ID}-automation-test-report.md` | 测试结果报告（本地产物，不上传知识库）。**强制包含**：① 完全可实现的自动化用例清单 ② 可部分实现自动化的用例及原因 ③ 无法实现自动化的用例及原因 |
| 自动化测试 Bug 汇总表 | `workflow/{REQ-ID}/{REQ-ID}-automation-bug-summary.md` | 自动化测试阶段发现的 Bug 跟踪汇总（含禅道 Bug ID，本地产物） |

> 🔄 **重跑行为**: 同一需求同一环境重跑时（mode 为 `same_env_*`），自动化测试报告和脚本为**原地覆盖更新**，不产生带版本号的新文件。知识库中的 `qa-automation/` 文件夹为覆盖更新（无版本号）。完整规则参见 [archive-rules.yaml](../../config/archive-rules.yaml)。

**上传知识库**：自动化测试脚本（文件夹）需上传到知识库，遵循[统一上传规则](../../../KNOWLEDGE.md#5-统一上传规则)和[产出物通用审核原则](../../../KNOWLEDGE.md#51-产出物通用审核原则)（本地草稿 → 人工评审 Loop → 审核记录 → 上传定稿）。

> ⚠️ **重要**：必须在自动化测试脚本**审核通过并上传知识库定稿后**，才能进入 Step 7。定稿是进入下一步的必要条件。
> 📌 Bug 汇总表为本地跟踪文件，不上传知识库。禅道系统中的 Bug 为唯一真实数据源。Step 7 将通过 `zentao_list_bugs_by_story()` 拉取最新状态，与 Step 5 的 Bug 汇总表合并统一管理。

---

## 完成标志

- [ ] 自动化测试规范已读取（或使用默认规范）
- [ ] 自动化范围已确定（所有用例已完成三分类评估）
- [ ] 完全可实现的自动化用例已明确列出（含目标脚本文件）
- [ ] 可部分实现自动化的用例已明确列出（含可自动化部分、不可自动化部分及原因）
- [ ] 无法实现自动化的用例已明确列出（含原因分类 C-1~C-8 和替代方案）
- [ ] 自动化覆盖率统计已计算（有效覆盖率 + 实际实施率）
- [ ] 测试框架已选择
- [ ] Page Object 已设计
- [ ] 自动化脚本已编写
- [ ] 测试数据已集成
- [ ] 测试已执行
- [ ] 失败用例已分析
- [ ] 失败用例已通过 `zentao_create_bug()` 提交禅道（含重复检测和跨阶段去重）
- [ ] 自动化测试 Bug 汇总表已生成（`{REQ-ID}-automation-bug-summary.md`）
- [ ] 自动化测试报告已生成（含三分类清单，失败用例分析引用禅道真实 Bug ID）
- [ ] 审核已通过
- [ ] 自动化测试脚本已上传知识库定稿

---

## 注意事项

1. **规范遵循**: 遵循自动化测试规范编写测试脚本
2. **Page Object**: 使用 Page Object 模式提高可维护性
3. **数据驱动**: 使用 CSV/JSON 参数化实现数据驱动
4. **失败截图**: 失败时自动截图便于问题定位
5. **可重复性**: 测试脚本必须支持重复执行

---

## 异常处理

### 浏览器启动失败

```
浏览器启动失败。

请确认：
  1. Playwright 是否已安装: pip install playwright
  2. 浏览器是否已安装: playwright install
  3. 系统是否支持无头模式
```

### 元素定位失败

```
元素定位失败：{selector}

请确认：
  1. 选择器是否正确
  2. 页面是否加载完成
  3. 元素是否可见
```

---

→ **Step 6 已完成** → 进入 [Step 7: 测试执行与缺陷](step7-test-execution-and-defects.md)
