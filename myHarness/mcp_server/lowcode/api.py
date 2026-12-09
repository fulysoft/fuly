"""
MTS 低代码平台 API 客户端

提供 HTTP 请求封装、API 路径常量、Token 管理。
认证流程：通过账号密码调用登录接口获取 Token，再调用 user-aggregate-info 接口获取 tenantId=1 的通用 Token。
"""

import os
import json
import hashlib
from typing import Any, Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


# ── 配置 ─────────────────────────────────────────────────────

DEFAULT_API_BASE_URL = "http://dev.fj.dtsimple.pro:90/api"
LOGIN_PATH = "/low-code-auth/auth/login"
USER_AGGREGATE_INFO_PATH = "/low-code-auth/auth/user-aggregate-info"


def get_base_url() -> str:
    from .. import config_checker
    return config_checker.get_mcp_env("MTS_API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/")


def get_tenant_id() -> str:
    from .. import config_checker
    return config_checker.get_mcp_env("MTS_TENANT_ID", "2660")


def _fuly_headers() -> dict:
    """低代码平台公共请求头（非登录接口使用，tenant-id 固定为 1）。"""
    return {
        "fuly-tenant-id": "1",
        "fuly-client": "PC",
        "fuly-lang": "zh-CN",
    }


def get_credentials() -> tuple[Optional[str], Optional[str]]:
    """从环境变量或 .mcp.json 读取账号密码。"""
    from .. import config_checker

    username = config_checker.get_mcp_env("MTS_USERNAME", "") or None
    password = config_checker.get_mcp_env("MTS_PASSWORD", "") or None

    return username, password


# 运行时 Token 缓存（本次 MCP Server 进程内有效）
_runtime_token: Optional[str] = None
_runtime_user_id: Optional[str] = None


def get_auth_token() -> Optional[str]:
    """
    获取认证 Token。

    查找顺序：
    1. 运行时缓存（本次会话内自动登录后缓存）
    2. 环境变量或 .mcp.json 中的 MTS_AUTH_TOKEN（直接配置）
    3. 环境变量或 .mcp.json 中的账号密码 → 自动登录获取 Token
       （登录后再调用 user-aggregate-info 获取 tenantId=1 的通用 Token）
    """
    global _runtime_token, _runtime_user_id

    from .. import config_checker

    # 1. 运行时缓存
    if _runtime_token:
        return _runtime_token

    # 2. 环境变量或 .mcp.json 中直接配置的 Token
    env_token = config_checker.get_mcp_env("MTS_AUTH_TOKEN", "")
    if env_token:
        _runtime_token = env_token
        # 尝试从 .mcp.json 加载 user_id（lowcode_login 工具会保存）
        _runtime_user_id = config_checker.get_mcp_env("MTS_USER_ID", "") or None
        return env_token

    # 3. 有账号密码 → 自动登录
    username, password = get_credentials()
    if username and password:
        try:
            data = login(username, password)
            token = data.get("token", "")
            user_id = data.get("user_id", "")
            if token:
                _runtime_token = token
                _runtime_user_id = user_id or None
                # 将 user_id 和 token 持久化到 .mcp.json，供后续进程使用
                _save_login_state_to_mcp_json(username, _runtime_user_id, token)
                return token
        except LowcodeError:
            pass  # 登录失败，继续走下面的 AuthError

    return None


def set_runtime_token(token: str, user_id: Optional[str] = None) -> None:
    """登录成功后将 Token 和 userId 缓存到运行时。"""
    global _runtime_token, _runtime_user_id
    _runtime_token = token
    _runtime_user_id = user_id


def _save_login_state_to_mcp_json(
    username: str,
    user_id: Optional[str] = None,
    token: Optional[str] = None,
) -> None:
    """将 userId 和 token 写入 .mcp.json，供后续进程（重启后）加载。"""
    import json
    from pathlib import Path

    project_dir = os.environ.get("MTS_PROJECT_DIR")
    if project_dir:
        mcp_json = Path(project_dir) / ".mcp.json"
    else:
        mcp_json = Path.cwd() / ".mcp.json"

    if not mcp_json.exists():
        return

    try:
        with open(mcp_json, "r", encoding="utf-8") as f:
            config = json.load(f)
        env = config.get("mcpServers", {}).get("fuly-harness", {}).get("env", {})
        changed = False
        if user_id and env.get("MTS_USER_ID") != user_id:
            env["MTS_USER_ID"] = user_id
            changed = True
        if token and env.get("MTS_AUTH_TOKEN") != token:
            env["MTS_AUTH_TOKEN"] = token
            changed = True
        if changed:
            with open(mcp_json, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
    except (json.JSONDecodeError, OSError):
        pass


def get_user_id() -> Optional[str]:
    """获取当前登录用户的 userId（来自登录接口返回）。"""
    global _runtime_user_id
    # 确保已登录（可能触发自动登录）
    get_auth_token()
    return _runtime_user_id


# ── 登录流程辅助函数 ────────────────────────────────────────

def _login_extract_user_id(data: dict) -> str:
    """从登录/聚合信息响应中提取 userId。"""
    user_id = (
        data.get("userId")
        or data.get("user_id")
        or data.get("userid")
        or data.get("id")
        or ""
    )
    if not user_id:
        user_info = data.get("userInfo") or data.get("userinfo") or data.get("user_info") or {}
        if isinstance(user_info, dict):
            user_id = user_info.get("id") or user_info.get("userId") or user_info.get("userIdentity") or ""
    return str(user_id) if user_id else ""


def fetch_user_aggregate_info(login_token: str) -> dict:
    """
    调用 user-aggregate-info 接口获取用户聚合信息。

    登录成功后调用此接口，从 tenantInfoList 中获取 tenantId=1 的通用 Token。

    Args:
        login_token: 登录接口返回的 token

    Returns:
        API 返回的 data 字段（包含 userInfo、menuList、tenantInfoList 等）

    Raises:
        LowcodeError: 请求失败
    """
    url = f"{get_base_url()}{USER_AGGREGATE_INFO_PATH}"
    payload = json.dumps({}, ensure_ascii=False).encode("utf-8")

    req = Request(url, data=payload, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", login_token)
    headers = _fuly_headers()
    for key, value in headers.items():
        req.add_header(key, value)

    try:
        with urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        if e.code == 401:
            raise AuthError("获取用户聚合信息失败 (401)：登录 Token 可能已过期")
        raise LowcodeError(f"获取用户聚合信息失败: {e.code} {e.reason}")
    except URLError as e:
        raise LowcodeError(f"网络连接失败: {e.reason}")

    if result.get("code") != 0:
        msg = result.get("msg", "未知错误")
        raise LowcodeError(f"获取用户聚合信息失败 (code: {result.get('code')}): {msg}")

    return result.get("data")


# ── 登录获取 Token ─────────────────────────────────────────

def login(username: str, password: str) -> dict:
    """
    通过账号密码登录低代码平台，获取认证 Token。

    登录成功后，自动调用 user-aggregate-info 接口获取 tenantId=1 的通用 Token。
    如果聚合信息接口调用失败，降级使用登录接口的 Token。

    Args:
        username: 登录账号
        password: 登录密码（明文，函数内部自动 MD5）

    Returns:
        dict，包含:
        - token: tenantInfoList 中 tenantId=1 的通用 Token（降级时为登录 Token）
        - user_id: 用户 ID
        - raw_data_keys: 登录接口返回的 data 字段名列表（调试用）
        - aggregate_keys: 聚合信息接口返回的 data 字段名列表（调试用）

    Raises:
        LowcodeError: 登录失败
    """
    url = f"{get_base_url()}{LOGIN_PATH}"
    password_md5 = hashlib.md5(password.encode("utf-8")).hexdigest()
    payload = json.dumps(
        {"username": username, "password": password_md5},
        ensure_ascii=False,
    ).encode("utf-8")

    req = Request(url, data=payload, method="POST")
    req.add_header("Content-Type", "application/json")
    # 登录接口 tenant-id 固定为 2660（与其他接口的 1 不同）
    login_headers = _fuly_headers()
    login_headers["fuly-tenant-id"] = "2660"
    for key, value in login_headers.items():
        req.add_header(key, value)

    try:
        with urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        if e.code == 401:
            raise AuthError("登录失败 (401)：账号或密码错误")
        raise LowcodeError(f"登录请求失败: {e.code} {e.reason}")
    except URLError as e:
        raise LowcodeError(f"网络连接失败: {e.reason}")

    if result.get("code") != 0:
        msg = result.get("msg", "未知错误")
        raise LowcodeError(f"登录失败 (code: {result.get('code')}): {msg}")

    login_data = result.get("data") or {}
    login_token = login_data.get("token") or login_data.get("access_token") or ""
    login_user_id = _login_extract_user_id(login_data)

    # 登录成功后，调用聚合信息接口获取 tenantId=1 的通用 Token
    final_token = login_token
    final_user_id = login_user_id
    aggregate_keys = []
    try:
        agg_data = fetch_user_aggregate_info(login_token)
        if agg_data:
            aggregate_keys = list(agg_data.keys()) if isinstance(agg_data, dict) else []
            # 从 tenantInfoList 中提取 tenantId=1 的 Token
            tenant_list = agg_data.get("tenantInfoList") or []
            for tenant in tenant_list:
                if isinstance(tenant, dict) and str(tenant.get("tenantId")) == "1":
                    tenant_token = tenant.get("token") or ""
                    if tenant_token:
                        final_token = tenant_token
                    break
            # 从 userInfo 中提取 userId（聚合信息更权威）
            user_info = agg_data.get("userInfo") or {}
            if isinstance(user_info, dict):
                agg_user_id = _login_extract_user_id(user_info)
                if agg_user_id:
                    final_user_id = agg_user_id
    except LowcodeError:
        pass  # 聚合信息接口失败，降级使用登录接口返回的 token

    # 缓存到运行时，同进程内后续 API 调用可直接使用
    global _runtime_token, _runtime_user_id
    if final_token:
        _runtime_token = final_token
        _runtime_user_id = final_user_id or None

    return {
        "token": final_token,
        "user_id": final_user_id,
        "raw_data_keys": list(login_data.keys()) if isinstance(login_data, dict) else [],
        "aggregate_keys": aggregate_keys,
    }


# ── API 路径常量 ─────────────────────────────────────────────

# 前缀
PREFIX_LCP = "/low-code/public"           # 公开端（查询）
PREFIX_LCC = "/low-code/lowCode/config"   # 管理端（写入）
PREFIX_LC  = "/low-code"                  # 通用

# 页面配置
PAGE_API = {
    "detail_by_code":     "/configfactory/page/detailByCode",
    "batch_detail":       "/configfactory/page/batchDetailByCode",
    "save":               "/configfactory/page/save",
    "update":             "/configfactory/page/update",
    "update_by_code":     "/configfactory/page/updateByCode",
    "area_save_or_update":"/configfactory/page/area/saveOrUpdateByCode",
    "page":               "/configfactory/page/page",
}

# 业务模块
DATA_MODULE_API = {
    "list_tree_usable":   "/dataModule/list-tree-usable",
}

# 多语言
MULTI_LANGUAGE_API = {
    "get_by_lang":           "/multiLanguage/getByLang",
    "get_value_by_lan_key":  "/multiLanguage/getValueByLanAndKey",
    "list_value_by_lan_key": "/multiLanguage/listValueByLanKey",
    # 管理端（需认证）
    "save":                  "/multiLanguage/save",
    "update":                "/multiLanguage/update",
    "get_by_key":            "/multiLanguage/getByKey",
    "derive":                "/multiLanguage/multiLanguageDerive",
}

# 字典
DICT_API = {
    "pull_down_list":     "/dataTypeClassification/commonPullDownList",
}


# ── 异常 ─────────────────────────────────────────────────────

class LowcodeError(Exception):
    """低代码平台 API 错误"""
    pass


class AuthError(LowcodeError):
    """认证失败"""
    pass


# ── HTTP 请求 ─────────────────────────────────────────────

def _request(
    prefix: str,
    path: str,
    body: Optional[dict] = None,
    lang: Optional[str] = None,
) -> Any:
    """
    发送 POST 请求到低代码平台 API。

    Args:
        prefix: API 前缀（PREFIX_LCP / PREFIX_LCC / PREFIX_LC）
        path:   API 路径
        body:   请求体（JSON）
        lang:   可选，覆盖 fuly-lang Header（默认 zh-CN）

    Returns:
        API 返回的 data 字段

    Raises:
        AuthError:    Token 缺失或过期（401）
        LowcodeError: API 返回非 0 code
    """
    global _runtime_token, _runtime_user_id
    token = get_auth_token()
    if not token:
        from .. import config_checker
        prompt = config_checker.build_lowcode_config_prompt()
        raise AuthError(prompt)

    url = f"{get_base_url()}{prefix}{path}"
    payload = json.dumps(body or {}, ensure_ascii=False).encode("utf-8")

    req = Request(url, data=payload, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", token)
    headers = _fuly_headers()
    if lang:
        headers["fuly-lang"] = lang
    # 所有非登录接口都需要 fuly-user-id（来自登录返回的 userId）
    user_id = get_user_id()
    if not user_id:
        # 门禁：user_id 缺失 → 重新走登录接口获取
        username, password = get_credentials()
        if username and password:
            try:
                data = login(username, password)
                token = data.get("token", "")
                user_id = data.get("user_id", "")
                if token and user_id:
                    _runtime_token = token
                    _runtime_user_id = user_id
                    _save_login_state_to_mcp_json(username, _runtime_user_id, token)
                else:
                    raise AuthError(
                        "登录成功但未返回 userId，无法设置 fuly-user-id。\n"
                        "请调用 lowcode_login 工具重新登录。"
                    )
            except LowcodeError as e:
                raise AuthError(f"重新登录获取 userId 失败：{e}")
        else:
            raise AuthError(
                "fuly-user-id 缺失且无账号密码可自动登录。\n"
                "请调用 lowcode_login(username, password) 工具重新登录。"
            )
    headers["fuly-user-id"] = user_id
    for key, value in headers.items():
        req.add_header(key, value)

    try:
        with urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        if e.code == 401:
            raise AuthError(
                "认证失败 (401)：MTS_AUTH_TOKEN 可能已过期，请重新获取并更新。"
            )
        raise LowcodeError(f"HTTP 请求失败: {e.code} {e.reason}")
    except URLError as e:
        raise LowcodeError(f"网络连接失败: {e.reason}")

    if result.get("code") != 0:
        msg = result.get("msg", "未知错误")
        raise LowcodeError(f"API 返回错误 (code: {result.get('code')}): {msg}")

    return result.get("data")


def public_request(path: str, body: Optional[dict] = None, lang: Optional[str] = None) -> Any:
    """公开端请求（查询类操作）"""
    return _request(PREFIX_LCP, path, body, lang=lang)


def admin_request(path: str, body: Optional[dict] = None, lang: Optional[str] = None) -> Any:
    """管理端请求（写入类操作）"""
    return _request(PREFIX_LCC, path, body, lang=lang)


def lc_request(path: str, body: Optional[dict] = None, lang: Optional[str] = None) -> Any:
    """通用低代码服务请求"""
    return _request(PREFIX_LC, path, body, lang=lang)
