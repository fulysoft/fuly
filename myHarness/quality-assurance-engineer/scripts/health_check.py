"""Environment health check — multi-environment support.

环境定义从 environments/*.yaml 动态加载，无需硬编码环境列表。

Usage:
    python scripts/health_check.py --env sit
    python scripts/health_check.py --env uat
    python scripts/health_check.py --env xinji
    python scripts/health_check.py              # uses selected from config
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import yaml

try:
    import requests
except ImportError:
    requests = None

ROOT = Path(__file__).resolve().parents[1]
REQ_ID = os.environ.get("REQ_ID", "{REQ-ID}")
CONFIG = ROOT / f"{REQ_ID}-test-config.yaml"
ENV_DIR = ROOT / "environments"          # 独立环境配置文件目录
PLACEHOLDER_PREFIX = "{待确认:"


def load_config() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def load_env_keys() -> list[str]:
    """从 environments/ 目录动态发现所有可用环境 key。"""
    if not ENV_DIR.exists():
        return []
    keys = []
    for env_file in sorted(ENV_DIR.glob("*.yaml")):
        env = yaml.safe_load(env_file.read_text(encoding="utf-8"))
        if "key" in env:
            keys.append(env["key"])
    return keys


def load_env_config(env_key: str) -> dict | None:
    """从独立文件加载单个环境的完整配置。"""
    env_file = ENV_DIR / f"{env_key}.yaml"
    if not env_file.exists():
        return None
    return yaml.safe_load(env_file.read_text(encoding="utf-8"))


def is_placeholder(value: object) -> bool:
    return isinstance(value, str) and value.startswith(PLACEHOLDER_PREFIX)


def check_url_reachable(name: str, url: str, timeout: int = 10) -> tuple[bool, str]:
    if is_placeholder(url) or not url:
        return False, f"{name} 未配置: {url}"
    if requests is None:
        return False, "requests 未安装，无法执行 HTTP 检查"
    try:
        response = requests.get(url, timeout=timeout)
        return response.status_code < 500, f"HTTP {response.status_code}"
    except Exception as exc:
        return False, str(exc)


def get_selected_env(config: dict, cli_env: str | None) -> str:
    """Resolve target environment: CLI arg > config selected > config default."""
    if cli_env:
        return cli_env
    selection = config.get("environment_selection", {})
    return selection.get("selected", selection.get("default", "sit"))


def main() -> int:
    available_keys = load_env_keys()

    parser = argparse.ArgumentParser(description="Environment health check")
    parser.add_argument(
        "--env", dest="env_name", default=None,
        choices=available_keys,   # 动态从 environments/ 目录发现
        help="Target environment key (default: from environment_selection.selected)"
    )
    args = parser.parse_args()

    config = load_config()
    env_name = get_selected_env(config, args.env_name)
    env = load_env_config(env_name)  # 优先从独立文件加载，回退到内联配置

    if env is None:
        # 回退：从 test-config.yaml 的 environments 节点加载
        envs = config.get("environments", {})
        env = envs.get(env_name)

    if env is None:
        print(f"ERROR: Environment '{env_name}' not found in environments/ or config.")
        return 1

    env_url = env.get("url", "")
    creds = env.get("credentials", {})
    username_env = creds.get("username_env", "")
    password_env = creds.get("password_env", "")
    has_enterprise = env.get("ui", {}).get("login", {}).get("has_enterprise_selector", False)
    enterprise_options = env.get("ui", {}).get("login", {}).get("enterprise_options", [])

    services = config.get("services", {})
    pms_mock_url = services.get("pms_mock", {}).get("base_url", "")
    pms_mock_required = services.get("pms_mock", {}).get("required", True)
    log_url = services.get("log_query", {}).get("url", "")
    log_query_required = services.get("log_query", {}).get("required", False)
    timeout = int(config.get("retry_policy", {}).get("connect_timeout_seconds", 10))
    target_enterprise = config.get("requirement_context", {}).get("target_enterprise", "")

    results: list[tuple[str, bool, str, bool]] = []  # (name, ok, detail, is_blocking)

    # 1. Web reachability (always blocking)
    ok, detail = check_url_reachable(f"IMS {env_name.upper()} Web", env_url, timeout)
    results.append((f"IMS {env_name.upper()} Web", ok, detail, True))

    # 2. Credentials (always blocking)
    has_creds = bool(os.environ.get(username_env)) and bool(os.environ.get(password_env))
    cred_detail = f"{username_env}/{password_env} {'已配置' if has_creds else '未配置'}"
    if has_enterprise:
        preview = ", ".join(enterprise_options[:5])
        cred_detail += f" | 企业选择器可选: {preview}{'...' if len(enterprise_options) > 5 else ''}"
        if target_enterprise:
            cred_detail += f" | 目标企业: {target_enterprise}"
    results.append(("IMS 登录凭证", has_creds, cred_detail, True))

    # 3. PMS Mock (blocking only if required)
    ok_pms, detail_pms = check_url_reachable("PMS Mock", pms_mock_url, timeout)
    results.append(("PMS Mock/测试替身", ok_pms, detail_pms, pms_mock_required))

    # 4. Log query (blocking only if URL is configured)
    if log_url:
        ok_log, detail_log = check_url_reachable("日志查询入口", log_url, timeout)
        results.append(("日志查询入口", ok_log, detail_log, log_query_required))
    else:
        results.append(("日志查询入口", True, "不需要 (通过 Mock 调用记录验证重试行为)", False))

    # 5. Enterprise compatibility (non-blocking)
    if has_enterprise and target_enterprise:
        ent_ok = target_enterprise in enterprise_options
        results.append((
            f"目标企业 '{target_enterprise}' 在 {env_name.upper()} 中",
            ent_ok,
            "企业存在于该环境" if ent_ok else f"不存在，可用: {', '.join(enterprise_options)}",
            False
        ))

    # Output
    print(f"\n# {REQ_ID} 环境健康检查结果\n")
    print(f"Selected environment: {env_name} ({env.get('description', '')})")
    print(f"URL: {env_url}\n")
    print(f"Available environments: {', '.join(available_keys)}\n")

    for name, ok, detail, blocking in results:
        marker = "OK" if ok else "FAIL"
        flag = " [阻塞]" if blocking and not ok else ""
        print(f"- {marker:4s}  {name}: {detail}{flag}")

    blocking_results = [(n, ok, d) for n, ok, d, b in results if b]
    all_blocking_ok = all(ok for _, ok, _ in blocking_results)

    if all_blocking_ok:
        print(f"\nOK: {env_name.upper()} 所有阻塞检查通过，可以进入 Step 5。")
        return 0
    else:
        print(f"\nFAIL: {env_name.upper()} 存在阻塞项，请补齐后重试。")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
