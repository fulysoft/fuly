"""交互式执行环境选择脚本

从 environments/*.yaml 动态加载所有可用环境，支持交互式选择和命令行直指。

Usage:
    python scripts/env_selector.py
    python scripts/env_selector.py --env sit
    python scripts/env_selector.py --list
"""

import argparse
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ENV_DIR = ROOT / "environments"
REQ_ID = os.environ.get("REQ_ID", "{REQ-ID}")


def load_all_envs() -> dict[str, dict]:
    """从 environments/ 目录加载所有可用环境。"""
    envs = {}
    if not ENV_DIR.exists():
        return envs
    for env_file in sorted(ENV_DIR.glob("*.yaml")):
        try:
            env = yaml.safe_load(env_file.read_text(encoding="utf-8"))
            key = env.get("key", env_file.stem)
            envs[key] = {
                "key": key,
                "description": env.get("description", ""),
                "type": env.get("type", ""),
                "url": env.get("url", ""),
                "config_file": str(env_file.relative_to(ROOT)),
                "has_enterprise_selector": env.get("ui", {}).get("login", {}).get("has_enterprise_selector", False),
                "enterprise_count": len(env.get("ui", {}).get("login", {}).get("enterprise_options", [])),
                "module_names_complete": bool(env.get("module_names")),
                "url_patterns_complete": bool(env.get("url_patterns")),
            }
        except Exception as e:
            print(f"⚠️  跳过无效环境文件 {env_file.name}: {e}")
    return envs


def display_env_table(envs: dict[str, dict]):
    """展示可用环境表格。"""
    print("\n" + "=" * 80)
    print("                    可选执行环境")
    print("=" * 80)
    print(f"{'#':<3} {'Key':<12} {'类型':<14} {'URL':<38} {'配置':<6}")
    print("-" * 80)
    for i, (key, env) in enumerate(envs.items(), 1):
        config_status = "✅" if env["module_names_complete"] and env["url_patterns_complete"] else "⚠️"
        print(f"{i:<3} {key:<12} {env['type']:<14} {env['url']:<38} {config_status:<6}")
    print("=" * 80)


def display_env_detail(env: dict):
    """展示单个环境详情。"""
    print(f"\n📋 环境详情: {env['key']}")
    print(f"   描述: {env['description']}")
    print(f"   类型: {env['type']}")
    print(f"   URL:  {env['url']}")
    print(f"   配置文件: {env['config_file']}")
    print(f"   企业选择器: {'有' if env['has_enterprise_selector'] else '无'}", end="")
    if env["has_enterprise_selector"]:
        print(f" ({env['enterprise_count']} 个企业)")
    else:
        print()
    print(f"   模块名配置: {'✅ 完整' if env['module_names_complete'] else '⚠️ 待采集'}")
    print(f"   URL Patterns: {'✅ 完整' if env['url_patterns_complete'] else '⚠️ 待采集'}")


def interactive_select(envs: dict[str, dict]) -> str:
    """交互式环境选择。"""
    env_list = list(envs.keys())

    display_env_table(envs)

    print("\n💡 提示:")
    print("   - 日常测试推荐选择 sit（标准测试环境）")
    print("   - 客户特定功能验证选择对应客户环境")
    print("   - ⚠️ 标记的环境部分配置待完善，可能影响自动化测试")

    while True:
        choice = input(f"\n🔍 请选择执行环境 [1-{len(env_list)}] (默认: 1=sit): ").strip()

        if choice == "":
            selected = "sit" if "sit" in envs else env_list[0]
            break

        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(env_list):
                selected = env_list[idx]
                break

        # 也支持直接输入环境 key
        if choice in envs:
            selected = choice
            break

        print(f"❌ 无效选择，请输入 1-{len(env_list)} 或环境 key")

    # 显示选中环境详情
    display_env_detail(envs[selected])

    # 警告确认
    if selected in ("xinji", "jingmen", "ajn", "kan", "hetai"):
        print(f"\n⚠️  您选择了客户模拟生产环境 '{selected}'")
        print("   注意：该环境数据不可重置，请谨慎操作！")
        confirm = input("   确认继续？(y/n, 默认 n): ").strip().lower()
        if confirm != 'y':
            print("已取消，请重新选择。")
            return interactive_select(envs)

    return selected


def write_env_marker(env_key: str, envs: dict[str, dict]):
    """写入当前环境标记文件和更新环境变量。"""
    env = envs[env_key]

    # 写入标记文件
    marker_path = ROOT / ".current_env"
    marker_path.write_text(
        f"env={env_key}\n"
        f"url={env['url']}\n"
        f"type={env['type']}\n"
        f"selected_at={__import__('datetime').datetime.now().isoformat()}\n",
        encoding="utf-8"
    )

    # 更新 test-config.yaml 中的 selected 字段
    config_path = ROOT / f"{REQ_ID}-test-config.yaml"
    if config_path.exists():
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        if "environment" in config:
            config["environment"]["selected"] = env_key
        config_path.write_text(yaml.dump(config, allow_unicode=True, default_flow_style=False), encoding="utf-8")

    print(f"\n✅ 环境已选择: {env_key}")
    print(f"   标记文件: {marker_path.relative_to(ROOT)}")
    print(f"   后续步骤将使用此环境执行。")
    print(f"   可使用环境变量 TEST_ENV={env_key} 覆盖此选择。")


def main():
    parser = argparse.ArgumentParser(description="交互式执行环境选择")
    parser.add_argument("--env", dest="env_name", default=None, help="直接指定环境 key（跳过交互）")
    parser.add_argument("--list", action="store_true", help="仅列出可用环境")
    args = parser.parse_args()

    envs = load_all_envs()
    if not envs:
        print("❌ 未找到任何环境配置文件。请在 environments/ 目录下创建环境配置。")
        print("   参考: environments/sit.yaml")
        return 1

    if args.list:
        display_env_table(envs)
        return 0

    # 直接指定环境
    if args.env_name:
        if args.env_name not in envs:
            print(f"❌ 环境 '{args.env_name}' 不存在。可用: {', '.join(envs.keys())}")
            return 1
        selected = args.env_name
        display_env_detail(envs[selected])
    else:
        selected = interactive_select(envs)

    write_env_marker(selected, envs)

    # 输出供 CI/CD 使用
    print(f"\n##[set-output env_name={selected}]##")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
