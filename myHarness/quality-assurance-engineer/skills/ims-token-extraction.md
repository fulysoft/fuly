# IMS SIT 环境 Token 自动获取技能

> **适用场景**: 无法通过用户名/密码直接调登录 API 获取 Token 时（如企业选择器、验证码等），通过 Playwright 浏览器自动化完成登录并提取 Token。
>
> **前置条件**: `.env` 中已配置 `SIT_USERNAME` / `SIT_PASSWORD`（用于浏览器登录）。
>
> **双重产出**: 一次登录同时产出 **API Token**（供 Step 5 接口测试）和 **浏览器登录态 storage_state**（供 Step 6 UI 自动化测试），避免重复登录。
>
> **PC / PAD 通用**: 本脚本通过 PC 端浏览器登录获取 Token。Token 附带的 `fuly-tenant-id` 可同时用于 PAD 终端 API 调用（PAD 端 Token 获取逻辑与 PC 端一致，详见 [§7 PAD Token 获取](#7-pad-token-获取)）。

---

## 1. 概述

IMS SIT 平台的登录流程包含三个步骤：
1. 输入用户名和密码
2. 在 Ant Design 虚拟滚动下拉框中选择目标企业
3. 点击登录

登录成功后，从后续请求的 Header 中提取 `authorization`、`fuly-tenant-id`、`fuly-user-id`，写入 `.env` 供 API 测试使用。

---

## 2. 执行脚本

```python
# scripts/ims_token_extractor.py
"""通过 Playwright 自动登录 IMS 并提取 Token"""

import os, sys, json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright


def extract_token(env_file: str, target_enterprise_index: int = -2):
    """
    Args:
        env_file: .env 文件路径（从中读取 SIT_USERNAME/SIT_PASSWORD）
        target_enterprise_index: 目标企业在下拉列表中的位置
            - 正数: 从顶部数（0-based）
            - 负数: 从底部数（-1 = 最后一个, -2 = 倒数第二个）
            默认 -2（合泰_测试通常位于倒数第二）

    产出:
        - 写入 .env: SIT_TOKEN, SIT_USER_ID, SIT_TENANT_ID, SIT_STORAGE_STATE
        - 写入文件: {env_file 同级目录}/.auth_state.json（Playwright storage_state）
    """
    # 1. 加载 .env 中的凭证
    env_path = Path(env_file)
    if not env_path.exists():
        print(f"ERROR: {env_file} 不存在")
        return

    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                os.environ[key] = val.strip()

    username = os.environ.get("SIT_USERNAME", "")
    password = os.environ.get("SIT_PASSWORD", "")

    if not username or not password:
        print("ERROR: SIT_USERNAME 或 SIT_PASSWORD 未在 .env 中配置")
        return

    # 2. Playwright 浏览器登录
    captured = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # 拦截所有请求，提取 auth headers
        def handle_route(route):
            headers = route.request.headers
            for h in ["authorization", "fuly-tenant-id", "fuly-user-id"]:
                if h in headers and headers[h]:
                    captured[h] = headers[h]
            route.continue_()

        page.route("**/*", handle_route)

        # Step 1: 打开登录页 → 填写用户名密码
        print("[1/6] 打开登录页面...")
        page.goto("http://test.fj.dtsimple.pro", timeout=30000)
        page.wait_for_timeout(3000)
        page.fill("#form_item_username", username)
        page.fill("#form_item_password", password)

        # Step 2: 打开企业选择器
        print("[2/6] 打开企业选择器...")
        page.click(".ant-select-selector")
        page.wait_for_timeout(1500)

        # Step 3: 滚动到目标企业（Ant Design 虚拟列表，需滚动才能渲染全部选项）
        dropdown = page.query_selector(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden)"
        )
        container = dropdown.query_selector(".rc-virtual-list-holder")

        # 先滚到底部
        container.evaluate("el => el.scrollTop = el.scrollHeight")
        page.wait_for_timeout(1000)

        # 选择目标企业
        options = dropdown.query_selector_all(".ant-select-item-option")
        target = options[target_enterprise_index]
        enterprise_name = target.inner_text()
        print(f"[3/6] 选择企业: {enterprise_name}")
        target.click()
        page.wait_for_timeout(500)

        # Step 4: 关闭下拉框 → 点击登录
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
        print("[4/6] 点击登录...")
        page.click("button.ant-btn-primary")
        page.wait_for_timeout(8000)

        # Step 5: 解析结果 & 保存登录态
        print(f"[5/6] 登录完成, URL: {page.url}")

        # 解码 JWT 确认租户
        auth = captured.get("authorization", "")
        if auth and " " in auth:
            tok = auth.split(" ")[1]
            payload_b64 = tok.split(".")[1] + "=="
            try:
                payload = json.loads(base64.b64decode(payload_b64))
                print(f"  JWT: tenantId={payload.get('tenantId')}, "
                      f"user={payload.get('userName')}")
            except Exception:
                pass

        print(f"  Tenant-ID: {captured.get('fuly-tenant-id', 'N/A')}")
        print(f"  User-ID:   {captured.get('fuly-user-id', 'N/A')}")

        # Step 6: 保存浏览器登录态（cookies + localStorage）供 UI 自动化测试复用
        storage_state_path = env_path.parent / ".auth_state.json"
        context.storage_state(path=str(storage_state_path))
        print(f"[6/6] 浏览器登录态已保存: {storage_state_path}")

        browser.close()

    # 3. 写入 .env
    if not captured.get("authorization"):
        print("\nERROR: 未能捕获 Token，请检查登录流程")
        return

    # 读取现有 .env 内容
    with open(env_path, encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []
    replaced = {"SIT_TOKEN": False, "SIT_USER_ID": False, "SIT_TENANT_ID": False, "SIT_STORAGE_STATE": False}
    for line in lines:
        for key in replaced:
            if line.startswith(f"{key}="):
                if key == "SIT_STORAGE_STATE":
                    new_lines.append(f"{key}={storage_state_path}\n")
                else:
                    new_lines.append(f"{key}={captured.get(key.lower().replace('sit_', '').replace('user_id', 'fuly-user-id').replace('tenant_id', 'fuly-tenant-id'), '')}\n")
                replaced[key] = True
                break
        else:
            new_lines.append(line)

    # 追加未替换的 key
    for key, done in replaced.items():
        if not done:
            if key == "SIT_STORAGE_STATE":
                new_lines.append(f"{key}={storage_state_path}\n")
            else:
                val = captured.get(key.lower().replace("sit_", ""), "")
                new_lines.append(f"{key}={val}\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    print("\n✅ Token 已写入 .env:")
    print(f"   SIT_TOKEN={captured['authorization'][:60]}...")
    print(f"   SIT_USER_ID={captured.get('fuly-user-id', '')}")
    print(f"   SIT_TENANT_ID={captured.get('fuly-tenant-id', '')}")
    print(f"   SIT_STORAGE_STATE={storage_state_path}")
    print(f"\n✅ 浏览器登录态已保存: {storage_state_path}")
    print(f"   UI 自动化测试可通过 storage_state 跳过登录，直接进入已认证状态。")


if __name__ == "__main__":
    env_file = sys.argv[1] if len(sys.argv) > 1 else "workflow/4227/.env"
    extract_token(env_file)
```

---

## 3. 使用方式

```bash
# 默认提取当前需求 Token
python scripts/ims_token_extractor.py workflow/4227/.env

# 指定企业位置（合泰_测试通常是倒数第二个）
python scripts/ims_token_extractor.py workflow/4227/.env -2
```

---

## 4. 核心原理

### 4.1 页面结构

| 元素 | 选择器 | 说明 |
|------|--------|------|
| 用户名输入框 | `#form_item_username` | Ant Design Input |
| 密码输入框 | `#form_item_password` | Ant Design Input Password |
| 企业选择器 | `.ant-select-selector` | Ant Design Select（点击后展开） |
| 下拉面板 | `.ant-select-dropdown` | 渲染在 body 下的 portal |
| 虚拟滚动容器 | `.rc-virtual-list-holder` | 需要 scroll 才能渲染全部选项 |
| 选项 | `.ant-select-item-option` | 每个企业一行 |
| 登录按钮 | `button.ant-btn-primary` | 主按钮 |

### 4.2 关键产出

| 产出 | Header / 来源 | 示例值 | 用途 |
|------|--------------|--------|------|
| `authorization` | HTTP Header | `Bearer eyJhbG...` | JWT Token（自动注入 API 请求） |
| `fuly-tenant-id` | HTTP Header | `20000012` | 租户 ID（合泰_测试 = 20000012） |
| `fuly-user-id` | HTTP Header | `812562...` | 用户 ID（IAMS 统一账号 ID） |
| `.auth_state.json` | `context.storage_state()` | JSON 文件 | **浏览器登录态**（cookies + localStorage），UI 自动化跳过登录 |

### 4.3 Ant Design 虚拟列表

由于 IMS 登录页使用 Ant Design 的虚拟滚动（Virtual List）渲染企业选择器，**未滚动到的选项不存在于 DOM 中**。因此必须：

1. 先滚动 `rc-virtual-list-holder` 的 `scrollTop` 到底部
2. 等待新选项渲染
3. 再按位置选择目标企业

已知企业列表顺序（SIT 环境，2026-08）:

| 序号 | tenantCode | 名称 |
|:---:|------|------|
| 0 | fengji_test | 丰基_测试 |
| 1 | ajn_test | AJN_测试 |
| 2 | psez_test | 普宁二_测试 |
| 3 | eddie_test | 艾捷_测试 |
| 4 | xmzl_test | 厦门_测试 |
| 5 | jmym_test | **荆门鹰美_测试** |
| 6 | anju_test | 安居_测试 |
| 7 | eddie2_test | 艾捷2_测试 |
| 8 | shenz_test | 申洲_测试 |
| 9 | gc_test | 丰基_gc_test |
| 10 | zhongy_test | 众一_测试 |
| 11 | HT_GC | **合泰_测试** |
| 12 | QH-GC | 千禾_测试 |

> **注意**: Ant Design 虚拟列表一次只渲染约 9 个选项，需先 `scrollTop = scrollHeight` 滚动到底部，再通过 `index` 定位目标企业。

### 4.4 .env 变量说明

| 变量 | 来源 | 说明 |
|------|------|------|
| `SIT_TOKEN` | `authorization` Header | 完整 Bearer Token — **Step 5 API 测试使用** |
| `SIT_USER_ID` | `fuly-user-id` Header | 用户 IAMS ID |
| `SIT_TENANT_ID` | `fuly-tenant-id` Header | 租户/企业 ID |
| `SIT_STORAGE_STATE` | `context.storage_state()` | **浏览器登录态文件路径 — Step 6 UI 自动化测试使用** |

- conftest.py 读取 `SIT_TOKEN` → 直接注入 `Authorization` Header，跳过 API 登录。
- UI 测试读取 `SIT_STORAGE_STATE` → `browser.new_context(storage_state=...)` 加载已认证的浏览器上下文，跳过 UI 登录。

---

## 5. 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 下拉选项只有 9-10 个 | 虚拟列表未渲染全部选项 | 增加滚动步数，或先滚到底再选 |
| 点不中目标企业 | 选项被遮挡 | `Escape` 关闭下拉后再点登录按钮 |
| Token 过期 | JWT 有效期有限 | 重新运行脚本提取新 Token |
| 企业位置变化 | 新增/删除了企业 | 先查看 `sysTenant/list` API 确认位置 |
| 页面加载慢 | 网络延迟 | 增加 `wait_for_timeout` 等待时间 |

---

## 6. conftest.py 集成方式

### 6.1 API 测试（Step 5）

```python
# conftest.py 中的 api_client fixture 优先使用 SIT_TOKEN
sit_token = os.environ.get("SIT_TOKEN", "")
if sit_token:
    client._token = sit_token
    client.session.headers.update({"Authorization": sit_token})
    client.session.headers.update({"fuly-tenant-id": os.environ.get("SIT_TENANT_ID", "")})
    client.session.headers.update({"fuly-user-id": os.environ.get("SIT_USER_ID", "")})
else:
    # 回退到 API 登录（仅无企业选择器的客户环境可用）
    auth_manager.get_token("pc", api_client=client)
```

### 6.2 UI 自动化测试（Step 6）

```python
# conftest.py 中的 browser_context fixture 复用已保存的登录态
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

@pytest.fixture(scope="session")
def browser_context():
    storage_state_path = os.environ.get("SIT_STORAGE_STATE", "")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        if storage_state_path and Path(storage_state_path).exists():
            # 加载已认证的浏览器上下文，跳过登录
            context = browser.new_context(storage_state=storage_state_path)
        else:
            # 回退：创建空白上下文，UI 测试自行处理登录
            context = browser.new_context()
        yield context
        browser.close()
```

> ⚠️ **storage_state 有效期**：与 JWT Token 有效期一致。Token 过期后 storage_state 中的 cookies 也失效，需要重新运行 `ims_token_extractor.py` 刷新。

---

## 7. PAD Token 获取

### 7.1 核心结论

**PAD 端 Token 获取逻辑与 PC 端一致**：使用相同的 Playwright 浏览器自动化脚本（`ims_token_extractor.py`），通过 PC 端登录页完成企业选择后，产出的 Token 即可用于 PAD 端 API 调用。

### 7.2 为什么 PAD 需要走 PC 端登录？

PAD 终端有独立的登录接口：

| 终端 | 登录接口 | 密码加密 | 企业上下文 |
|------|---------|:---:|:---:|
| PC | `POST /api/ims-auth/auth/login` | MD5 | 登录后选择企业 |
| PAD | `POST /api/ims-auth/auth/login-pad` | MD5 | 登录后选择企业 |

两种终端差异：

1. **PAD 直接调 login-pad API 获取的 Token 不含 `fuly-tenant-id`** — 企业上下文未选择，调用业务 API（如 rackEvent）会失败（如 `code=10280010`）
2. **必须通过浏览器登录页完成企业选择** — 选择后产出的 Token 才附带完整的 `fuly-tenant-id` Header
3. **Token 本身是 JWT + Header 组合** — `Authorization` Header 中的 JWT 包含 `tenantId`，同时需要 `fuly-tenant-id` Header 作为业务 API 调用的企业上下文

### 7.3 操作流程

```bash
# 1. 确保 .env 中配置了 SIT_USERNAME / SIT_PASSWORD
# 2. 运行 Token 提取脚本，指定目标企业位置
python scripts/ims_token_extractor.py workflow/{需求ID}/.env {企业序号}

# 示例：4042 荆门鹰美_测试（序号 5）
python scripts/ims_token_extractor.py workflow/4042/.env 5

# 示例：4227 合泰_测试（序号 11）
python scripts/ims_token_extractor.py workflow/4042/.env 11
```

### 7.4 PAD vs PC 测试对比

| 维度 | PC 端 | PAD 端 |
|------|-------|--------|
| API Token 获取 | 浏览器登录 → 选企业 → 提取 | **同 PC 端**（浏览器登录 → 选企业 → 提取） |
| UI 自动化登录态 | `storage_state` 直用 | `storage_state` 直用 |
| 业务 API 调用 | `Authorization + fuly-tenant-id` 双重 Header | 同左 |
| 关键差异 | — | 部分 PAD 专用 API 需额外验证端类型 |

### 7.5 已验证的 PAD 业务 API

| 模块 | API 路径 | 需求 | 验证结果 |
|------|---------|------|:---:|
| 缝制吊挂 | `POST /api/mes-production-sewing/sewingManagement/summary/rackEvent/normal` | 4042 | ✅ PAD Token (loginType=1) + 最佳智造 tenantId=1 可用 |

### 7.6 PAD vs PC 关键差异

| 差异项 | PC 端 | PAD 端 |
|--------|-------|--------|
| JWT loginType | `0` | **`1`** |
| rackEvent API 可用性 | ❌ loginType=0 Token 返回 10280010 | ✅ loginType=1 Token 正常 |
| 请求体时间字段 | `startTime` / `endTime` | `shijian` (ISO 8601 数组) + `dateStart` / `dateEnd` |
| 日期格式 | `"2026-08-01 00:00:00"` | `"2026/08/10 00:00:00"` (yyyy/MM/dd) |
| 响应数据结构 | `data.records[]` | `data.data[]` (嵌套 data) |
| 日期范围限制 | 未测试 | **≤ 约7天**，超限返回 10280010 |
| size 参数 | 正常 | **被忽略**，固定返回 20 条/页 |

### 7.7 PAD API 请求体模板

```json
{
  "filterInfo": {},
  "shijian": ["2026-08-03T16:00:00.000Z", "2026-08-10T15:59:59.999Z"],
  "eventType": null,
  "rackNo": null,
  "lineNo_stationNo": null,
  "stationAliasTarget": null,
  "stationAliasFinalTarget": null,
  "dateEnd": "2026/08/10 23:59:59",
  "dateStart": "2026/08/04 00:00:00",
  "lineNo": null,
  "stationNo": null,
  "page": 1,
  "size": 20
}
```

### 7.8 故障排查（PAD 专有）

| 问题 | 原因 | 解决 |
|------|------|------|
| PAD 业务 API 返回 `code=10280010` | Token 不含企业上下文 | 换用 Playwright PC 端登录获取的 Token（含 `fuly-tenant-id`） |
| PAD login-pad API 返回 `code=10040082` | 密码需 MD5 加密 | 使用 `hashlib.md5(password.encode()).hexdigest()` |
| 无法确定目标企业序号 | 企业列表有变动 | 脚本会打印全部选项文本，找到目标企业名称即可定位 |
