#!/usr/bin/env python3
"""IMS UI 选择器兼容性检查脚本

用途: 在 Step 4 预执行烟雾测试阶段，自动检测目标页面的可用选择器模式。
      避免 Playwright 脚本在运行时才发现选择器不兼容。

检测项:
    1. Ant Design 组件前缀 (ant- vs mts-)
    2. 按钮选择器 (.ant-btn-primary vs .mts-btn-primary)
    3. 路由模式 (Hash vs History)
    4. 关键页面元素可见性

使用方式:
    python scripts/selector_check.py --url http://test.fj.dtsimple.pro --env sit
    python scripts/selector_check.py --url http://test.fj.dtsimple.pro/pad --terminal pad

维护者: QA团队 | 创建日期: 2026-08-05
"""

import argparse
import sys
import time
from pathlib import Path

# =============================================================================
# 已知选择器变体
# =============================================================================
SELECTOR_VARIANTS = {
    "button_primary": [
        ".ant-btn-primary",       # 标准 Ant Design
        ".mts-btn-primary",       # IMS 定制前缀
        "button[type='submit']",  # 通用提交按钮
    ],
    "table": [
        ".ant-table",
        ".mts-table",
        "table",
    ],
    "input": [
        ".ant-input",
        ".mts-input",
        "input[type='text']",
    ],
    "modal": [
        ".ant-modal",
        ".mts-modal",
    ],
    "sidebar_menu": [
        ".ant-menu-item",
        ".mts-menu-item",
        ".sidebar-menu .menu-item",
    ],
}

# =============================================================================
# 选择器优先级（来自 automation-test-spec.md）
# =============================================================================
SELECTOR_PRIORITY = [
    ("getByRole", "语义角色，不受编码/语言影响"),
    ("getByLabel", "表单标签关联"),
    ("getByTestId", "专用测试标识"),
    ("getByText", "文本内容（需 UTF-8 环境）"),
    ("CSS Selector", "最后选择"),
]


def check_selector(page, selector: str) -> dict:
    """检查单个选择器是否在页面中有效"""
    try:
        count = page.locator(selector).count()
        return {
            "selector": selector,
            "available": count > 0,
            "element_count": count,
        }
    except Exception as e:
        return {
            "selector": selector,
            "available": False,
            "error": str(e),
        }


def detect_component_prefix(page) -> str:
    """检测 Ant Design 组件前缀"""
    if page.locator(".mts-btn-primary").count() > 0:
        return "mts-"
    if page.locator(".ant-btn-primary").count() > 0:
        return "ant-"
    return "unknown"


def detect_router_mode(url: str) -> str:
    """检测路由模式"""
    if "#/" in url:
        return "Hash (/#/...)"
    return "History (/...)"


def run_checks(page, url: str, terminal: str = "pc"):
    """运行所有兼容性检查"""
    print(f"\n{'='*60}")
    print(f"  IMS UI 选择器兼容性检查")
    print(f"  URL: {url} | 终端: {terminal}")
    print(f"{'='*60}\n")

    # 1. 页面加载
    print("  [1/5] 页面加载 ... ", end="", flush=True)
    start = time.time()
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=15000)
        elapsed = time.time() - start
        print(f"✅ ({elapsed:.1f}s, domcontentloaded)")
    except Exception as e:
        print(f"❌ {e}")
        return

    # 2. 组件前缀检测
    print("  [2/5] 组件前缀检测 ... ", end="", flush=True)
    prefix = detect_component_prefix(page)
    print(f"✅ 前缀: {prefix}")

    # 3. 选择器变体检测
    print("  [3/5] 选择器变体检测:")
    for category, selectors in SELECTOR_VARIANTS.items():
        best = None
        for sel in selectors:
            result = check_selector(page, sel)
            if result["available"]:
                best = result
                break
        status = f"✅ {best['selector']} ({best['element_count']} elements)" if best else "❌ 无一可用"
        print(f"       {category}: {status}")

    # 4. 路由模式
    print("  [4/5] 路由模式 ... ", end="", flush=True)
    mode = detect_router_mode(page.url)
    print(f"✅ {mode}")

    # 5. 编码环境
    print("  [5/5] 中文文本渲染 ... ", end="", flush=True)
    try:
        # 检查页面是否包含中文字符
        body_text = page.locator("body").inner_text()
        has_chinese = any("一" <= c <= "鿿" for c in body_text)
        if has_chinese:
            print("✅ 中文正常渲染")
        else:
            print("⚠️ 未检测到中文内容（可能尚未登录）")
    except Exception as e:
        print(f"⚠️ {e}")

    # 汇总
    print(f"\n{'='*60}")
    print(f"  推荐配置:")
    print(f"    组件前缀: {prefix}")
    print(f"    路由模式: {mode}")
    print(f"    选择器优先级: getByRole > getByLabel > getByTestId > getByText > CSS")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="IMS UI 选择器兼容性检查"
    )
    parser.add_argument("--url", required=True, help="目标页面 URL")
    parser.add_argument("--terminal", default="pc", help="终端类型 (pc/pad/pda)")
    parser.add_argument("--headless", action="store_true", default=True,
                        help="无头模式 (默认)")
    parser.add_argument("--no-headless", action="store_true",
                        help="显示浏览器窗口")

    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ Playwright 未安装。请运行: pip install playwright && playwright install chromium")
        sys.exit(1)

    headless = not args.no_headless
    print(f"  启动浏览器 (headless={headless})...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            locale="zh-CN",
        )
        page = context.new_page()
        page.set_default_timeout(10000)

        try:
            run_checks(page, args.url, args.terminal)
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
