# 自动化测试规范

> 适用步骤: Step 6 - 自动化测试
> 本规范定义端到端自动化测试的框架选择、设计模式、数据驱动方式和 IMS 专项策略。
> 📌 **共享模块**: 测试配置应通过 `.claude/claude_tests/config_loader.py` 的 `get_config()` 加载，浏览器参数（headless/viewport/超时）从 `global-config.yaml` 读取，账号凭证通过 `accounts.yaml` + 环境变量管理。

---

## 1. 测试框架选择

| 项目类型 | 推荐框架 | 说明 |
|----------|---------|------|
| Web 前端 | Playwright | 跨浏览器、高性能 |
| Web 前端（备选） | Cypress | 开发体验好 |
| Python 后端 | pytest + requests | 接口测试 |
| Java 后端 | JUnit + RestAssured | 接口测试 |
| 移动端 | Appium | 移动应用 |

### 选择器优先级（强制）

> ⚠️ 为避免 Windows GBK 编码导致中文文本匹配失败，必须按以下优先级使用选择器。

| 优先级 | 选择器 | 示例 | 说明 |
|:---:|--------|------|------|
| **1** | `getByRole()` | `page.getByRole('button', { name: '查询' })` | 语义角色，不受编码/语言影响 |
| **2** | `getByLabel()` | `page.getByLabel('用户名')` | 表单标签关联 |
| **3** | `getByTestId()` | `page.getByTestId('submit-btn')` | 专用测试标识（推荐开发配合添加） |
| **4** | `getByText()` | `page.getByText('确认提交')` | 需确保 Python 环境 UTF-8 |
| **5** | CSS Selector | `page.locator('button.mts-btn-primary')` | 最后选择，注意 IMS 使用 mts- 前缀 |

### IMS 选择器特别说明

```python
# ✅ 推荐: CSS 选择器（ID 或 Class），不受编码影响
page.fill("#form_item_username", "admin")     # ID 选择器
page.locator('.ant-select-selector').click()   # Class 选择器

# ✅ 推荐: Page Object 按钮匹配模式（自动处理 letter-spacing）
btn = self._find_visible_button('同步')        # 见下方模式
if btn:
    btn.click()

# ⚠️ 可用但需注意: 文本选择器（必须考虑 letter-spacing）
page.getByText('同 步').click()               # 需要带空格！
page.locator('button:has-text("同 步")')       # 带空格可匹配

# ❌ 不推荐: getByRole — IMS 低代码按钮没有正确的 ARIA role
page.getByRole('button', { name: '查询' })     # 在 IMS 中不可靠
```

> 📌 **脚本头部声明**: 所有 Playwright 测试脚本必须在第一行声明 `# -*- coding: utf-8 -*-`。
> 📌 **pytest.ini 配置**: 在 pytest.ini 中通过 `os.environ.setdefault("PYTHONUTF8", "1")` 设置 UTF-8 模式（Windows 环境必须）。

---

## 2. Page Object 模式

### 基础页面类

```python
class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self, url: str):
        self.page.goto(url)

    def click(self, selector: str):
        self.page.click(selector)

    def fill(self, selector: str, value: str):
        self.page.fill(selector, value)

    def get_text(self, selector: str) -> str:
        return self.page.text_content(selector)

    def is_visible(self, selector: str) -> bool:
        return self.page.is_visible(selector)

    def wait_for_selector(self, selector: str, timeout: int = 30000):
        self.page.wait_for_selector(selector, timeout=timeout)

    def screenshot(self, path: str):
        self.page.screenshot(path=path)
```

### 目录结构

```
workflow/{REQ-ID}-automation-tests/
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
├── data/                    # 测试数据（软链接到 Step 4）
│   └── -> ../{REQ-ID}-test-data/
├── reports/                 # 测试报告
└── screenshots/             # 失败截图
```

---

## 3. 数据驱动测试

### CSV 参数化

```python
import pytest
import csv

def load_csv_params(filepath):
    params = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            params.append(row)
    return params

@pytest.mark.parametrize("params", load_csv_params("test-data/params/login_params.csv"))
def test_login_with_params(self, page, params):
    login_page = LoginPage(page)
    login_page.login(params['username'], params['password'])
    # assertions...
```

### JSON 参数化

```python
@pytest.mark.parametrize("test_case", load_test_data())
def test_search(self, page, test_case):
    search_page = SearchPage(page)
    search_page.search(test_case['input']['keyword'])
    # assertions...
```

---

## 4. 自动化筛选标准

### 适合自动化

| 标准 | 说明 | 优先级 |
|------|------|--------|
| 执行频率高 | 每次构建/发布都要执行 | P0 |
| 业务流程核心 | 核心业务路径 | P0 |
| 稳定性高 | 功能稳定，不易变更 | P1 |
| 回归价值高 | 回归测试价值大 | P1 |
| 手动成本高 | 手动执行耗时较长 | P2 |

### 不适合自动化

| 场景 | 原因 |
|------|------|
| UI 频繁变更 | 维护成本高 |
| 一次性测试 | 自动化投入产出比低 |
| 探索性测试 | 无法预定义步骤 |
| 视觉验证 | 需要人工判断 |

---

## 5. IMS 统一数据驱动框架

### 六组件架构

```
数据提取 → 静态 Parametrize → DataValidator → Fixture 注入 → 生命周期(s→e→t) → 调试采集
```

### 项目结构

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

### Test Data Lifecycle

```
┌─ setup (运行前检查与准备) ────────────────────┐
│  1. 清理旧数据                                │
│  2. 生成测试数据                              │
│  3. 导入/创建                                 │
│  4. 前置计算/审批                             │
└──────────────────────────────────────────────┘
                    │
                    ▼
┌─ pytest erp_tests/ ──────────────────────────┐
│  5. test_dataset fixture                     │
│  6. 全量测试执行 (P0~P3)                     │
└──────────────────────────────────────────────┘
                    │
                    ▼
┌─ pytest_sessionfinish hook ──────────────────┐
│  7. 自动清理                                 │
└──────────────────────────────────────────────┘
```

### Flaky Test 策略

1. `pytest.ini` 含 `--reruns 2 --reruns-delay 5`
2. `test_quarantine.py` 含 `@pytest.mark.skip` 隔离模板
3. `README.md` 含 `## Flaky Test Strategy` 章节

### IMS UI 自动化注意事项

| 陷阱 | 表现 | 解决 |
|------|------|------|
| Ant Design 表格 td 比 th 多一列 | 数据提取永远返回 0 | `cells = cells[len(cells)-len(headers):]` |
| `button:has_text('同步')` 匹配不到 | CSS letter-spacing 返回 `'同 步'`，`has_text` 子串匹配 `'同步'` 不是 `'同 步'` 的子串 | 用 `_find_visible_button('同步')` 手动 strip 空格后再匹配（见下方模式） |
| `.ant-tabs-tab` 存在但全部 hidden | IMS 使用自定义 `.tab`/`.tab-wrap` 组件 | 用 `.tab-bar .tab` 定位 Tab |
| `.ant-modal` 等待超时 | 同步等危险操作使用 `.ant-popconfirm` 而非 `.ant-modal` | 用 `.ant-popconfirm` + `.ant-btn-primary`/`.ant-btn-default` |
| DatePicker 是 readonly input | `fill()` 超时 | `fill(value, force=True)` |
| Excel 导入字段列映射错位 | 预览报错/按钮 disabled | 确认字段列顺序与系统导入模板一致 |
| 异步任务进度不在预期容器 | 轮询永远找不到完成标记 | 搜索 `body` 全文 |
| `networkidle` 永远不触发 | `page.goto()` 超时 30s+ | 改用 `waitUntil='domcontentloaded'` + `waitForSelector`（后台 MP3/WebSocket 持续有请求） |
| Windows GBK 中文文本匹配失败 | `has_text('查询')` 找不到元素 | 设置 `PYTHONUTF8=1`；脚本第一行 `# -*- coding: utf-8 -*-` |
| 详情页按钮随订单状态变化 | 草稿/审核中/已审核/已确认状态按钮不同 | 按状态选择测试订单；参考 `ims-selector-collection.md` §10 按钮映射表 |
| 登录选择器 `input[placeholder*='账号']` 不可靠 | IMS 登录表单 placeholder 可能变化 | 用 ID 选择器 `#form_item_username` / `#form_item_password` |
| 企业选择 `has_text` 匹配不到 | 企业列表使用虚拟滚动，未滚动项不在 DOM | 先 `scrollTop = scrollHeight` 再按索引选（通常 `[-2]`） |

### IMS 按钮匹配模式: `_find_visible_button`

IMS 低代码按钮使用 CSS `letter-spacing` 导致 `inner_text()` 返回带空格的文本（如 `'同 步'`），Playwright 的 `has_text` 做子串匹配时 `'同步'` 不是 `'同 步'` 的子串，导致匹配失败。**推荐在所有 IMS Page Object 中使用以下模式**：

```python
def _find_visible_button(self, *texts):
    """查找包含指定文本的可见按钮（自动处理 CSS letter-spacing）。"""
    all_btns = self.page.locator('button:visible').all()
    for btn in all_btns:
        try:
            btn_text = (btn.inner_text() or '').replace(' ', '').replace('\xa0', '').strip()
            for t in texts:
                if t in btn_text:
                    return btn
        except Exception:
            continue
    return None

# 使用示例
sync_btn = self._find_visible_button('同步')        # 匹配 "同 步"
edit_btn = self._find_visible_button('变更', '编辑')  # 匹配任一
```

### IMS 弹窗模式: Popconfirm vs Modal

IMS 中两种弹窗的**选择器完全不同**：

| 对比 | Popconfirm（危险操作确认） | Modal（表单对话框） |
|------|-----------|-------|
| 容器 | `.ant-popconfirm` | `.ant-modal` |
| 消息 | `.ant-popconfirm-message-title` | `.ant-modal-body` |
| 确认按钮 | `.ant-popconfirm .ant-btn-primary` | `.ant-modal .ant-btn-primary` |
| 取消按钮 | `.ant-popconfirm .ant-btn-default` | `.ant-modal .ant-btn-default` |

```python
# Popconfirm 操作（同步、删除等二次确认）
def confirm_sync(self):
    self.page.wait_for_selector('.ant-popconfirm', timeout=5000)
    self.page.locator('.ant-popconfirm .ant-btn-primary').first.click()

# Modal 操作（表单填写等）
def confirm_modal(self):
    self.page.wait_for_selector('.ant-modal', timeout=5000)
    self.page.locator('.ant-modal .ant-btn-primary').first.click()
```

> ⚠️ **不要假设弹窗类型** — 必须通过 headed 浏览器实地点击触发后确认是 Popconfirm 还是 Modal。

---

## 6. 规范不可用时的默认规则

当本规范文件不完整时，使用以下默认规范：

| 维度 | 默认规范 |
|------|---------|
| 测试框架 | Playwright（推荐）或 pytest |
| 设计模式 | Page Object 模式 |
| 数据驱动 | CSV/JSON 参数化 |
| 断言方式 | 使用框架内置断言 |
| 报告格式 | HTML 报告 + JUnit XML |
