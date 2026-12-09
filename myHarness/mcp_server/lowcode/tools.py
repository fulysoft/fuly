"""
MTS 低代码平台工具函数

提供页面配置的查询、新增、更新，以及多语言、字典、业务模块查询。
"""

from typing import Optional
import re
from pathlib import Path

from . import api


# ── 端类型自动读取 ─────────────────────────────────────────────

def _read_client_type_from_project() -> Optional[str]:
    """
    从当前项目的 .claude/project-info/01-project-info.md 读取端类型。

    返回: "PC" / "PAD" / "PDA" / None
    """
    info_file = Path.cwd() / ".claude" / "project-info" / "01-project-info.md"
    if not info_file.exists():
        return None
    try:
        content = info_file.read_text(encoding="utf-8")
        # 匹配表格中的端类型行: | **端类型** | PC | 或 | 端类型 | PAD |
        match = re.search(
            r'端类型\s*\|?\s*([A-Za-z]+)',
            content,
        )
        if match:
            val = match.group(1).strip().upper()
            if val in ("PC", "PAD", "PDA"):
                return val
    except (OSError, UnicodeDecodeError):
        pass
    return None


# ── 连接测试 ─────────────────────────────────────────────

def ping() -> dict:
    """测试低代码平台 API 连接。"""
    try:
        token = api.get_auth_token()
        return {
            "success": True,
            "message": "低代码平台连接正常",
            "api_url": api.get_base_url(),
            "authenticated": bool(token),
        }
    except Exception as e:
        return {
            "success": False,
            "message": str(e),
            "api_url": api.get_base_url(),
            "authenticated": False,
        }


# ── 登录 ─────────────────────────────────────────────────

def login(username: str, password: str) -> dict:
    """
    通过账号密码登录低代码平台，获取 Token 和 userId。

    登录成功后自动调用 user-aggregate-info 接口获取 tenantId=1 的通用 Token。
    返回提取的 Token 和 userId，供后续 API 调用使用。
    """
    try:
        data = api.login(username, password)

        if not data:
            return {
                "success": False,
                "error": "登录接口返回空数据",
            }

        token = data.get("token", "")
        user_id = data.get("user_id", "")

        return {
            "success": True,
            "token": token,
            "user_id": user_id,
            "username": username,
            "raw_data_keys": data.get("raw_data_keys", []),
            "aggregate_keys": data.get("aggregate_keys", []),
            "message": f"登录成功: {username}" + ("" if user_id else "（警告：未从响应中提取到 userId）"),
        }
    except api.AuthError as e:
        return {"success": False, "username": username, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "username": username, "error": str(e)}
    except Exception as e:
        return {"success": False, "username": username, "error": f"未知错误: {e}"}


# ── 页面配置查询 ─────────────────────────────────────────

def list_page_configs(
    page_code: Optional[str] = None,
    page_title: Optional[str] = None,
    client_type: Optional[str] = None,
    template: Optional[str] = None,
    data_module_id: Optional[str] = None,
) -> dict:
    """
    按条件查询已有页面配置列表（用于查重）。

    调用 /configfactory/page/page 接口，后端按 clientType 过滤。
    client_type 不指定时自动从 .claude/project-info/01-project-info.md 读取。
    """
    try:
        if not client_type:
            client_type = _read_client_type_from_project()

        body: dict = {}
        if page_code:
            body["pageCode"] = page_code
        if page_title:
            body["pageTitle"] = page_title
        if client_type:
            body["clientType"] = client_type.upper()
        if template:
            body["template"] = template
        if data_module_id:
            body["dataModuleId"] = data_module_id

        data = api.admin_request(api.PAGE_API["page"], body)
        # /page 返回分页结果 {records: [...], total: n, ...}
        # 后端已按 clientType 等条件过滤
        pages = data.get("records", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])

        return {
            "success": True,
            "count": len(pages),
            "pages": [
                {
                    "page_code": p.get("pageCode", ""),
                    "page_title": p.get("pageTitle", ""),
                    "template": p.get("template", ""),
                    "client_type": p.get("clientType", ""),
                    "data_module_id": p.get("dataModuleId", ""),
                }
                for p in pages
            ],
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


def get_page_config(
    page_code: str,
    version: Optional[int] = None,
    client_type: Optional[str] = None,
) -> dict:
    """
    按 pageCode 查询单个页面的完整配置。

    返回页面的组件树（areaDTOList）、标题、模板类型、版本号等。

    Args:
        page_code: 页面编码
        version: 可选，版本号
        client_type: 可选，端类型（PC/PAD/PDA），不传则自动从项目文件读取
    """
    try:
        if not client_type:
            client_type = _read_client_type_from_project()

        body: dict = {"pageCode": page_code}
        if version is not None:
            body["version"] = version
        if client_type:
            body["clientType"] = client_type.upper()

        data = api.public_request(api.PAGE_API["detail_by_code"], body)

        if not data:
            return {
                "success": False,
                "page_code": page_code,
                "error": f"未找到页面配置 (pageCode: {page_code})。请检查 pageCode 是否正确，或该页面是否已发布。",
            }

        return {
            "success": True,
            "page_code": page_code,
            "config": data,
        }
    except api.AuthError as e:
        return {"success": False, "page_code": page_code, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "page_code": page_code, "error": str(e)}
    except Exception as e:
        return {"success": False, "page_code": page_code, "error": f"未知错误: {e}"}


# ── 业务模块查询 ─────────────────────────────────────────

def get_usable_data_modules() -> dict:
    """获取可用的业务模块树（用于新建页面时选择 dataModuleId）。"""
    try:
        data = api.admin_request(api.DATA_MODULE_API["list_tree_usable"])
        return {
            "success": True,
            "modules": data or [],
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


# ── 多语言查询 ─────────────────────────────────────────

def get_multi_language(
    lan_key: Optional[str] = None,
    lang: str = "zh-CN",
    client_type: Optional[str] = None,
) -> dict:
    """
    获取多语言翻译数据。

    指定 lan_key 时调用 /getValueByLanAndKey 查单个 Key 的翻译。
    不指定时调用 /getByLang 获取全量语言包。

    lang 通过 fuly-lang HTTP Header 传递，不通过请求体传递。

    Args:
        lan_key: 可选，i18n Key（如 c.25100160）
        lang: 语言代码（默认 zh-CN）
        client_type: 端类型（PC/PAD/PDA），用于筛选指定端的翻译记录
    """
    try:
        body: dict = {}
        if client_type:
            body["clientType"] = client_type.upper()

        if lan_key:
            body["key"] = lan_key
            data = api.public_request(
                api.MULTI_LANGUAGE_API["get_value_by_lan_key"],
                body,
                lang=lang,
            )
            return {
                "success": True,
                "lan_key": lan_key,
                "client_type": client_type,
                "lang": lang,
                "translation": data or "",
            }

        data = api.public_request(
            api.MULTI_LANGUAGE_API["get_by_lang"], body,
            lang=lang,
        )
        package = data.get("languagePackage") or {}
        return {
            "success": True,
            "count": len(package),
            "client_type": client_type,
            "language_package": package,
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


# ── 多语言写入 ─────────────────────────────────────────

def save_multi_language(
    lan_key: str,
    zh_cn: str,
    en_us: Optional[str] = None,
    client_type: Optional[str] = None,
) -> dict:
    """
    新增或更新多语言翻译。

    保存前先查重：若已有 Key 的中文翻译与 zh_cn 相同，则复用该 Key。
    若 lanKey 已存在（如页面创建时自动生成的占位 Key），则更新其翻译。
    若 lanKey 不存在，则新建记录。

    强制规范：
    - client_type 决定记录归属的端类型（PC/PAD/PDA）
    - 全局记录只查不复用，不新建
    - 查重范围：当前端类型 + 全局（调两次 listByZhCn，不拿全量）
    - 若未指定 client_type，自动从 .claude/project-info/01-project-info.md 读取

    Args:
        lan_key: i18n Key（如 c.25100160）
        zh_cn:   中文翻译
        en_us:   可选，英文翻译
        client_type: 端类型（PC/PAD/PDA），从 01-project-info.md 项目概述中获取
    """
    try:
        # ─ 自动获取端类型：未指定时从项目文件读取 ─
        if not client_type:
            client_type = _read_client_type_from_project()
            if not client_type:
                return {
                    "success": False,
                    "error": "未找到端类型配置。请确认 .claude/project-info/01-project-info.md 中存在端类型字段（PC/PAD/PDA）。",
                }

        client_type_upper = client_type.upper()
        if client_type_upper not in ("PC", "PAD", "PDA"):
            return {
                "success": False,
                "error": f"无效的端类型: {client_type}。必须为 PC、PAD 或 PDA。",
            }

        # 1. 查重：调两次 listByZhCn，分别查当前端类型和全局
        #    后端 listByZhCnAndClientType(zhCn, clientType) 按端类型精确过滤
        reused_key = None
        for ct in (client_type_upper, "global"):
            try:
                existing = api.admin_request(
                    "/multiLanguage/listByZhCn",
                    {"zhCn": zh_cn, "clientType": ct},
                )
                if existing and isinstance(existing, list):
                    for item in existing:
                        existing_key = item.get("lanKey") or item.get("key", "")
                        existing_zh = item.get("zhCn") or item.get("zhCnValue", "")
                        if existing_zh == zh_cn and existing_key and existing_key != lan_key:
                            reused_key = existing_key
                            break
                if reused_key:
                    break
            except Exception:
                pass  # 单次查重失败不阻断，继续试下一个端类型

        if reused_key:
            return {
                "success": True,
                "action": "reused",
                "existing_key": reused_key,
                "zh_cn": zh_cn,
                "message": f"已存在相同翻译，复用 Key: {reused_key}",
            }

        # 2. 判断 lanKey 是否已存在（如页面创建时自动生成的占位 Key）
        record_id = None
        try:
            existing_record = api.admin_request(
                api.MULTI_LANGUAGE_API["get_by_key"],
                {"lanKey": lan_key},
            )
            if existing_record:
                record_id = existing_record.get("id")
        except Exception:
            pass  # 查询失败不阻断，走新建路径

        # 3. 保存/更新（必须带 clientType）
        if record_id:
            # lanKey 已存在 → 用 id 调 update
            body: dict = {
                "id": record_id,
                "lanKey": lan_key,
                "zhCn": zh_cn,
                "clientType": client_type_upper,
            }
            if en_us:
                body["enUs"] = en_us
            api.admin_request(api.MULTI_LANGUAGE_API["update"], body)
            return {
                "success": True,
                "action": "updated",
                "lan_key": lan_key,
                "client_type": client_type_upper,
                "zh_cn": zh_cn,
                "en_us": en_us or "",
                "message": f"翻译已更新: {lan_key} = {zh_cn} [{client_type_upper}]",
            }
        else:
            # lanKey 不存在 → 调 save 新建
            body: dict = {
                "lanKey": lan_key,
                "zhCn": zh_cn,
                "clientType": client_type_upper,
            }
            if en_us:
                body["enUs"] = en_us
            api.admin_request(api.MULTI_LANGUAGE_API["save"], body)
            return {
                "success": True,
                "action": "created",
                "lan_key": lan_key,
                "client_type": client_type_upper,
                "zh_cn": zh_cn,
                "en_us": en_us or "",
                "message": f"翻译已创建: {lan_key} = {zh_cn} [{client_type_upper}]",
            }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


# ── 字典查询 ─────────────────────────────────────────

def get_dict_options(data_type_code: str) -> dict:
    """获取指定字典编码的下拉选项数据。"""
    try:
        data = api.public_request(api.DICT_API["pull_down_list"], {"dataTypeCode": data_type_code})
        return {
            "success": True,
            "data_type_code": data_type_code,
            "options": data or [],
        }
    except api.AuthError as e:
        return {"success": False, "data_type_code": data_type_code, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "data_type_code": data_type_code, "error": str(e)}
    except Exception as e:
        return {"success": False, "data_type_code": data_type_code, "error": f"未知错误: {e}"}


# ── 页面配置写入 ─────────────────────────────────────────

def save_page_config(
    page_title: str,
    data_module_id: str,
    area_param_list: list,
    client_type: Optional[str] = None,
    template: str = "COMPOSITE_PAGE",
    json_schema: Optional[str] = None,
    force: bool = False,
) -> dict:
    """
    新增页面配置。pageCode 由后端自动生成。

    强制规范：
    - client_type 决定页面归属的端类型（PC/PAD/PDA），不指定则自动从 .claude/project-info/01-project-info.md 读取
    - 页面配置没有"全局"概念，只有 PC/PAD/PDA
    - **自动查重**：按 pageTitle + clientType 查询已有页面，发现重复时默认拒绝创建（防止后端 TooManyResultsException）

    Args:
        page_title:      页面标题
        data_module_id:  业务模块 ID（通过 get_usable_data_modules 获取）
        area_param_list: 区域参数列表
        client_type:     可选，端类型（PC/PAD/PDA），不传则自动从项目文件读取
        template:        模板类型，默认 COMPOSITE_PAGE
        json_schema:     可选，页面级 JSON Schema
        force:           强制创建，跳过查重（默认 False）
    """
    try:
        if not client_type:
            client_type = _read_client_type_from_project()
            if not client_type:
                return {
                    "success": False,
                    "error": "未找到端类型配置。请确认 .claude/project-info/01-project-info.md 中存在端类型字段（PC/PAD/PDA）。",
                }

        client_type_upper = client_type.upper()
        if client_type_upper not in ("PC", "PAD", "PDA"):
            return {
                "success": False,
                "error": f"无效的端类型: {client_type}。必须为 PC、PAD 或 PDA。",
            }

        # ── 查重：防止重复创建导致后端 TooManyResultsException ──
        if not force:
            existing = list_page_configs(
                page_title=page_title,
                client_type=client_type_upper,
            )
            if existing.get("success") and existing.get("count", 0) > 0:
                dup = existing["pages"][0]
                return {
                    "success": False,
                    "action": "duplicate",
                    "error": f"已存在同名页面: pageTitle=\"{page_title}\" clientType={client_type_upper} pageCode={dup.get('page_code', 'N/A')}",
                    "existing": dup,
                    "hint": "如需强制创建新页面，请传入 force=True；如需更新已有页面，请使用 update_page_config。",
                }

        body: dict = {
            "pageTitle": page_title,
            "template": template,
            "clientType": client_type_upper,
            "dataModuleId": data_module_id,
            "areaParamList": area_param_list,
        }
        if json_schema:
            body["jsonSchema"] = json_schema

        data = api.admin_request(api.PAGE_API["save"], body)
        return {
            "success": True,
            "result": data,
            "message": f"页面配置已新增: {page_title}",
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


def update_page_config(
    page_code: str,
    page_title: Optional[str] = None,
    area_param_list: Optional[list] = None,
    json_schema: Optional[str] = None,
) -> dict:
    """
    按 pageCode 更新已有页面配置（部分更新）。
    template 和 clientType 不可修改。
    """
    try:
        body: dict = {"pageCode": page_code}
        if page_title is not None:
            body["pageTitle"] = page_title
        if area_param_list is not None:
            body["areaParamList"] = area_param_list
        if json_schema is not None:
            body["jsonSchema"] = json_schema

        data = api.admin_request(api.PAGE_API["update_by_code"], body)
        return {
            "success": True,
            "result": data,
            "message": f"页面配置已更新: {page_code}",
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}


def save_page_area(
    page_code: str,
    area_code: str,
    area_param: dict,
) -> dict:
    """
    按 pageCode + areaCode 新增或更新单个区域。
    areaCode 匹配则更新，不匹配则新增。
    """
    try:
        body = {
            "pageCode": page_code,
            "areaCode": area_code,
            **area_param,
        }
        data = api.admin_request(api.PAGE_API["area_save_or_update"], body)
        return {
            "success": True,
            "result": data,
            "message": f"区域已保存: {page_code} / {area_code}",
        }
    except api.AuthError as e:
        return {"success": False, "error": str(e)}
    except api.LowcodeError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"未知错误: {e}"}
