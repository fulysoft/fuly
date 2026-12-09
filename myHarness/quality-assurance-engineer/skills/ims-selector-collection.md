# IMS 低代码页面选择器采集技能

> **适用场景**: 编写 IMS 平台 E2E UI 自动化测试时，需要获取低代码页面的真实 DOM 选择器（按钮、弹窗、表格、Toast 等），通过 headed Playwright 浏览器实地采集并验证。
>
> **前置条件**: `.env` 中已配置 `SIT_USERNAME` / `SIT_PASSWORD`（用于 UI 登录），Playwright 已安装。

---

## 1. 概述

IMS PC 端使用自研低代码平台构建，页面由 `mts-` 前缀的自定义组件（`mts-list`、`mts-btn` 等）与 Ant Design 组件混合渲染。页面路由、组件属性、事件绑定均由后端配置驱动，无法通过阅读前端源码推断选择器。

**核心原则: 一切选择器必须经过 headed 浏览器实地验证，不得猜测。**

---

## 2. 认证机制: localStorage 注入 vs 真实 UI 登录

### 2.1 localStorage Token 注入不生效（重要）

IMS 前端使用 **Cookie 认证**，不在客户端读取 `localStorage` 中的 token。

```python
# ❌ 此方式无效 —— IMS 前端不读取 localStorage
page.evaluate("""() => {
    localStorage.setItem('token', 'xxx');
    localStorage.setItem('tenantId', '1');
    localStorage.setItem('userId', '1');
}""")
page.goto("http://test.fj.dtsimple.pro/pc/#/production/plan/order/detail?id=...")
# → 重定向到 /pc/#/login
```

虽然 API 调用可以通过 Bearer Token 认证，但**浏览器端的页面访问必须走真实 UI 登录**。

### 2.2 真实 UI 登录流程（REQ-4227 实测验证）

```python
def do_ui_login(page: Page):
    """IMS PC 端真实 UI 登录 — 经过 SIT 环境验证的选择器"""
    page.goto("http://test.fj.dtsimple.pro", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(3000)

    # 如果不在登录页，说明已有有效 session
    if "/login" not in page.url:
        return

    # Step 1: 填写凭证（已验证: 使用 ID 选择器，比 placeholder 匹配更可靠）
    page.fill("#form_item_username", USERNAME)
    page.fill("#form_item_password", PASSWORD)

    # Step 2: 选择企业（企业列表使用虚拟滚动 rc-virtual-list）
    page.click(".ant-select-selector")
    page.wait_for_timeout(1500)
    dropdown = page.query_selector(".ant-select-dropdown:not(.ant-select-dropdown-hidden)")
    if dropdown:
        # 虚拟列表需先滚动到底部才能看到所有选项
        container = dropdown.query_selector(".rc-virtual-list-holder")
        if container:
            container.evaluate("el => el.scrollTop = el.scrollHeight")
            page.wait_for_timeout(1000)
        options = dropdown.query_selector_all(".ant-select-item-option")
        if options and len(options) >= 2:
            options[-2].click()  # -2 = 合泰_测试（倒数第二个）
            page.wait_for_timeout(500)

    # Step 3: 关闭下拉框并提交
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    page.click("button.ant-btn-primary")  # 登录按钮（主按钮，语义唯一）
    page.wait_for_timeout(10000)
```

**已验证选择器**:

| 元素 | 选择器 | 说明 |
|------|--------|------|
| 企业选择器触发 | `.ant-select-selector` | Ant Design Select |
| 企业选择下拉 | `.ant-select-dropdown:not(.ant-select-dropdown-hidden)` | 可见的下拉面板 |
| 企业选项容器 | `.rc-virtual-list-holder` | 虚拟滚动容器，需先 scrollToBottom |
| 企业选项 | `.ant-select-item-option`（按索引 `[-2]` 选取） | `has-text('合泰_测试')` 不可靠，用索引 |
| 账号输入框 | `#form_item_username` | **ID 选择器**，比 placeholder 匹配可靠 |
| 密码输入框 | `#form_item_password` | **ID 选择器** |
| 登录按钮 | `button.ant-btn-primary` | 登录页唯一的主按钮 |

> ⚠️ **修正**: 早期文档中使用 `input[placeholder*='账号']` 和 `button:has-text('登 录')`，
> 在 IMS SIT 环境中实测不可靠。ID 选择器 `#form_item_username` / `#form_item_password`
> 是 IMS 登录表单的稳定标识，`button.ant-btn-primary` 是登录页唯一主按钮。

### 2.3 Session 复用策略

```python
# conftest.py — session 级别复用登录状态
@pytest.fixture(scope="session")
def browser_context(browser):
    """整个测试会话复用同一个已登录的浏览器上下文"""
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        locale="zh-CN",
    )
    temp_page = context.new_page()
    do_ui_login(temp_page)
    temp_page.close()
    yield context
    context.close()

@pytest.fixture
def page(browser_context):
    """每个测试独立 page，共享已登录的 context"""
    page = browser_context.new_page()
    yield page
    page.close()
```

这比每个测试都重新登录快约 8 秒。

---

## 3. 页面路由发现

### 3.1 仪表盘快捷入口导航

IMS 仪表盘（`/pc/#/home/dashboard`）的"常用功能"区域包含模块快捷入口，点击可进入对应模块。

```python
# 从仪表盘导航到目标模块
def navigate_via_dashboard(page, module_name: str) -> str:
    """点击仪表盘快捷入口，获取目标模块 URL"""
    page.goto(f"{BASE_URL}/pc/#/home/dashboard")
    page.wait_for_timeout(5000)

    # 通过 JavaScript 定位并点击
    result = page.evaluate(f"""(moduleName) => {{
        const spans = document.querySelectorAll('span');
        for (const span of spans) {{
            if (span.textContent.trim() === moduleName) {{
                let parent = span.parentElement;
                while (parent && !parent.classList.contains('cursor-pointer')) {{
                    parent = parent.parentElement;
                }}
                if (parent) {{
                    parent.click();
                    return {{ success: true, url: window.location.href }};
                }}
            }}
        }}
        return {{ success: false }};
    }}""", module_name)

    page.wait_for_timeout(5000)
    return page.url
```

### 3.2 路由模式

| 页面类型 | URL 模式 | 示例 |
|----------|---------|------|
| 仪表盘 | `/pc/#/home/dashboard` | 登录后默认首页 |
| 列表页 | `/pc/#/{module}/{sub}/order` | `/pc/#/production/plan/order` |
| 详情页 | `/pc/#/{module}/{sub}/order/detail?id={id}` | `/pc/#/production/plan/order/detail?id=81514...` |

### 3.3 路由验证

```python
# 验证 URL 是否可达
page.goto(url)
page.wait_for_timeout(5000)
body = page.locator("body").inner_text()

# 常见失败模式
if "404" in body or "页面不存在" in body:
    print("URL 返回 404 — 路由错误")
if "账号密码登录" in body:
    print("重定向到登录页 — 认证失效")
```

**教训**: 不要猜测 URL 路径。REQ-4216 中 `/pc/#/production/order/detail` 是错误的，正确路径是 `/pc/#/production/plan/order/detail`。必须通过仪表盘导航或低代码页面配置来确认。

---

## 4. 选择器采集

### 4.1 IMS 按钮文字的空格规则与匹配策略（关键发现）

IMS 低代码平台渲染的按钮使用 CSS `letter-spacing` 导致中文字符之间**渲染出空格**，但 `textContent` 中并无空格。这导致 Playwright 的 `has_text` 匹配失败。

| 实际渲染 | DOM textContent | `has_text('同步')` | `has_text('同 步')` |
|----------|----------------|:---:|:---:|
| `同 步` | `同 步` | ❌ 不匹配 | ✅ 匹配 |
| `返 回` | `返 回` | ❌ 不匹配 | ✅ 匹配 |
| `提交审核` | `提交审核` | ✅ 匹配 | — |

> 📌 **规律**: 两字中文按钮 `inner_text()` 返回带空格的文本（如 `'同 步'`），四字及以上通常无空格。**`has_text` 做子串匹配，`'同步'` 不是 `'同 步'` 的子串，因此匹配失败。**

**推荐方案: `_find_visible_button()` 手动匹配**

```python
def _find_visible_button(self, *texts):
    """查找包含指定文本的可见按钮（自动处理 CSS letter-spacing）。

    遍历所有可见按钮，将按钮文本去除空格后再匹配。
    这绕过了 Playwright has_text 无法处理 CSS letter-spacing 的限制。
    """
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
sync_btn = self._find_visible_button('同步')   # 匹配 "同 步"
edit_btn = self._find_visible_button('变更', '编辑')  # 匹配任一
```

> ⚠️ **不推荐** `button:has-text('同 步')` — 虽然带空格的写法能匹配，但按钮文本的空格格式不稳定（两字有、三字视情况、四字无）。不如用 `_find_visible_button` 统一处理。

### 4.2 Tab 选择器: 自定义组件不是 `.ant-tabs-tab`

**关键发现**: IMS 详情页的 Tab 使用**自定义 `.tab`/`.tab-wrap` 组件**，不是 Ant Design 的 `.ant-tabs-tab`。

```python
# ❌ 错误: IMS 页面中 .ant-tabs-tab 存在但全部 hidden
tabs = page.locator('.ant-tabs-tab').all()  # 返回 33 个，全部不可见

# ✅ 正确: 使用自定义 .tab-bar 组件
page.wait_for_selector('.tab-bar', timeout=15000)
main_tabs = page.locator('.tab-bar').first.locator('.tab').all()
# Tab 顺序: 基本信息(0), 颜色尺码(1), 部位尺寸(2), 工艺要求(3), 生产工序(5), ...

# 按索引或文本匹配定位
tabs[3].click()  # 工艺要求 Tab
# 或文本匹配（处理空格）
for tab in main_tabs:
    if '工艺要求' in (tab.inner_text() or '').replace(' ', ''):
        tab.click()
        break
```

> 📌 **注意**: IMS 详情页有 13 个 Tab，其中两个都叫"工艺要求"（索引 3 和 4），功能不同。按索引选择第一个。

```python
"""IMS 页面选择器采集脚本"""
from playwright.sync_api import sync_playwright

def collect_selectors(url: str, po_id: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=40)
        context = browser.new_context(viewport={"width": 1920, "height": 1080}, locale="zh-CN")
        page = context.new_page()
        page.set_default_timeout(15000)

        # ① 登录（参见 §2.2）
        do_ui_login(page)

        # ② 导航到目标页面
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(8000)

        # ③ 采集所有按钮
        print("=== 所有可见按钮 ===")
        for btn in page.locator("button").all():
            if not btn.is_visible():
                continue
            text = btn.inner_text().strip()
            cls = (btn.get_attribute("class") or "")[:150]
            disabled = btn.is_disabled()
            if text:
                print(f"  '{text}' -> disabled={disabled}")
                print(f"       class='{cls}'")

        # ④ 采集表格结构
        print("\n=== 表格 ===")
        for i, table in enumerate(page.locator("table").all()[:5]):
            if not table.is_visible():
                continue
            headers = [h.inner_text().strip() for h in table.locator("th").all()[:15]]
            rows = table.locator("tbody tr:not(.ant-table-measure-row)").all()
            print(f"  Table[{i}]: headers={headers} rows={len(rows)}")

        # ⑤ 采集表单字段
        print("\n=== 表单字段 ===")
        for item in page.locator(".ant-descriptions-item, .ant-form-item").all()[:20]:
            if not item.is_visible():
                continue
            label = item.locator(".ant-descriptions-item-label, .ant-form-item-label label").first
            if label.is_visible():
                print(f"  {label.inner_text().strip()}")

        # ⑥ 交互: 点击目标按钮捕获弹窗
        sync_btn = page.locator("button:has-text('同 步')").first
        if sync_btn.is_visible():
            sync_btn.click()
            page.wait_for_timeout(3000)

            # 弹窗分析
            print("\n=== Popconfirm 弹窗 ===")
            for sel in [".ant-popconfirm-message-title", ".ant-popconfirm-message"]:
                el = page.locator(sel).first
                if el.is_visible():
                    print(f"  {sel}: '{el.inner_text()}'")

            # 弹窗按钮
            for btn in page.locator(".ant-popconfirm button, .ant-popover button").all():
                if btn.is_visible():
                    print(f"  popconfirm btn: '{btn.inner_text().strip()}'")

            # 关闭弹窗
            page.locator("button:has-text('取 消')").first.click()

        # ⑦ 保存完整 HTML 供离线分析
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(page.content())

        # ⑧ 截图留证
        page.screenshot(path="page_full.png", full_page=True)

        browser.close()
```

### 4.3 通用选择器参考

| 元素类型 | 可靠选择器 | 备注 |
|----------|-----------|------|
| 按钮 | `button:has-text('按 钮 文 字')` | 注意空格 |
| 表格头 | `.ant-table-thead th` | Ant Design Table |
| 表格行 | `tbody tr:not(.ant-table-measure-row)` | 排除测量行 |
| 表单标签 | `.ant-form-item-label label` | Ant Design Form |
| 描述标签 | `.ant-descriptions-item-label` | Ant Design Descriptions |
| Popconfirm | `.ant-popconfirm` | 弹出确认框 |
| Popconfirm 消息 | `.ant-popconfirm-message-title` | 弹窗文案 |
| Popconfirm 取消 | `.ant-popconfirm button:has-text('取 消')` | class=ant-btn-default |
| Popconfirm 确认 | `.ant-popconfirm button:has-text('确 定')` | class=ant-btn-primary |
| Message Toast | `.ant-message` | 轻量提示 |
| Message 内容 | `.ant-message-notice-content` | 提示文案 |
| 面包屑 | `.ant-breadcrumb` | 页面路径 |
| 选择器 | `.ant-select-selector` | 下拉选择 |
| 下拉选项 | `.ant-select-item-option` | 下拉菜单项 |
| Tab | `.ant-tabs-tab-btn` | 标签页 |
| 卡片容器 | `.ant-card-body` | 卡片内内容 |

### 4.4 低代码组件识别

IMS 低代码平台使用 `mts-` 前缀的 class：

```html
<!-- 列表容器 -->
<div class="mts-list" id="702647415177650176" component="FastMenuItem" ...>

<!-- 按钮 -->
<button class="css-1eawugw ant-btn ant-btn-default mts-btn">同 步</button>
<button class="css-1eawugw ant-btn ant-btn-primary mts-btn">提交审核</button>
```

低代码页面在 DOM 属性中携带元数据，可用于深入分析：

| 属性 | 示例值 | 用途 |
|------|--------|------|
| `component` | `FastMenuItem` | 组件类型（列表、卡片等） |
| `areatype` | `DATA_LIST` | 区域类型 |
| `pageid` | `702647413298601984` | 所属页面 ID |
| `id` | `702647415177650176` | 组件实例 ID |
| `api` | `async(a={})=>Gf.request(...` | 数据源 API |
| `linkpageareas` | 跳转目标配置 | 点击导航目标 |

---

## 5. 交互测试模板

### 5.1 Popconfirm 二次确认（重要：不是 Modal）

IMS 同步等危险操作使用 Ant Design **Popconfirm**（`.ant-popconfirm`），**不是** Modal（`.ant-modal`）。两者选择器完全不同：

| 对比 | Popconfirm | Modal |
|------|-----------|-------|
| 容器选择器 | `.ant-popconfirm` | `.ant-modal` |
| 消息选择器 | `.ant-popconfirm-message-title` | `.ant-modal-body` |
| 确认按钮 | `.ant-popconfirm .ant-btn-primary` | `.ant-modal .ant-btn-primary` |
| 取消按钮 | `.ant-popconfirm .ant-btn-default` | `.ant-modal button:has-text('取 消')` |

**IMS 工艺要求同步 Popconfirm（REQ-4227 实测）**:

```
文案: "同步将覆盖当前页面内容，是否继续？"
按钮: [否] (ant-btn-default)  [是] (ant-btn-primary)
```

```python
# ✅ 已验证的 Popconfirm 选择器（通用模式）

def confirm_popconfirm(page):
    """点击 Popconfirm 的确认按钮（是/确定）"""
    page.wait_for_selector('.ant-popconfirm', timeout=5000)
    page.locator('.ant-popconfirm .ant-btn-primary').first.click()
    page.wait_for_timeout(1500)

def cancel_popconfirm(page):
    """点击 Popconfirm 的取消按钮（否/取消）"""
    page.wait_for_selector('.ant-popconfirm', timeout=5000)
    page.locator('.ant-popconfirm .ant-btn-default').first.click()
    page.wait_for_timeout(1500)

def get_popconfirm_text(page) -> str:
    """获取 Popconfirm 消息文案"""
    page.wait_for_selector('.ant-popconfirm-message-title', timeout=5000)
    return page.locator('.ant-popconfirm-message-title').first.text_content() or ""

# 交互流程
def trigger_and_verify_popconfirm(page):
    # 1. 点击触发按钮（使用 _find_visible_button 避免 has_text 问题）
    page.locator("button:visible").filter(has_text="同步").first.click()  # 或 _find_visible_button('同步').click()
    page.wait_for_timeout(2000)

    # 2. 验证 Popconfirm（不是 Modal）出现
    assert page.locator(".ant-popconfirm").first.is_visible()

    # 3. 验证文案
    msg = get_popconfirm_text(page)
    assert "同步" in msg

    # 4. 取消: 点击 .ant-btn-default（"否"/"取消"）
    cancel_popconfirm(page)
    assert not page.locator(".ant-popconfirm").first.is_visible()
```

> ⚠️ **关键区别**: 不同操作的 Popconfirm 按钮文字不同：
> - 同步工艺要求: "否" / "是"
> - 通用删除确认: "取 消" / "确 定"
>
> **不要依赖按钮文字**，使用 `.ant-btn-primary`（确认）和 `.ant-btn-default`（取消）按 CSS class 区分更可靠。

### 5.2 Message/Toast 提示

```python
def wait_for_message(page, timeout=8000) -> str:
    """等待并获取 toast 提示内容"""
    try:
        msg = page.locator(".ant-message-notice-content").first
        msg.wait_for(state="visible", timeout=timeout)
        return msg.inner_text().strip()
    except Exception:
        return ""
```

---

## 6. 状态相关选择器验证

IMS 页面中按钮/元素的可见性受订单状态影响。必须验证多状态：

### 6.1 验证矩阵

| 状态 | 预期行为 | 验证订单 |
|------|---------|---------|
| 草稿 (0) | 同步按钮可见、保存按钮可见、提交审核可见 | PO_VALID_DRAFT |
| 完成 (40) | 同步按钮隐藏、提交审核隐藏 | PO_COMPLETED |
| 无关联SO (0) | 同步按钮可见、确认后返回错误提示 | PO_NO_SALES_ORDER |

### 6.2 验证脚本

```python
# 遍历多个订单验证状态差异
for label, po_id in [("草稿", PO_DRAFT), ("完成", PO_COMPLETED)]:
    page.goto(f"{BASE_URL}/pc/#/production/plan/order/detail?id={po_id}")
    page.wait_for_timeout(8000)

    sync_visible = page.locator("button:has-text('同 步')").first.is_visible()
    print(f"{label}: sync_btn_visible={sync_visible}")
```

**REQ-4216 验证结果**:
- 草稿 (0): 同步按钮**可见且可点击**
- 无SO (0): 同步按钮**可见且可点击**
- 完成 (40): 同步按钮**隐藏**（不在 DOM 中渲染）

---

## 7. 完整采集脚本

参见 `scripts/collect_selectors.py`（本次 REQ-4216 实践产出），包含：
- 真实 UI 登录
- 多订单类型遍历
- 按钮/表格/表单/Popconfirm 全量采集
- HTML 源码保存
- 截图链（登录→列表→详情→弹窗）

---

## 8. Page Object 生成

采集完成后，将验证选择器写入 Page Object：

```python
class ProductionOrderPage:
    """IMS 生产订单详情页 — 工艺要求模块 Page Object"""

    # ── 导航 ──
    def navigate_to_order(self, base_url: str, order_id=None, order_code=None):
        """导航到生产订单详情页（已验证路由: /#/production/plan/order/detail?id={id}）"""
        if order_id:
            url = f"{base_url}/#/production/plan/order/detail?id={order_id}"
        elif order_code:
            url = f"{base_url}/#/production/plan/order/detail?code={order_code}"
        else:
            raise ValueError("order_id or order_code required")
        self.page.goto(url, wait_until="domcontentloaded")
        self.page.wait_for_timeout(3000)

    def switch_to_workmanship_tab(self):
        """切换到工艺要求 Tab（IMS 自定义 .tab 组件，不是 .ant-tabs-tab）"""
        self.page.wait_for_selector('.tab-bar', timeout=15000)
        tabs = self.page.locator('.tab-bar').first.locator('.tab').all()
        for tab in tabs:
            if '工艺要求' in (tab.inner_text() or '').replace(' ', ''):
                tab.click()
                self.page.wait_for_timeout(2000)
                return

    # ── 按钮检测（自动处理 CSS letter-spacing）──
    def _find_visible_button(self, *texts):
        """查找可见按钮，自动 strip 空格后匹配"""
        for btn in self.page.locator('button:visible').all():
            try:
                btn_text = (btn.inner_text() or '').replace(' ', '').replace('\xa0', '').strip()
                for t in texts:
                    if t in btn_text:
                        return btn
            except Exception:
                continue
        return None

    # ── 同步按钮（仅草稿状态）──
    def is_sync_button_visible(self) -> bool:
        return self._find_visible_button('同步') is not None

    def click_sync(self):
        btn = self._find_visible_button('同步')
        if btn:
            btn.click()

    # ── Popconfirm 确认弹窗（不是 Modal）──
    def confirm_popconfirm(self):
        self.page.wait_for_selector('.ant-popconfirm', timeout=5000)
        self.page.locator('.ant-popconfirm .ant-btn-primary').first.click()

    def cancel_popconfirm(self):
        self.page.wait_for_selector('.ant-popconfirm', timeout=5000)
        self.page.locator('.ant-popconfirm .ant-btn-default').first.click()

    def get_popconfirm_text(self) -> str:
        self.page.wait_for_selector('.ant-popconfirm-message-title', timeout=5000)
        return self.page.locator('.ant-popconfirm-message-title').first.text_content() or ""

    # ── 表格操作（草稿状态）──
    def click_add_row(self):
        self._find_visible_button('新增').click()

    def click_save(self):
        self._find_visible_button('保存').click()

    def is_table_empty(self) -> bool:
        text = self.page.locator('.ant-table').first.text_content() or ""
        return '暂无数据' in text

    # ── Toast 提示 ──
    def get_toast_message(self) -> str:
        try:
            self.page.wait_for_selector('.ant-message-notice-content', timeout=5000)
            return self.page.locator('.ant-message-notice-content').first.text_content() or ""
        except Exception:
            return ""
```

---

## 9. 常见问题与排查

| 问题 | 原因 | 解决 |
|------|------|------|
| localStorage 注入后仍跳转登录页 | IMS 使用 Cookie 认证 | 改走真实 UI 登录 |
| `button:has-text('同步')` 匹配不到 | CSS letter-spacing 导致 `inner_text()` 返回 `'同 步'`，`has_text` 做子串匹配时 `'同步'` 不是 `'同 步'` 的子串 | 用 `_find_visible_button('同步')` 手动 strip 空格后再匹配；或用 `button:has-text('同 步')` |
| `button:has-text('同 步')` 仍匹配不到 | `has_text` 在某些 Playwright 版本对中文+空格匹配不稳定 | 改用遍历 `button:visible` + `replace(' ', '')` 手动匹配（见 §4.1） |
| `.ant-tabs-tab` 元素存在但全部 hidden | IMS 使用自定义 `.tab`/`.tab-wrap` 组件，不是 `.ant-tabs-tab` | 用 `.tab-bar .tab` 定位（见 §4.2） |
| `.ant-modal` 等待超时 | IMS 同步等操作使用 Popconfirm（`.ant-popconfirm`），不是 Modal | 用 `.ant-popconfirm` 替代 `.ant-modal`（见 §5.1） |
| 导航到详情页返回 404 | URL 路由拼写错误 | 通过仪表盘菜单导航确认正确路由 |
| 表格行数为 0 | 第一个 tr 是 `ant-table-measure-row`（隐藏测量行） | 用 `tr:not(.ant-table-measure-row)` 过滤 |
| `get_by_role("button", name="同步")` 无效 | 低代码按钮没有正确的 ARIA role | 改用 `button:visible` 遍历 + 文本匹配 |
| Popconfirm 弹窗找不到 | 弹窗渲染在 `body` 下（portal），不在触发按钮的父容器内 | 用 `.ant-popconfirm` 全局选择 |
| Popconfirm 关闭后页面跳转 | 确认按钮可能触发页面刷新 | 测试中 `wait_for_timeout(5000)` 等待刷新完成 |
| 中文乱码（GBK 编码错误） | Windows 终端默认 GBK | 设置 `PYTHONUTF8=1` + `PYTHONIOENCODING=utf-8`，脚本第一行 `# -*- coding: utf-8 -*-` |
| 企业选择器 `has_text` 匹配不到 | 企业列表使用虚拟滚动（`rc-virtual-list`），未滚动到的选项不在 DOM 中 | 先 `evaluate("el => el.scrollTop = el.scrollHeight")` 滚动到底部再选 |
| 详情页按钮随状态变化 | 草稿/审核中/已审核/已确认四种状态的按钮不同 | 参考 §10 订单状态按钮映射 |

---

## 10. 生产订单工艺要求 Tab 按钮状态映射（REQ-4227 产出）

IMS 生产订单详情页 → 工艺要求 Tab 的按钮**随订单状态变化**：

| 状态 | 编码 | 按钮 | 编辑权限 |
|------|:---:|------|:---:|
| 草稿 | 0 | 返回, 打印, 导出, 提交审核, **同步**, 导入, 复制, 保存, 批量删除, 新增 | ✅ 可编辑 |
| 审核中 | 10 | 返回, 打印, 导出, 反审核, 驳回, 通过, 批注 | ❌ 只读 |
| 已审核 | 20 | 返回, 打印, 导出, 反生效, 发布, 批注 | ❌ 只读 |
| 已确认 | 30 | 返回, 打印, 导出, 反发布, 发起领料, 生成办单, 批注 | ❌ 只读 |

**关键推论**:
- **"同步"按钮仅在草稿(0)状态可见** — 其他状态不渲染
- **没有"编辑/变更"按钮** — 草稿态直接可编辑表格，非草稿态只读
- **工艺要求使用 Ant Design Table** — 不是富文本编辑器（列: 要求项/要求说明/英文/高棉语/操作）
- **表格初始为空（暂无数据）** — 需同步或手动新增才有行数据

```python
# 快速检测当前订单状态
def get_order_status_from_buttons(page) -> str:
    """根据按钮推断订单状态"""
    btns = page.locator('button:visible').all()
    btn_texts = set()
    for b in btns:
        try:
            btn_texts.add((b.inner_text() or '').replace(' ', ''))
        except Exception:
            pass
    if '同步' in btn_texts:
        return 'draft(0)'
    if '反审核' in btn_texts:
        return 'review(10)'
    if '反生效' in btn_texts:
        return 'approved(20)'
    if '反发布' in btn_texts:
        return 'confirmed(30)'
    return 'unknown'
```

---

## 10. 适用边界

| 适用 | 不适用 |
|------|--------|
| IMS PC 端低代码页面 | 移动端 (PAD/PDA) 页面 |
| SIT 环境（数据可控） | 生产环境 |
| 需要 UI 交互验证的测试 | 纯 API 测试（用 API 测试技能） |
| Ant Design + mts- 组件页面 | 纯自定义 Canvas 渲染页面 |
| 登录后可见的页面 | 需要额外权限审批的页面 |

---

## 11. 与测试工作流集成

本技能在 QA 测试工作流 Step 6（自动化测试）中使用：

```
Step 5 (API 测试)
    ↓
Step 6 (自动化测试)
    ├── 1. 分析测试用例 → 识别需 UI 交互的用例
    ├── 2. 本技能: 启动 headed 浏览器采集选择器
    ├── 3. 验证多状态下的按钮/弹窗/表格行为
    ├── 4. 生成 Page Object (写入验证选择器)
    ├── 5. 编写 UI 测试脚本
    └── 6. 执行测试 & 生成报告
    ↓
Step 7 (测试执行与缺陷)
```

在 `CLAUDE.md` 技能表中注册：

```markdown
| IMS 选择器采集 | .claude/skills/ims-selector-collection.md | Step 6: 自动化测试（UI 选择器） |
```
