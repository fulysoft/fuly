#!/usr/bin/env python3
"""IMS 认证端点探测脚本 — 自动尝试所有已知端点直到成功

用途: 在 Step 4 环境配置阶段自动探测可用的 IMS 认证端点，
      避免手动盲猜路径（历史教训: REQ 3968 试了 4+ 轮才找到 login-pad）。

使用方式:
    python scripts/auth_probe.py --env sit --terminal pad
    python scripts/auth_probe.py --env uat --terminal pc
    python scripts/auth_probe.py --env ajn --terminal pad

数据来源:
    - accounts.yaml: 账号凭证 + auth_endpoints
    - ims-auth-guide.md: 已知端点列表
    - debug-playbook.yaml: DEBUG-002, DEBUG-008

维护者: QA团队 | 创建日期: 2026-08-05
"""

import argparse
import hashlib
import os
import sys
import time
from pathlib import Path

import requests
import yaml

# =============================================================================
# 已知端点注册表
# =============================================================================
# 格式: { terminal: [(path, password_format, description), ...] }
KNOWN_ENDPOINTS = {
    "pc": [
        ("/api/ims-auth/auth/login", "plain", "PC/PDA 标准登录"),
    ],
    "pad": [
        ("/api/ims-auth/auth/login-pad", "md5", "PAD 登录（密码MD5）"),
        ("/api/ims-auth/auth/loginByPadAndCard", "plain", "PAD+卡号登录（需cardCode）"),
    ],
    "pda": [
        ("/api/ims-auth/auth/login", "plain", "PDA 登录（同PC）"),
    ],
}

# 已验证不可用的路径（避免重试）
BLACKLIST = [
    "/api/v1/auth/login",
    "/api/login",
    "/api/blade-auth/oauth/token",
]


def load_accounts(config_dir: Path):
    """从 accounts.yaml 加载账号配置"""
    accounts_file = config_dir / "accounts.yaml"
    if not accounts_file.exists():
        print(f"❌ accounts.yaml 未找到: {accounts_file}")
        sys.exit(1)

    with open(accounts_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_credentials(accounts: dict, env_name: str, terminal: str):
    """从 accounts.yaml 获取指定环境和终端的凭证"""
    terminal_config = accounts.get("accounts", {}).get(terminal, {})
    env_config = terminal_config.get("environments", {}).get(env_name, {})

    username_env = env_config.get("username_env", "")
    password_env = env_config.get("password_env", "")

    username = os.getenv(username_env)
    password = os.getenv(password_env)

    if not username or not password:
        print(f"❌ 凭证环境变量未设置: {username_env} / {password_env}")
        sys.exit(1)

    return username, password, env_config


def try_endpoint(base_url: str, path: str, username: str, password: str,
                 password_format: str = "plain", card_code: str = None) -> dict:
    """尝试单个认证端点，返回结果"""
    url = f"{base_url.rstrip('/')}{path}"
    payload = {"username": username}

    if password_format == "md5":
        payload["password"] = hashlib.md5(password.encode()).hexdigest()
    else:
        payload["password"] = password

    if card_code and "cardCode" in str(path).lower() or (
        card_code and "ByPadAndCard" in path
    ):
        payload["cardCode"] = card_code

    try:
        start = time.time()
        resp = requests.post(url, json=payload, timeout=15)
        elapsed = (time.time() - start) * 1000

        result = {
            "path": path,
            "url": url,
            "status_code": resp.status_code,
            "elapsed_ms": round(elapsed),
            "password_format": password_format,
        }

        if resp.status_code == 200:
            data = resp.json()
            if data.get("code") == 0 and "token" in str(data.get("data", {})):
                result["success"] = True
                result["token_preview"] = (
                    str(data["data"].get("token", ""))[:20] + "..."
                )
            else:
                result["success"] = False
                result["error"] = f"code={data.get('code')}, message={data.get('message', '')}"
        else:
            result["success"] = False
            result["error"] = f"HTTP {resp.status_code}"

        return result

    except requests.exceptions.Timeout:
        return {"path": path, "success": False, "error": "Timeout (15s)"}
    except requests.exceptions.ConnectionError:
        return {"path": path, "success": False, "error": "Connection failed"}
    except Exception as e:
        return {"path": path, "success": False, "error": str(e)}


def probe(base_url: str, env_name: str, terminal: str,
          accounts: dict, card_code: str = None):
    """探测所有已知端点"""
    username, password, env_config = get_credentials(accounts, env_name, terminal)

    endpoints = KNOWN_ENDPOINTS.get(terminal, [])
    if not endpoints:
        print(f"❌ 未知终端类型: {terminal}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  IMS 认证端点探测")
    print(f"  环境: {env_name} | 终端: {terminal} | 用户: {username}")
    print(f"  Base URL: {base_url}")
    print(f"{'='*60}\n")

    results = []
    for path, pw_format, description in endpoints:
        print(f"  Trying {path} ({description}) ... ", end="", flush=True)
        result = try_endpoint(base_url, path, username, password, pw_format, card_code)
        results.append(result)

        if result["success"]:
            print(f"✅ {result['status_code']} ({result['elapsed_ms']}ms)")
            print(f"     Token: {result.get('token_preview', 'N/A')}")
            print(f"     Password format: {pw_format}")
        else:
            print(f"❌ {result.get('error', 'Unknown')}")

    # 汇总
    successful = [r for r in results if r["success"]]
    print(f"\n{'='*60}")
    if successful:
        print(f"  ✅ 找到 {len(successful)} 个可用端点:")
        for r in successful:
            print(f"     - {r['path']} (password_format: {r['password_format']})")
        print(f"\n  推荐端点: {successful[0]['path']}")
        print(f"  密码格式: {successful[0]['password_format']}")
    else:
        print(f"  ❌ 所有 {len(results)} 个已知端点均不可用")
        print(f"  建议: 使用 Playwright 抓包发现新端点")
        print(f"        (浏览器 DevTools → Network → 过滤 'login')")
        print(f"  排查: 参见 debug-playbook.yaml DEBUG-002")

    print(f"{'='*60}\n")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="IMS 认证端点探测 — 自动尝试所有已知端点"
    )
    parser.add_argument(
        "--env", required=True,
        help="目标环境 (sit/uat/ajn/xinji/jingmen/kan/hetai)"
    )
    parser.add_argument(
        "--terminal", default="pc",
        help="终端类型 (pc/pad/pda, 默认: pc)"
    )
    parser.add_argument(
        "--base-url",
        help="IMS 基础 URL (默认从 environments/{env}.yaml 读取)"
    )
    parser.add_argument(
        "--card-code",
        help="PAD 卡号 (仅 loginByPadAndCard 端点需要)"
    )
    parser.add_argument(
        "--config-dir",
        default=None,
        help="配置文件目录 (默认: 自动查找)"
    )
    args = parser.parse_args()

    # 查找配置目录
    if args.config_dir:
        config_dir = Path(args.config_dir)
    else:
        # 自动查找: 从脚本位置向上找 quality-assurance-engineer/config/
        script_dir = Path(__file__).resolve().parent.parent
        config_dir = script_dir / "quality-assurance-engineer" / "config"
        if not config_dir.exists():
            # 备选: test-work 项目的 .claude/config/
            config_dir = script_dir / ".claude" / "config"

    # 加载配置
    accounts = load_accounts(config_dir)

    # 获取 base_url
    if args.base_url:
        base_url = args.base_url
    else:
        # 从 environments/{env}.yaml 读取
        env_file = config_dir.parent / "environments" / f"{args.env}.yaml"
        if not env_file.exists():
            # 尝试 test-work 路径
            env_file = script_dir / "environments" / f"{args.env}.yaml"
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                env_data = yaml.safe_load(f)
            base_url = env_data.get("url", "")
        else:
            print(f"❌ 未找到环境配置文件: {args.env}.yaml")
            print(f"   请使用 --base-url 参数指定 URL")
            sys.exit(1)

    probe(base_url, args.env, args.terminal, accounts, args.card_code)


if __name__ == "__main__":
    main()
