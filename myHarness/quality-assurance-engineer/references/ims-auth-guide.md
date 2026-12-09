# IMS 平台多终端认证指南

> 维护者: QA团队 | 创建日期: 2026-08-05
> 用途: 统一记录 IMS 平台 PC/PAD/PDA 三种终端的认证端点、密码格式、Token 机制和环境差异
>
> 数据来源:
>   - REQ 3956: PAD `loginByPadAndCard` + cardCode
>   - REQ 3968: Playwright 抓包发现 `login-pad` + MD5
>   - REQ 4074: JS 逆向提取 `/api/ims-auth/auth/login`
>   - IMS 3.3.3 测试流程验证分析报告 §6.1, §6.3

---

## 1. 终端认证矩阵

| 终端 | 认证端点 | 密码格式 | Token Header | 特殊要求 |
|------|---------|:---:|------|------|
| **PC** (标准Web) | `POST /api/ims-auth/auth/login` | 明文 | `Authorization: Bearer {token}` | SIT/UAT 需选择企业 |
| **PAD** (平板) | `POST /api/ims-auth/auth/login-pad` | **MD5 加密** | `Authorization: Bearer {token}` | 部分环境需 cardCode |
| **PAD+卡号** | `POST /api/ims-auth/auth/loginByPadAndCard` | 明文 | `Authorization: Bearer {token}` | cardCode 必填 |
| **PDA** (手持) | 同 PC | 明文 | `Authorization: Bearer {token}` | — |

## 2. 已知端点完整列表

| 端点 | 方法 | 用途 | 终端 | 响应格式 |
|------|:---:|------|:---:|------|
| `/api/ims-auth/auth/login` | POST | PC/PDA 登录 | PC, PDA | `{code, message, data: {token}}` |
| `/api/ims-auth/auth/login-pad` | POST | PAD 登录(密码MD5) | PAD | `{code, message, data: {token}}` |
| `/api/ims-auth/auth/loginByPadAndCard` | POST | PAD+卡号登录 | PAD | `{code, message, data: {token}}` |

### 不可用的标准路径（已验证返回 404）

| 路径 | 尝试需求 | 说明 |
|------|:---:|------|
| `/api/v1/auth/login` | 3968 | 标准 REST 风格，IMS 不使用 |
| `/api/login` | 3968 | 简化路径，IMS 不使用 |
| `/api/blade-auth/oauth/token` | 3968 | BladeX 框架默认路径，IMS 不使用 |

## 3. 密码加密方式

### PAD 端 (login-pad)

```python
import hashlib

password_md5 = hashlib.md5(password.encode()).hexdigest()

response = client.post('/api/ims-auth/auth/login-pad', json={
    'username': username,
    'password': password_md5
})
```

### PC/PDA 端 (login)

```python
# PC/PDA 端密码明文提交
response = client.post('/api/ims-auth/auth/login', json={
    'username': username,
    'password': password  # 明文
})
```

### PAD+卡号 (loginByPadAndCard)

```python
response = client.post('/api/ims-auth/auth/loginByPadAndCard', json={
    'username': username,
    'password': password,    # 明文
    'cardCode': card_code    # 必填
})
```

## 4. 环境差异

| 环境 | 企业选择器 | 登录后操作 | 说明 |
|------|:---:|------|------|
| **SIT** | ✅ 有 (13个) | 需选择目标企业 | `accounts.yaml` 中 `has_enterprise_selector: true` |
| **UAT** | ✅ 有 (6个) | 需选择目标企业 | 最佳智造使用独立密码 |
| **客户环境** (xinji/jingmen/ajn/kan/hetai) | ❌ 无 | 直接登录 | 一对一环境，登录即进入对应企业 |

### Playwright 企业选择器处理

```python
# SIT/UAT 环境: 登录后选择企业
if has_enterprise_selector:
    page.click(f'text={enterprise_name}')
    page.click('button:has-text("确认")')
```

### API 企业上下文处理

```python
# 通过 Header 传递企业信息（如 API 需要）
headers = {
    'Authorization': f'Bearer {token}',
    'X-Enterprise-Id': enterprise_id,  # 按需
}
```

## 5. Token 机制

| 属性 | 值 |
|------|-----|
| Token 类型 | JWT (Bearer) |
| Header 名 | `Authorization: Bearer {token}` |
| 过期处理 | 重新登录获取新 Token |
| 缓存策略 | `auth_manager.get_token()` 首次登录，后续命中缓存 |

## 6. 认证探测脚本

遇到未知环境的认证问题时，优先使用探测脚本而非盲猜路径：

```bash
# 自动尝试所有已知端点
python .claude/scripts/auth_probe.py --env sit --terminal pad

# 输出示例:
# Trying POST /api/ims-auth/auth/login-pad ... ✅ 200 (MD5 password)
# Trying POST /api/ims-auth/auth/login ... ❌ 401
# → Recommended endpoint: /api/ims-auth/auth/login-pad (password_format: md5)
```

## 7. 新终端/环境接入流程

1. 如果现有端点都不适用 → 使用 Playwright 抓包（浏览器 DevTools → Network → 过滤 `login`）
2. 确认端点路径、请求体格式、密码加密方式
3. 更新本文档的认证矩阵和端点列表
4. 更新 `accounts.yaml` 对应终端的 `auth_endpoints` 字段
5. 更新 `auth_probe.py` 的 `KNOWN_ENDPOINTS` 字典

## 8. 关联文件

| 文件 | 用途 |
|------|------|
| [accounts.yaml](../config/accounts.yaml) | 账号凭证 + 企业列表 |
| [api-test-spec.md](../skills/api-test-spec.md) §8 | API 测试中的认证处理规范 |
| [auth_probe.py](../../.claude/scripts/auth_probe.py) | 认证端点探测脚本 |
| [debug-playbook.yaml](../config/debug-playbook.yaml) | DEBUG-002, DEBUG-008, DEBUG-009 认证相关已知问题 |
