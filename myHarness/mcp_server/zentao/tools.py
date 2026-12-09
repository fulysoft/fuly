"""
禅道工具函数

提供 zentao_get_story、zentao_search_stories、zentao_get_task、
zentao_create_bug、zentao_get_bug、zentao_list_bugs_by_story、
zentao_update_bug 等工具的实现。
"""

import os
from typing import Optional

from . import api


def get_story(story_id: int, product_id: Optional[int] = None) -> dict:
    """
    获取需求详情。

    禅道开源版 API：
    - GET /products/{productID}/stories/{storyID}
    - 或 GET /stories/{storyID}（如果支持）

    注意：开源版可能需要指定 product_id。
    """
    config = api.get_config()

    try:
        # 尝试直接通过 story_id 获取（部分版本支持）
        if product_id:
            path = f"/products/{product_id}/stories/{story_id}"
        else:
            # 先尝试不带 product_id 的方式
            path = f"/stories/{story_id}"

        data = api.api_request("GET", path, config)

        # 禅道 API 返回格式可能是 {"story": {...}} 或直接 {...}
        story = data.get("story", data)

        return {
            "success": True,
            "story_id": story_id,
            "story": story,
            "message": f"成功获取需求 #{story_id}: {story.get('title', '无标题')}",
        }

    except api.APIError as e:
        # 如果直接获取失败，可能需要 product_id
        if not product_id and "404" in str(e):
            return {
                "success": False,
                "story_id": story_id,
                "error": "未找到需求，可能需要指定 product_id。\n"
                         "请尝试：zentao_get_story(story_id=xxx, product_id=yyy)",
                "message": str(e),
            }
        return {
            "success": False,
            "story_id": story_id,
            "error": str(e),
            "message": f"获取需求 #{story_id} 失败",
        }
    except Exception as e:
        return {
            "success": False,
            "story_id": story_id,
            "error": str(e),
            "message": f"未知错误：{e}",
        }


def search_stories(keyword: str, product_id: Optional[int] = None, limit: int = 10) -> dict:
    """
    搜索需求。

    禅道开源版搜索 API：
    - POST /search 或 GET /search?query=xxx
    - 注意：开源版搜索功能可能受限
    """
    config = api.get_config()

    try:
        # 禅道搜索接口（具体格式需根据实际 API 调整）
        path = "/search"
        params = {
            "query": keyword,
            "type": "story",
        }
        if product_id:
            params["product"] = product_id

        data = api.api_request("GET", path, config, params=params)

        # 解析搜索结果（格式需根据实际 API 调整）
        stories = data.get("stories", data.get("data", []))
        if isinstance(stories, list):
            stories = stories[:limit]
        else:
            stories = []

        return {
            "success": True,
            "keyword": keyword,
            "count": len(stories),
            "stories": [
                {
                    "id": s.get("id"),
                    "title": s.get("title"),
                    "status": s.get("status"),
                    "pri": s.get("pri"),
                }
                for s in stories
            ],
        }

    except Exception as e:
        return {
            "success": False,
            "keyword": keyword,
            "error": str(e),
            "message": "搜索失败，禅道开源版搜索 API 可能受限。建议直接通过需求 ID 查询。",
        }


def get_task(task_id: int) -> dict:
    """
    获取任务详情。

    禅道开源版 API：
    - GET /tasks/{taskID}
    """
    config = api.get_config()

    try:
        path = f"/tasks/{task_id}"
        data = api.api_request("GET", path, config)
        task = data.get("task", data)

        return {
            "success": True,
            "task_id": task_id,
            "task": task,
            "message": f"成功获取任务 #{task_id}: {task.get('name', '无标题')}",
        }

    except Exception as e:
        return {
            "success": False,
            "task_id": task_id,
            "error": str(e),
            "message": f"获取任务 #{task_id} 失败",
        }


def create_bug(story_id: int, title: str, product_id: Optional[int] = None,
               steps: Optional[str] = None, severity: int = 3,
               pri: int = 3, assigned_to: Optional[str] = None,
               project: Optional[int] = None,
               execution: Optional[int] = None) -> dict:
    """
    创建 Bug，并关联到指定需求。

    禅道 API：
    - POST /bugs
    - 通过 story 字段关联需求 ID
    - 必填字段：title, product, project, execution, openedBuild

    若未提供 product_id / project / execution，会自动从需求详情中获取。

    Args:
        story_id: 关联的需求 ID（必填）
        title: Bug 标题（必填）
        product_id: 产品 ID（可选，不填则从需求自动获取）
        steps: 重现步骤（可选，支持 HTML）
        severity: 严重程度 1-4，默认 3（1=致命 2=严重 3=一般 4=轻微）
        pri: 优先级 1-4，默认 3（1=紧急 2=高 3=中 4=低）
        assigned_to: 指派给某人的账号（可选）
        project: 项目 ID（可选，不填则从需求自动获取）
        execution: 执行 ID（可选，不填则从需求自动获取）
    """
    config = api.get_config()

    # 若缺少必填字段，从需求详情中自动获取
    need_fetch = product_id is None or project is None or execution is None
    if need_fetch:
        try:
            story_data = api.api_request("GET", f"/stories/{story_id}", config)
            story_info = story_data.get("story", story_data)
            if product_id is None:
                product_id = story_info.get("product")
            if project is None:
                # 从 executions 中取第一个 project
                execs = story_info.get("executions", {})
                if isinstance(execs, dict) and execs:
                    first_exec = next(iter(execs.values()))
                    project = first_exec.get("project")
                    if execution is None:
                        # 取第一个 execution 的 key 作为 execution id
                        execution = int(next(iter(execs.keys())))
                elif isinstance(execs, list) and execs:
                    first_exec = execs[0]
                    project = first_exec.get("project") or first_exec.get("id")
                    if execution is None:
                        execution = first_exec.get("id")
            if execution is None:
                # 从 actions 中找最近的 execution
                for action in story_info.get("actions", []):
                    if action.get("execution"):
                        execution = action["execution"]
                        break
        except Exception:
            pass  # 获取失败不阻塞，后续 API 会报错

    payload = {
        "title": title,
        "story": story_id,
        "severity": severity,
        "pri": pri,
        "type": "codeerror",
        "openedBuild": "trunk",
    }
    if product_id is not None:
        payload["product"] = product_id
    if project is not None:
        payload["project"] = project
    if execution is not None:
        payload["execution"] = execution
    if steps:
        payload["steps"] = steps
    if assigned_to:
        payload["assignedTo"] = assigned_to

    try:
        data = api.api_request("POST", "/bugs", config, json=payload)
        bug = data.get("bug", data)
        bug_id = bug.get("id")

        return {
            "success": True,
            "bug_id": bug_id,
            "bug": bug,
            "story_id": story_id,
            "message": f"成功创建 Bug #{bug_id}，已关联需求 #{story_id}：{title}",
        }

    except api.APIError as e:
        error_msg = str(e)
        hint = ""
        if "400" in error_msg:
            hint = ("\n提示：请确保提供了 product_id、project、execution 参数，"
                    "或确认需求 #{} 已关联项目和执行。".format(story_id))
        return {
            "success": False,
            "story_id": story_id,
            "error": f"创建 Bug 失败：{error_msg}{hint}",
            "message": f"创建 Bug（关联需求 #{story_id}）失败",
        }
    except Exception as e:
        return {
            "success": False,
            "story_id": story_id,
            "error": f"未知错误：{e}",
            "message": f"未知错误：{e}",
        }


def get_bug(bug_id: int, product_id: Optional[int] = None) -> dict:
    """
    获取 Bug 详情。

    禅道 API：
    - GET /bugs/{bugID}
    - 或 GET /products/{productID}/bugs/{bugID}（开源版更稳定）

    注意：开源版可能需要指定 product_id。
    """
    config = api.get_config()

    # 优先尝试简单路径 /bugs/{id}，失败后再试产品路径
    for path in [f"/bugs/{bug_id}",
                 f"/products/{product_id}/bugs/{bug_id}" if product_id else None]:
        if path is None:
            continue
        try:
            data = api.api_request("GET", path, config)
            bug = data.get("bug", data)
            return {
                "success": True,
                "bug_id": bug_id,
                "bug": bug,
                "message": f"成功获取 Bug #{bug_id}: {bug.get('title', '无标题')}",
            }
        except api.APIError as e:
            if "404" in str(e):
                continue  # 尝试下一个路径
            return {
                "success": False,
                "bug_id": bug_id,
                "error": str(e),
                "message": f"获取 Bug #{bug_id} 失败",
            }

    return {
        "success": False,
        "bug_id": bug_id,
        "error": "未找到该 Bug，请确认 Bug ID 是否正确。\n"
                 "如仍失败，可能需要指定 product_id。",
        "message": f"获取 Bug #{bug_id} 失败",
    }


def list_bugs_by_story(story_id: int, product_id: Optional[int] = None,
                       limit: int = 50) -> dict:
    """
    根据需求 ID 查询关联的 Bug 列表。

    综合多种方式获取需求关联的 Bug：
    1. 从需求详情的 bugs 字段获取（最直接）
    2. 分页遍历产品 Bug 列表，本地按 story 字段过滤
    3. 合并去重后返回

    注意：禅道开源版 API 的 story 查询参数可能不生效，
    因此需要分页获取后本地过滤。
    """
    config = api.get_config()

    def _format_bug(b: dict) -> dict:
        return {
            "id": b.get("id"),
            "title": b.get("title"),
            "status": b.get("status"),
            "severity": b.get("severity"),
            "pri": b.get("pri"),
            "type": b.get("type"),
            "assignedTo": b.get("assignedTo"),
            "resolvedBy": b.get("resolvedBy"),
            "resolution": b.get("resolution"),
            "openedBy": b.get("openedBy"),
            "openedDate": b.get("openedDate"),
        }

    seen_ids = set()
    all_bugs = []

    # 方式一：从需求详情的 bugs 字段获取（最直接、最可靠）
    try:
        story_data = api.api_request("GET", f"/stories/{story_id}", config)
        story_info = story_data.get("story", story_data)
        story_bugs = story_info.get("bugs", [])
        if isinstance(story_bugs, list):
            for b in story_bugs:
                bid = b.get("id")
                if bid and bid not in seen_ids:
                    seen_ids.add(bid)
                    all_bugs.append(_format_bug(b))
    except Exception:
        pass

    # 方式二：分页遍历产品 Bug 列表，本地按 story 过滤
    if product_id and len(all_bugs) < limit:
        try:
            page = 1
            page_size = 100
            while len(all_bugs) < limit:
                data = api.api_request("GET", f"/products/{product_id}/bugs",
                                       config, params={"page": page, "limit": page_size})
                raw_bugs = data.get("bugs", [])
                if isinstance(raw_bugs, dict):
                    raw_bugs = list(raw_bugs.values())
                if not raw_bugs:
                    break

                for b in raw_bugs:
                    story_val = b.get("story")
                    if story_val == story_id or str(story_val) == str(story_id):
                        bid = b.get("id")
                        if bid and bid not in seen_ids:
                            seen_ids.add(bid)
                            all_bugs.append(_format_bug(b))

                # 检查是否还有下一页
                total = data.get("total", 0)
                if page * page_size >= total:
                    break
                page += 1
        except Exception:
            pass

    if all_bugs:
        return {
            "success": True,
            "story_id": story_id,
            "product_id": product_id,
            "count": len(all_bugs),
            "bugs": all_bugs[:limit],
            "message": f"需求 #{story_id} 共有 {len(all_bugs)} 个 Bug",
        }

    # 所有方式都没找到
    return {
        "success": True,
        "story_id": story_id,
        "product_id": product_id,
        "count": 0,
        "bugs": [],
        "message": f"需求 #{story_id} 没有关联的 Bug",
    }


def update_bug(bug_id: int, status: str = "", resolution: str = "",
               comment: str = "", assigned_to: str = "",
               severity: int = 0, pri: int = 0,
               product_id: int = 0) -> dict:
    """
    更新 Bug 状态（关闭 / 解决 / 激活）。

    禅道 API：
    - PUT /bugs/{bugID}

    典型场景：
    - 回归验证通过 → update_bug(bug_id=123, status="closed", resolution="fixed",
                                 comment="回归验证通过")
    - 修复完成指派验证 → update_bug(bug_id=123, status="resolved",
                                    resolution="fixed", assigned_to="qa_account")
    - 验证不通过重新打开 → update_bug(bug_id=123, status="active",
                                      comment="回归验证失败，需重新修复")

    Args:
        bug_id: Bug ID（必填）
        status: 新状态 "resolved" / "closed" / "active"
        resolution: 解决方案 "fixed" / "notrepro" / "duplicate" /
                    "bydesign" / "willnotfix" / "postponed"
        comment: 备注说明（如回归验证结果）
        assigned_to: 重新指派给的禅道账号
        severity: 修改严重程度 1-4（0 表示不修改）
        pri: 修改优先级 1-4（0 表示不修改）
        product_id: 产品 ID（部分禅道版本需指定）
    """
    config = api.get_config()

    payload = {}
    if status:
        payload["status"] = status
    if resolution:
        payload["resolution"] = resolution
    if comment:
        payload["comment"] = comment
    if assigned_to:
        payload["assignedTo"] = assigned_to
    if severity > 0:
        payload["severity"] = severity
    if pri > 0:
        payload["pri"] = pri

    if not payload:
        return {
            "success": False,
            "bug_id": bug_id,
            "error": "未提供任何需要更新的字段",
            "message": f"更新 Bug #{bug_id} 失败：未指定要更新的字段",
        }

    try:
        path = f"/bugs/{bug_id}"
        data = api.api_request("PUT", path, config, json=payload)
        bug = data.get("bug", data)

        actions = []
        if status:
            actions.append(f"状态→{status}")
        if resolution:
            actions.append(f"解决方案→{resolution}")

        return {
            "success": True,
            "bug_id": bug_id,
            "bug": bug,
            "message": f"Bug #{bug_id} 已更新：{', '.join(actions)}",
        }

    except api.APIError as e:
        error_msg = str(e)
        if "404" in error_msg and product_id:
            try:
                path = f"/products/{product_id}/bugs/{bug_id}"
                data = api.api_request("PUT", path, config, json=payload)
                bug = data.get("bug", data)
                return {
                    "success": True,
                    "bug_id": bug_id,
                    "bug": bug,
                    "message": f"Bug #{bug_id} 已更新",
                }
            except Exception:
                pass

        return {
            "success": False,
            "bug_id": bug_id,
            "error": f"更新 Bug 失败：{error_msg}",
            "message": f"更新 Bug #{bug_id} 失败",
        }
    except Exception as e:
        return {
            "success": False,
            "bug_id": bug_id,
            "error": f"未知错误：{e}",
            "message": f"未知错误：{e}",
        }


def ping() -> dict:
    """
    测试连接。

    验证禅道 API 是否可访问。
    """
    try:
        config = api.get_config()
        token = api.get_token(config)

        return {
            "success": True,
            "message": "禅道连接正常",
            "zentao_url": config["base_url"],
            "user": config["user"],
            "authenticated": bool(token),
        }

    except api.ZentaoError as e:
        return {
            "success": False,
            "message": str(e),
            "zentao_url": os.environ.get("ZENTAO_BASE_URL", "未配置"),
            "authenticated": False,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"未知错误：{e}",
            "zentao_url": os.environ.get("ZENTAO_BASE_URL", "未配置"),
            "authenticated": False,
        }
