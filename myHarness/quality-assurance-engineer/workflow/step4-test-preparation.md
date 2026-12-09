# Step 4: 测试准备

> 📋 返回导航: [工作流总览](../references/README.md)
> 前置: [Step 3: 任务分解](step3-task-breakdown.md) 完成
> 📋 测试角色: 质量保证工程师
> 📚 相关规范: [环境配置规范](../skills/environment-config-spec.md), [测试数据规范](../skills/test-data-spec.md)
> 🔧 辅助工具: [IMS Token 提取](../skills/ims-token-extraction.md), [IMS 数据发现](../skills/ims-data-discovery.md)

---

## 上下文交接

### 本阶段输入

> ⚠️ 以下均为**强制依赖**，缺一不可，否则不得进入测试准备。

| 来源 | 内容 | 获取方式 |
|------|------|----------|
| **Step 2 产出（强制）** | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md`（**文件不存在则阻断**） |
| **Step 3 产出（强制）** | 测试任务分解文档 | `workflow/{REQ-ID}/{REQ-ID}-test-task-breakdown.md`（**文件不存在则阻断**） |
| 项目 Harness | 项目环境信息 | [模板文件映射](../references/template-mapping.md) |
| **环境注册表** | 各环境独立配置文件 | `environments/{key}.yaml` ← 环境定义的数据源 |
| 项目 Harness | 测试技术栈 | [模板文件映射](../references/template-mapping.md) |
| 项目 Harness | 测试编码约定 | [模板文件映射](../references/template-mapping.md) |

### 本阶段产出

| 产物 | 路径 | 用途 |
|------|------|------|
| 环境标记文件 | `workflow/{REQ-ID}/.current_env` | 当前选中的环境+企业标识 |
| 测试环境配置 | `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml` | 多环境配置 |
| 环境健康检查报告 | `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md` | 环境就绪确认 |
| 测试数据文档 | `workflow/{REQ-ID}/{REQ-ID}-test-data.md` | 数据说明文档 |
| 数据文件目录 | `workflow/{REQ-ID}/{REQ-ID}-test-data/` | 测试数据文件 |
| 数据工厂脚本 | `workflow/{REQ-ID}/{REQ-ID}-test-data/factory/` | 自动化数据生成 |

### 传递给下一阶段的关键信息

- 目标环境 URL 和凭证引用
- 测试数据文件路径
- 数据驱动参数化配置
- 数据清理策略

### 📌 上下文清理

进入 Step 5 时，可释放：
- 环境选择的交互过程（保留 `.current_env` 和 `test-config.yaml`）
- 数据生成的详细逻辑（保留数据文件路径和使用说明）
- 健康检查的中间结果（保留最终报告）

---

## 目标

完成测试执行前的所有准备工作，分为两大部分：

**第一部分 — 测试环境搭建**：交互式选择执行环境和目标企业，检查凭证就绪度，生成配置文件，执行健康检查和烟雾测试。

**第二部分 — 测试数据准备**：基于测试用例文档，采用数据驱动方式准备自动化测试所需的测试数据，包括基础数据、业务数据、参数化数据和边界数据。

---

## 输入

> ⚠️ 以下均为**强制依赖**，缺一不可。

1. **测试用例文档**（`workflow/{REQ-ID}/{REQ-ID}-test-cases.md`，文件不存在则阻断）
2. **测试任务分解文档**（`workflow/{REQ-ID}/{REQ-ID}-test-task-breakdown.md`，文件不存在则阻断）
3. 项目测试技术栈
4. 测试编码约定
5. **环境注册表**（`environments/*.yaml`）

---

## ⛓️ 前置步骤完成确认（强制）

> ⚠️ **阻断规则**：本步骤开始执行前，必须先确认 Step 2 和 Step 3 已全部完成。任一条件不满足则**阻断**，必须先完成前置步骤。

### 前置步骤产出物检查

| 前置步骤 | 必检产出物 | 检查方式 | 状态 |
|---------|-----------|---------|:----:|
| Step 2 | 测试用例文档 | `workflow/{REQ-ID}/{REQ-ID}-test-cases.md` **文件存在** | ⬜ |
| Step 2 | 知识库定稿 | `knowledge_get_requirement` 确认 `{REQ-ID}_qa-case_{server_name}_{version}.md` 已上传 | ⬜ |
| Step 2 | 审核记录 | 测试用例文档末尾审核记录，结论为"✅ 通过" | ⬜ |
| Step 3 | 测试任务分解文档 | `workflow/{REQ-ID}/{REQ-ID}-test-task-breakdown.md` **文件存在** | ⬜ |
| Step 3 | 审核记录 | 测试任务分解文档末尾审核记录，结论为"✅ 通过" | ⬜ |

### 通过标准

- [ ] Step 2 测试用例文档已定稿（本地 + 知识库）
- [ ] Step 3 测试任务分解文档已审核通过

### 阻断处理

如果上述检查未通过：
1. **立即停止**本步骤执行
2. 输出缺失的产出物清单及对应的前置步骤
3. 给出明确的返回指引：
   - Step 2 未完成 → 返回 [Step 2: 测试用例设计](step2-test-case-design.md)
   - Step 3 未完成 → 返回 [Step 3: 任务分解](step3-task-breakdown.md)
4. 所有前置步骤完成后，重新执行本检查

### 🔐 人工确认门禁（强制）

> ⚠️ **必须人工确认，不得自动跳过。** 用户未明确确认前，不得执行本步骤的任何操作。

在执行本步骤之前，必须向用户提交确认请求：

```
═══════════════════════════════════════════════════════
  Step 4: 测试准备 — 执行确认
═══════════════════════════════════════════════════════

前置步骤完成情况：
  ✅ / ❌ Step 2: 测试用例文档 — 已定稿审核通过
  ✅ / ❌ Step 3: 测试任务分解文档 — 已审核通过

本步骤将执行：

  第一部分 — 测试环境搭建：
    • 交互式选择执行环境 + 目标企业（三阶段）
    • 凭证就绪度检查
    • 生成环境配置文件
    • 环境健康检查 + 烟雾测试

  第二部分 — 测试数据准备：
    • 分析测试数据需求（从用例提取）
    • 设计数据模型（字段、类型、约束）
    • 创建基础数据集 + 参数化数据集 + 边界数据集
    • 构建数据工厂 + 数据验证
    • 编写测试数据文档

  第三部分 — 准备完成确认：
    • 统一审核请求（环境 + 数据）

请确认是否开始执行 Step 4：
  1. ✅ 确认开始 → 进入测试准备
  2. ❌ 暂不执行 → 保留当前状态
  3. ↩️ 返回 Step 3 → 完善任务分解
```

**确认规则**：
- 用户未明确回复"确认"/"开始"/"✅"/"yes"/"y"前，**不得执行本步骤的任何操作**
- 用户选择"暂不执行"时，保留所有产出物，等待用户后续指令
- 用户选择"返回 Step 3"时，跳转到 [Step 3: 任务分解](step3-task-breakdown.md)

---

## 执行步骤

---

## 第一部分：测试环境搭建

---

### Step 4.1: 三阶段交互式环境选择（环境 → 企业 → 确认）

> ⚠️ **强制三阶段流程**：必须先选择环境 → 再选择企业 → 最后总体确认无误后，方可进入后续步骤。
> 后续所有环境配置、健康检查、数据准备均依赖于此选择。

#### 4.1.0 运行模式感知（重跑检测）

> 📌 在执行环境选择前，先读取 `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml` 的 `meta.mode` 和 `environment.previous`，确认当前运行上下文。

| mode | 含义 | 本次行为 |
|------|------|---------|
| `first_time` | 首次执行 | 正常执行三阶段选择流程 |
| `same_env_full_rerun` | 同环境全量重跑 | 沿用 `environment.selected` 和 `enterprise.selected`，不需重新选择 |
| `same_env_test_only` | 同环境仅重跑测试 | 沿用 `environment.selected` 和 `enterprise.selected`，不需重新选择 |
| `different_env` | 切换不同环境 | 显示提示，重新执行三阶段选择流程 |

**若 mode 为 `same_env_full_rerun` 或 `same_env_test_only`**：
```
REQ-{REQ-ID} 第 {run_number} 次执行 — 同环境重跑
当前环境: {environment.selected}
目标企业: {enterprise.selected}

沿用已有环境和企业配置，跳过三阶段选择。
如需切换环境，请回退到 master.md 重新路由。
```
→ 直接进入 Step 4.2（凭证就绪度检查），跳过三阶段选择交互。

**若 mode 为 `different_env`**：
```
REQ-{REQ-ID} 第 {run_number} 次执行 — 环境切换

上次环境: {environment.previous}
上次企业: {enterprise.previous}
→ 请重新执行三阶段选择流程。
```
→ 继续下方三阶段选择流程。

#### 4.1.1 第一阶段：选择执行环境

> 展示可用环境列表，交互式选择目标执行环境。

📌 **环境选择脚本已独立为 [scripts/env_selector.py](../scripts/env_selector.py)**，支持 `--env` 和 `--list` 参数。

交互式选择时展示可用环境表格（从 `environments/*.yaml` 加载），用户通过序号或环境 key 选择。

**环境选择指引**：

| 测试阶段 | 推荐环境 | 选择原因 |
|----------|---------|---------|
| 单元测试 / 本地调试 | `sit` | 标准测试环境，数据可自由重置 |
| 接口测试 / 功能测试 | `sit` | 完整功能集，企业选择器可用 |
| 集成测试 / 回归测试 | `sit` → `uat` | 先在 sit 稳定，再扩展到 uat |
| 端到端测试 | `uat` | 验收环境，接近生产配置 |
| 客户差异化验证 | 按目标客户选择 | `xinji` / `jingmen` / `ajn` / `kan` / `hetai` |
| 性能测试 / 预发布验证 | `uat` | 更接近生产的资源配置 |
| 生产冒烟测试 | ❌ 不支持 | 工作流不覆盖生产环境 |

**环境对比速查**：

| 维度 | sit | uat | xinji / jingmen / ajn / kan / hetai |
|------|-----|-----|--------------------------------------|
| **类型** | 标准测试 | 验收环境 | 客户模拟生产 |
| **企业选择器** | ✅ 有 (13个企业) | ✅ 有 (6个企业) | ❌ 无（直接登录） |
| **数据重置** | ✅ 可自由重置 | ⚠️ 需协调 | ❌ 不可重置 |
| **配置完整度** | ✅ 完整 | ✅ 完整 | ⚠️ 部分待采集 |
| **适用场景** | 日常开发和测试 | 上线前验证 | 特定客户功能验证 |

**第一阶段产出**：
- `environment.selected`: {选中的环境 key}
- 环境详情已展示，用户确认后进入第二阶段

---

#### 4.1.2 第二阶段：选择目标企业

> ⚠️ **关键步骤**：根据第一阶段选中的环境，确定目标登录企业。

##### 判断是否需要企业选择

| 环境类型 | has_enterprise_selector | 行为 |
|---------|------------------------|------|
| sit / uat | ✅ true | → 进入交互式企业选择 |
| xinji / jingmen / ajn / kan / hetai | ❌ false | → 自动跳过 |

##### 需求指定企业优先

> 📌 如果 Step 1 需求分析中已明确指定目标企业（如"菲律宾飞雁_测试"），优先使用该企业，但仍需用户确认。

##### 交互式企业选择流程

```
═══════════════════════════════════════════════════════
  第二阶段：选择目标企业
═══════════════════════════════════════════════════════

当前环境: {env_key} ({env_url})
企业选择器: 有 ({N} 个企业)

   #  企业名称            备注
   1  最佳智造            [环境默认]
   2  安吉纳_测试
   3  红动_测试
   4  太平鸟工厂
   5  越南鹰美_测试
   6  菲律宾飞雁_测试     ← 需求指定
  ...

🔍 请选择目标企业 [1-{N}] (默认: {需求指定或环境默认}):
```

##### 自动跳过（客户环境）

```
═══════════════════════════════════════════════════════
  第二阶段：选择目标企业 — 自动跳过
═══════════════════════════════════════════════════════

当前环境: {env_key} — {type_description}
该环境无企业选择器，使用环境默认凭证直接登录。
无需选择企业。

→ 自动进入第三阶段：总体环境确认
```

##### 企业选择产出

- `enterprise.selected`: {选中的企业名称} 或 `"n/a"`（客户环境）
- `enterprise.source`: `"requirement"` | `"interactive"` | `"default"` | `"n/a"`
- `enterprise.index`: {企业在下拉列表中的位置索引} — **传递给 Token 提取脚本的 `enterprise_index` 参数**（无企业选择器时为空）

> 📌 **enterprise.index 用途**：Step 4.2.1 Token 提取时，Playwright 需要按位置索引在 Ant Design 虚拟滚动下拉框中定位目标企业。正数从顶部数（0-based），负数从底部数（-1 = 最后一个）。默认 SIT 环境合泰_测试对应 `-2`。

---

#### 4.1.3 第三阶段：总体环境确认

> ⚠️ **最终门禁**：在生成配置文件、执行健康检查等实际操作之前，必须汇总所有选择并获取用户明确确认。

```
═══════════════════════════════════════════════════════════════
  🔐 总体环境确认 — 请核实以下信息无误后再继续
═══════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────┐
│ 环境配置摘要                                                 │
├─────────────────────────────────────────────────────────────┤
│ 执行环境:   {env_key} ({env_type})                          │
│ 环境 URL:   {env_url}                                       │
│ 目标企业:   {enterprise_name}  [有企业选择器时显示]           │
│             或 "无需选择（客户环境直接登录）"  [无选择器时]    │
│ 终端类型:   PC (默认)                                        │
│ 凭证变量:   {USERNAME_ENV} / {PASSWORD_ENV}                 │
│ 配置完整度: ✅ 完整 / ⚠️ 部分待采集                            │
├─────────────────────────────────────────────────────────────┤
│ 数据安全提醒:                                                │
│  • sit: ✅ 数据可自由重置                                    │
│  • uat: ⚠️ 数据重置需协调                                    │
│  • 客户环境: ❌ 数据不可重置，请谨慎操作                       │
├─────────────────────────────────────────────────────────────┤
│ 后续步骤预览:                                                │
│  → Step 4.2: 凭证就绪度检查                                  │
│  → Step 4.3: 生成环境配置文件                                │
│  → Step 4.4: 环境健康检查与烟雾测试                           │
│  → Step 4.5-4.10: 测试数据准备                               │
│  → Step 5:   API 接口测试                                    │
└─────────────────────────────────────────────────────────────┘

请确认以上环境配置无误：
  1. ✅ 确认无误 → 进入 Step 4.2（凭证检查）
  2. 🔄 重新选择企业 → 返回 4.1.2（仅当环境有企业选择器时可用）
  3. 🔄 重新选择环境 → 返回 4.1.1
  4. ❌ 取消执行 → 保留当前状态
```

**确认规则**：
- 用户选择 "确认无误" / "✅" / "1" → 写入 `.current_env` 标记文件，进入 Step 4.2
- 用户选择 "重新选择企业" → 返回 4.1.2
- 用户选择 "重新选择环境" → 返回 4.1.1
- 用户选择 "取消执行" → 停止

**环境标记文件格式**（`.current_env`）：

```
env=sit
url=http://test.fj.dtsimple.pro
type=sit
enterprise=菲律宾飞雁_测试
enterprise_source=requirement
selected_at=2026-08-06T10:30:00
```

#### 非交互模式（CI/CD 集成）

```bash
export TEST_ENV=sit
export TEST_ENTERPRISE=菲律宾飞雁_测试
python scripts/env_selector.py --env uat --enterprise 最佳智造
python scripts/env_selector.py --list
python scripts/env_selector.py --env sit --list-enterprises
```

#### 环境选择对下游步骤的影响

| 下游步骤 | 影响内容 |
|----------|---------|
| Step 4.2 凭证检查 | 决定检查哪组环境变量（SIT_USERNAME vs UAT_USERNAME） |
| Step 4.2.1 Token 提取 | 浏览器登录时选择目标企业，确定提取的租户上下文 |
| Step 4.3 生成配置 | `environment.selected` + `enterprise.selected` 写入配置文件 |
| Step 4.4 健康检查 | `health_check.py --env {selected}` 默认使用选中环境 |
| Step 4.4.3 烟雾测试 | Token 提取脚本使用选中环境和企业位置参数 |
| Step 4.5-4.10 测试数据 | 基础数据初始化目标库由选中环境决定 |
| Step 5 API 测试 | API base_url 指向选中环境，`SIT_TOKEN`/`SIT_USER_ID`/`SIT_TENANT_ID` 从 .env 注入 |
| Step 6 自动化测试 | Playwright 通过 `SIT_STORAGE_STATE` → `.auth_state.json` 加载已认证上下文，**跳过登录** |

---

### Step 4.2: 凭证就绪度检查

> ⚠️ 在准备测试数据之前，必须先确认所有关键凭证和外部服务 URL 已就绪。
> 未就绪的凭证自动带入 Step 5/6 作为已知阻塞项，不在执行时重新发现。

#### 凭证检查清单

| 凭证项 | 环境变量 | 用途 | 状态 | 缺失影响 |
|--------|---------|------|:---:|------|
| PC 登录账号 | `{ENV}_USERNAME` / `{ENV}_PASSWORD` | 浏览器登录（Token 提取前置条件） | ✅/❌ | 全流程阻塞 |
| API Token | `SIT_TOKEN` | API 请求 Authorization Header | ✅/❌ | API 自动化全量阻塞 |
| API 用户 ID | `SIT_USER_ID` | API 请求 fuly-user-id Header | ✅/❌ | 部分接口鉴权失败 |
| API 租户 ID | `SIT_TENANT_ID` | API 请求 fuly-tenant-id Header | ✅/❌ | 租户隔离失败 |
| UI 登录态 | `SIT_STORAGE_STATE` | UI 自动化测试跳过登录（cookies + localStorage） | ✅/❌ | UI 自动化每次需重新登录 |
| PAD cardCode | `{ENV}_CARD_CODE` | PAD 端卡号登录 | ✅/❌ | PAD 自动化阻塞 |
| PMS Mock URL | `PMS_MOCK_URL` | 端到端推送验证 | ✅/❌ | 端到端用例无法执行 |
| 日志查询 URL | `IMS_LOG_QUERY_URL` | 日志相关用例验证 | ✅/❌ | 日志用例无法执行 |
| 数据库连接 | `DB_CONNECTION` | 数据一致性验证 | ✅/❌ | 数据库验证用例阻塞 |

#### 凭证检查命令

```bash
python -c "
import os
vars = ['SIT_USERNAME', 'SIT_PASSWORD', 'SIT_TOKEN', 'SIT_USER_ID', 'SIT_TENANT_ID', 'SIT_STORAGE_STATE', 'UAT_USERNAME', 'UAT_PASSWORD', 'AJN_CARD_CODE', 'PMS_MOCK_URL', 'IMS_LOG_QUERY_URL']
for v in vars:
    print(f'{v}: {\"SET\" if os.getenv(v) else \"MISSING\"}')"
```

#### 缺失凭证登记

| 缺失项 | 需要谁提供 | 期望提供时间 | 临时绕过方案 |
|--------|:---:|------|------|
| ____ | ____ | ____ | ____ |

> ⚠️ 缺失凭证自动记录到质量报告「已知阻塞项」章节。

---

### Step 4.2.1: Token + 浏览器登录态自动获取（Playwright 浏览器自动化）

> ⚠️ **强制步骤**：IMS SIT/UAT 平台登录包含企业选择器和可能的验证码，**无法通过用户名/密码直接调登录 API 获取 Token**。必须通过 Playwright 浏览器自动化完成登录，**一次登录双重产出**：
> - **API Token**（`SIT_TOKEN` / `SIT_USER_ID` / `SIT_TENANT_ID`）→ Step 5 API 接口测试使用
> - **浏览器登录态**（`.auth_state.json`，含 cookies + localStorage）→ Step 6 UI 自动化测试使用
>
> 📌 详细原理参见技能文档：[ims-token-extraction.md](../skills/ims-token-extraction.md)

#### 前置条件

- `.env` 中已配置 `SIT_USERNAME` / `SIT_PASSWORD`（或对应环境的 `{ENV}_USERNAME` / `{ENV}_PASSWORD`）
- Playwright 已安装（`pip install playwright && playwright install chromium`）

#### 执行命令

```bash
# 默认提取 SIT 环境 Token（企业选择器倒数第二个 → 合泰_测试）
python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env

# 指定企业位置（正数: 从顶部数 0-based; 负数: 从底部数 -1=最后一个）
python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env {enterprise_index}
```

#### Token 提取流程

```
[1/6] 打开登录页面 → 填写 SIT_USERNAME / SIT_PASSWORD
[2/6] 打开企业选择器 (.ant-select-selector)
[3/6] 滚动虚拟列表到底部 → 选择目标企业
[4/6] 关闭下拉框 → 点击登录按钮
[5/6] 拦截后续请求 → 提取 Headers
[6/6] 保存浏览器登录态 → context.storage_state() → .auth_state.json
```

#### 提取的产出

| 产出 | 环境变量 / 文件 | 示例值 | 用途 |
|------|---------------|--------|------|
| `authorization` | `SIT_TOKEN` | `Bearer eyJhbG...` | JWT Token，conftest.py 自动注入 API 请求（Step 5） |
| `fuly-tenant-id` | `SIT_TENANT_ID` | `20000012` | 租户 ID（如合泰_测试 = 20000012） |
| `fuly-user-id` | `SIT_USER_ID` | `812562...` | 用户 IAMS 统一账号 ID |
| `storage_state` | `SIT_STORAGE_STATE` → `.auth_state.json` | JSON 文件路径 | **浏览器登录态**（cookies + localStorage），UI 测试跳过登录（Step 6） |

#### 企业位置说明（SIT 环境，2026-08）

| 序号 | tenantCode | 名称 | 选择参数 |
|:---:|------|------|------|
| 0 | fengji_test | 丰基_测试 | `0` |
| 1 | ajn_test | AJN_测试 | `1` |
| ... | ... | ... | ... |
| 11 | HT_GC | **合泰_测试** | `-2` (默认) |
| 12 | QH-GC | 千禾_测试 | `-1` |

#### conftest.py 集成方式

##### API 测试（Step 5）

Token 写入 `.env` 后，conftest.py 的 `api_client` fixture 自动读取并注入：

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

##### UI 自动化测试（Step 6）

UI 测试通过 `SIT_STORAGE_STATE` 加载已认证的浏览器上下文，**跳过登录步骤**：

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

> ⚠️ **storage_state 有效期**：与 JWT Token 有效期一致。Token 过期后 cookies 也失效，需重新运行提取脚本刷新两者。

#### 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 下拉选项只有 9-10 个 | 虚拟列表未渲染全部选项 | 增加滚动步数，或先滚到底再选 |
| 点不中目标企业 | 选项被遮挡 | `Escape` 关闭下拉后再点登录按钮 |
| Token 过期 | JWT 有效期有限 | 重新运行提取脚本 |
| 企业位置变化 | 新增/删除了企业 | 先查看 `sysTenant/list` API 确认位置 |
| 页面加载慢 | 网络延迟 | 增加 `wait_for_timeout` 等待时间 |

> ⚠️ **有效期**：JWT Token 和登录态 cookies 有过期时间。建议每次执行测试前重新运行提取脚本刷新两者。若测试中途出现 401（API）或页面跳回登录页（UI），说明已过期，需重新提取。

---

### Step 4.3: 生成测试环境配置

根据环境选择结果，生成 `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml`。

**配置结构（精简版）：**

```yaml
# workflow/{REQ-ID}/{REQ-ID}-test-config.yaml

# --- 继承共享配置 ---
extends:
  accounts: ".claude/config/accounts.yaml"
  api: ".claude/config/api-conventions.yaml"
  global: ".claude/config/global-config.yaml"

# --- 环境选择 ---
environment:
  selected: sit                  # 当前选中
  available: [sit, uat, xinji, jingmen, ajn, kan, hetai]

# --- 本需求上下文 ---
requirement:
  id: "{REQ-ID}"
  title: "{需求标题}"
  target_enterprise: "{目标企业}"
  target_modules:
    - 销售
    - 采购

# --- 本需求特殊配置 ---
overrides:
  account_type: pc
  timeout_ms: 60000

# --- 服务依赖 ---
services:
  pms_mock:
    base_url: "{待确认:PMS_MOCK_URL}"
    required: true
    behaviors:
      - success
      - timeout
      - network_error
      - business_fail
  log_query:
    url: "{待确认:LOG_QUERY_URL}"
    required: true
  database:
    required: false
  redis:
    required: false

# --- 测试数据路径 ---
data:
  data_root: workflow/{REQ-ID}/{REQ-ID}-test-data
  cleanup_key: "QA{REQ-ID}"

# --- 前置检查门禁 ---
preflight_gates:
  - id: ENV-001
    name: 所选 IMS Web 可访问
    blocking: true
  - id: ENV-002
    name: 所选环境测试账号可登录
    blocking: true
  - id: ENV-003
    name: PMS Mock/测试替身可配置
    blocking: true
  - id: ENV-004
    name: 日志查询入口可按时间和节点过滤
    blocking: true
  - id: ENV-005
    name: 需求版本已部署
    blocking: true
```

> ⚠️ 环境详细配置（URL、UI选择器、模块名等）不内联，从 `environments/{key}.yaml` 动态加载。重试策略、超时等通用配置来自 `global-config.yaml`。账号凭证来自 `accounts.yaml`。

---

### Step 4.4: 环境健康检查与烟雾测试

#### 4.4.1 确认可用环境

IMS 平台当前可用环境（每个环境的完整配置保存在独立的 `environments/{key}.yaml` 文件中）：

| 环境 key | 类型 | PC URL | 企业选择器 | 配置文件 | 配置完整度 |
|----------|------|--------|------------|----------|-----------|
| sit | 标准测试 | `http://test.fj.dtsimple.pro` | 有 (13个企业) | [environments/sit.yaml](../environments/sit.yaml) | ✅ 完整 |
| uat | 验收环境 | `http://uat.fj.dtsimple.pro` | 有 (6个企业) | [environments/uat.yaml](../environments/uat.yaml) | ✅ 完整 |
| xinji | 客户模拟生产 | `http://bak.xinji.dtsimple.pro` | 无 | [environments/xinji.yaml](../environments/xinji.yaml) | ✅ 完整 |
| jingmen | 客户模拟生产 | `http://bak.jmym.dtsimple.pro` | 无 | [environments/jingmen.yaml](../environments/jingmen.yaml) | ⚠️ 待采集 |
| ajn | 客户模拟生产 | `http://bak.ajn.dtsimple.pro` | 无 | [environments/ajn.yaml](../environments/ajn.yaml) | ⚠️ 待采集 |
| kan | 客户模拟生产 | `http://bak.kan.dtsimple.pro` | 无 | [environments/kan.yaml](../environments/kan.yaml) | ⚠️ 待采集 |
| hetai | 客户模拟生产 | `http://bak.hetai.dtsimple.pro` | 无 | [environments/hetai.yaml](../environments/hetai.yaml) | ⚠️ 待采集 |

#### 4.4.2 生成健康检查脚本

> 📌 **健康检查脚本已独立为 [scripts/health_check.py](../scripts/health_check.py)**，支持 `--env` 参数动态指定环境。
> 脚本自动从 `environments/*.yaml` 加载环境配置，按 `services.*.required` 区分阻塞/非阻塞检查项。

```bash
# 默认环境
python scripts/health_check.py

# 指定环境
python scripts/health_check.py --env sit
python scripts/health_check.py --env uat
python scripts/health_check.py --env xinji
```

#### 4.4.3 预执行烟雾测试

> 📌 在进入数据准备和后续测试之前，执行最小化验证，确保全链路通畅。

**API 连通性检查**：
```bash
python scripts/auth_probe.py --env {selected_env} --terminal {account_type}
```

**页面可访问性检查**：
```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("{base_url}", wait_until='domcontentloaded')
    assert page.wait_for_selector('input[type="text"], .login-form', timeout=10000)
    browser.close()
```

**Token + 登录态获取验证**：
```bash
# 通过 Playwright 浏览器自动化提取 Token + 保存登录态（详见 Step 4.2.1）
python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env

# 验证 Token 和登录态均已就绪
python -c "
import os
from pathlib import Path
env_file = Path('workflow/{REQ-ID}/.env')
storage = Path('workflow/{REQ-ID}/.auth_state.json')
if env_file.exists():
    for line in open(env_file):
        if line.startswith('SIT_TOKEN=') and len(line.strip()) > 15:
            print('✅ SIT_TOKEN 已获取')
            break
    else:
        print('❌ SIT_TOKEN 未获取')
else:
    print('❌ .env 文件不存在')
if storage.exists():
    print(f'✅ .auth_state.json 已保存 ({storage.stat().st_size} bytes)')
else:
    print('❌ .auth_state.json 不存在')
"

# 验证 storage_state 可加载（快速冒烟）
python -c "
import json
from pathlib import Path
state = json.loads(Path('workflow/{REQ-ID}/.auth_state.json').read_text())
cookies = state.get('cookies', [])
origins = state.get('origins', [])
print(f'✅ storage_state 有效: {len(cookies)} cookies, {len(origins)} origins')
"
```

> ⚠️ **为什么不用 API 登录获取 Token？**  — IMS 登录页包含 Ant Design 虚拟滚动企业选择器和验证码，直接调登录 API 无法通过企业选择步骤。因此必须通过浏览器自动化完成完整登录流程后从请求 Headers 中提取 Token。详见 [ims-token-extraction.md](../skills/ims-token-extraction.md)。

**烟雾测试结果**：

| 检查项 | 状态 | 耗时 | 备注 |
|--------|:---:|:---:|------|
| API 连通性 | ✅/❌ | __ms | |
| 页面可访问 | ✅/❌ | __ms | |
| Token 获取 | ✅/❌ | __ms | |
| 登录态保存 | ✅/❌ | __ms | .auth_state.json |

> ⚠️ 烟雾测试任一失败 → 查阅 [debug-playbook.yaml](../../config/debug-playbook.yaml) → 修复后重新执行 → 全部通过后才进入数据准备。

#### 4.4.4 容器化环境（可选）

```bash
docker-compose -f docker-compose.test.yml up -d
```

#### 4.4.5 Mock 服务配置（可选）

```python
import responses
@responses.activate
def setup_mocks():
    responses.add(responses.GET, 'https://api.thirdparty.com/data',
                  json={'status': 'success', 'data': []}, status=200)
```

#### 4.4.6 生成健康检查报告

写入 `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md`：

```markdown
# {REQ-ID} 环境健康检查报告

## 可选执行环境
| 环境 | URL | 类型 | 企业选择器 | 执行命令 |
|------|-----|------|------------|----------|
| sit | http://test.fj.dtsimple.pro | 标准测试 | 有 | `health_check.py --env sit` |
| ... | ... | ... | ... | ... |

## 检查结果 ({env_name})
| 检查项 | 地址/配置 | 状态 | 说明 |
|--------|-----------|------|------|
| IMS Web | {url} | ✅/❌ | HTTP {status} |
| IMS 认证端点验证 | `auth_probe.py --env {env}` | ✅/❌ | |
| 登录凭证 | {username_env}/{password_env} | ✅/❌ | |
| PMS Mock | {pms_mock_url} | ✅/❌ | |
| 日志查询 | {log_url} | ✅/❌ | |
| 目标企业匹配 | {target_enterprise} | ✅/❌ | |
| pytest 插件完整性 | `pytest --collect-only` | ✅/❌ | |
| Python 编码环境 | `locale` / `chcp` | ✅/❌ | |
| requirements-dev.txt | `pip install -r requirements-dev.txt` | ✅/❌ | |

## 阻塞项
| 编号 | 阻塞项 | 需要补充 | 负责人 |
|------|--------|----------|--------|
| ENV-BLOCK-001 | 登录凭证 | 设置环境变量 | QA/管理员 |

## 结论
- [ ] 所有阻塞检查通过，进入数据准备
- [ ] 存在阻塞项，补齐后重试
```

---

## 第二部分：测试数据准备

---

### Step 4.5: 分析测试数据需求

#### 1. 从测试用例提取数据需求

遍历测试用例文档，提取每个用例所需的测试数据：

```markdown
### 数据需求清单

| 用例 ID | 数据需求 | 数据类型 | 数据来源 |
|---------|---------|---------|---------|
| TC-USER-001 | 用户账号、密码 | 基础数据 | 数据库预置 |
| TC-ORDER-001 | 商品、订单信息 | 业务数据 | API 创建 |
| TC-API-001 | 请求参数组合 | 参数化数据 | CSV/JSON 文件 |
| TC-BOUND-001 | 边界值数据 | 边界数据 | 计算生成 |
```

#### 2. 数据分类

| 数据类别 | 说明 | 示例 |
|----------|------|------|
| 基础数据 | 系统运行所需的最小数据集 | 用户、角色、权限、配置 |
| 业务数据 | 业务流程测试所需的数据 | 订单、商品、库存 |
| 参数化数据 | 数据驱动测试的多组输入/输出 | 登录参数组合、搜索条件 |
| 边界数据 | 边界值、异常值、极端值 | 空字符串、最大长度、特殊字符 |

---

### Step 4.6: 设计数据模型

#### 1. 定义数据结构

```markdown
### 数据模型定义

#### 用户数据模型
| 字段 | 类型 | 必填 | 约束 | 示例值 |
|------|------|------|------|--------|
| username | string | ✅ | 6-20位 | testuser001 |
| password | string | ✅ | 8-32位 | Test@12345 |
| email | string | ⬜ | 邮箱格式 | test@example.com |
| role | enum | ✅ | admin/user | user |

#### 订单数据模型
| 字段 | 类型 | 必填 | 约束 | 示例值 |
|------|------|------|------|--------|
| order_id | string | ✅ | 自动生成 | ORD20240101001 |
| product_id | string | ✅ | 存在性校验 | PROD001 |
| quantity | int | ✅ | > 0 | 5 |
| amount | decimal | ✅ | ≥ 0 | 99.99 |
```

#### 2. 数据关联关系

```
用户 (1) ──── (N) 订单
订单 (1) ──── (N) 订单明细
商品 (1) ──── (N) 订单明细
```

---

### Step 4.7: 创建测试数据集

#### 4.7.1 基础数据集

```json
// workflow/{REQ-ID}/{REQ-ID}-test-data/base/users.json
{
  "users": [
    {
      "username": "admin_test",
      "password": "Admin@12345",
      "email": "admin@test.com",
      "role": "admin",
      "description": "管理员测试账号"
    },
    {
      "username": "user_test",
      "password": "User@12345",
      "email": "user@test.com",
      "role": "user",
      "description": "普通用户测试账号"
    }
  ]
}
```

#### 4.7.2 参数化数据集

```csv
# workflow/{REQ-ID}/{REQ-ID}-test-data/params/login_params.csv
username,password,expected_code,expected_message
admin_test,Admin@12345,200,登录成功
admin_test,wrong_password,401,密码错误
nonexistent,Admin@12345,404,用户不存在
,Admin@12345,400,用户名不能为空
admin_test,,400,密码不能为空
```

#### 4.7.3 边界数据集

```json
// workflow/{REQ-ID}/{REQ-ID}-test-data/boundary/boundary_values.json
{
  "string_boundary": {
    "empty": "",
    "single_char": "a",
    "max_length": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "special_chars": "!@#$%^&*()_+{}|:<>?",
    "chinese": "测试数据中文",
    "sql_injection": "' OR '1'='1",
    "xss_script": "<script>alert('xss')</script>"
  },
  "number_boundary": {
    "zero": 0,
    "negative": -1,
    "max_int": 2147483647,
    "decimal": 0.01
  },
  "date_boundary": {
    "min_date": "1900-01-01",
    "max_date": "2099-12-31",
    "invalid_date": "2024-02-30"
  }
}
```

#### 4.7.4 配置数据

```yaml
# workflow/{REQ-ID}/{REQ-ID}-test-data/config/test_config.yaml
environment:
  base_url: "http://test-api.example.com"
  timeout: 30

test_data:
  max_retry: 3
  wait_interval: 1

accounts:
  admin:
    username: "admin_test"
    password: "Admin@12345"
  user:
    username: "user_test"
    password: "User@12345"
```

---

### Step 4.8: 构建数据工厂

#### 1. 数据工厂基类

```python
# workflow/{REQ-ID}/{REQ-ID}-test-data/factory/base_factory.py
"""数据工厂基类"""

import random
import string
from datetime import datetime, timedelta

class BaseDataFactory:
    """数据工厂基类 — 使用假数据，绝不从生产环境读取"""

    @staticmethod
    def generate_string(length=10, prefix="test"):
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
        return f"{prefix}_{suffix}"

    @staticmethod
    def generate_email(domain="test.com"):
        username = BaseDataFactory.generate_string(8)
        return f"{username}@{domain}"

    @staticmethod
    def generate_phone():
        prefix = random.choice(["138", "139", "158", "159"])
        suffix = ''.join(random.choices(string.digits, k=8))
        return f"{prefix}{suffix}"

    @staticmethod
    def generate_name():
        surnames = ["测试", "验证", "模拟"]
        return f"{random.choice(surnames)}用户{random.randint(1, 9999):04d}"

    @staticmethod
    def generate_date(start_year=2020, end_year=2025):
        start = datetime(start_year, 1, 1)
        end = datetime(end_year, 12, 31)
        delta = end - start
        random_days = random.randint(0, delta.days)
        return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")

    @staticmethod
    def generate_number(min_val=0, max_val=10000):
        return random.randint(min_val, max_val)
```

#### 2. 业务数据工厂

```python
# workflow/{REQ-ID}/{REQ-ID}-test-data/factory/business_factory.py
"""业务数据工厂"""

from base_factory import BaseDataFactory

class BusinessDataFactory(BaseDataFactory):

    @staticmethod
    def create_user_data(role="user"):
        return {
            "username": BaseDataFactory.generate_string(10, "user"),
            "password": "Test@12345",
            "email": BaseDataFactory.generate_email(),
            "phone": BaseDataFactory.generate_phone(),
            "role": role
        }

    @staticmethod
    def create_order_data(product_id, quantity=1):
        return {
            "product_id": product_id,
            "quantity": quantity,
            "amount": BaseDataFactory.generate_number(10, 1000),
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    @staticmethod
    def batch_create_users(count=10, role="user"):
        return [BusinessDataFactory.create_user_data(role) for _ in range(count)]
```

#### 3. 数据清理脚本

```python
# workflow/{REQ-ID}/{REQ-ID}-test-data/factory/cleanup.py
"""测试数据清理脚本"""

def cleanup_test_data():
    delete_test_users(prefix="user_")
    delete_test_orders(created_after="2024-01-01")
    remove_temp_files()
    print("测试数据清理完成")

if __name__ == '__main__':
    cleanup_test_data()
```

---

### Step 4.9: 数据完整性验证

#### 1. 数据完整性检查

| 检查项 | 检查方法 | 通过标准 |
|--------|---------|---------|
| 基础数据完整 | 检查所有必需数据是否存在 | 100% |
| 参数化数据完整 | 检查所有用例是否有对应数据 | 100% |
| 数据格式正确 | 验证数据类型和格式 | 无格式错误 |
| 数据关联正确 | 验证外键关联关系 | 无孤立数据 |

#### 2. 数据验证脚本

```python
# workflow/{REQ-ID}/{REQ-ID}-test-data/factory/validate.py
"""测试数据验证脚本"""

import json
import os

def validate_json_files(data_dir):
    errors = []
    for root, _, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.json'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        json.load(f)
                except json.JSONDecodeError as e:
                    errors.append(f"{filepath}: {e}")
    return errors

if __name__ == '__main__':
    errors = validate_json_files('../')
    if errors:
        print("数据验证失败:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("数据验证通过")
```

---

### Step 4.10: 编写测试数据文档

按 [模板文件映射](../references/template-mapping.md) 中的 `04-test-data` 模板编写，写入：

```
{项目根}/workflow/{REQ-ID}/{REQ-ID}-test-data.md
```

**文档结构**：

```markdown
# {REQ-ID} 测试数据

## 1. 数据概览
| 数据类别 | 文件路径 | 数据量 | 说明 |
|----------|---------|--------|------|
| 基础数据 | test-data/base/users.json | {数量} | 用户、角色 |
| 参数化数据 | test-data/params/login_params.csv | {数量} | 登录参数 |
| 边界数据 | test-data/boundary/boundary_values.json | {数量} | 边界值 |
| 配置数据 | test-data/config/test_config.yaml | - | 环境配置 |

## 2. 数据目录结构
    workflow/{REQ-ID}/{REQ-ID}-test-data/
    ├── base/
    ├── params/
    ├── boundary/
    ├── config/
    └── factory/

## 3. 数据使用说明
（含代码示例 — 加载基础数据、参数化数据、数据工厂使用）

## 4. 数据清理策略
| 清理时机 | 清理范围 | 清理方法 |
|----------|---------|---------|
| 测试前 | 上次残留数据 | cleanup.py |
| 测试后 | 本次创建数据 | cleanup.py |

## 5. 数据依赖关系
## 6. 数据脱敏规则
```

### 数据脱敏规则

> ⚠️ **IMS 涉及客户企业真实数据，任何从生产环境导入的数据必须经过脱敏处理。**

| 数据类型 | 脱敏方式 | 示例 |
|---------|---------|------|
| 姓名/联系人 | 替换为随机中文名或 `测试用户{序号}` | 张三 → 测试用户001 |
| 手机号 | 替换为 `1380000{序号}` 格式 | 13812345678 → 13800000001 |
| 身份证号 | 替换为合法的测试身份证号 | 使用公开的测试用身份证号段 |
| 金额/价格 | 保留数值范围，替换具体值 | 使用数据工厂随机生成 |
| 地址 | 替换为 `测试地址{序号}` | 福建省厦门市... → 测试地址001 |
| 邮箱 | 替换为 `test{序号}@test.ims` | real@company.com → test001@test.ims |

---

## 第三部分：准备完成确认

---

### Step 4.11: 统一审核请求

> ⚠️ **必须人工审核，不可跳过。** 本步骤同时审核环境和数据两部分产出物。

```
═══════════════════════════════════════════════════════
  Step 4: 测试准备 — 审核确认
═══════════════════════════════════════════════════════

第一部分 — 测试环境搭建：
  ✅ 执行环境: {env_key} ({env_url})
  ✅ 目标企业: {enterprise_name} / 无需选择（客户环境）
  ✅ API Token: SIT_TOKEN + SIT_USER_ID + SIT_TENANT_ID — 已通过 Playwright 提取
  ✅ UI 登录态: .auth_state.json — 已保存（Step 6 跳过登录）
  ✅ 健康检查: {通过数}/{总数} 项通过 (阻塞项: {n})
  ✅ 烟雾测试: API 连通 + 页面可访问 + Token 获取 — 全部通过
  ✅ 凭证就绪: {就绪数}/{总数} 项

第二部分 — 测试数据准备：
  ✅ 基础数据集: {n} 个文件
  ✅ 参数化数据集: {n} 个文件（覆盖 {m} 个用例）
  ✅ 边界数据集: {n} 个文件
  ✅ 数据工厂: {n} 个脚本（base_factory + business_factory + cleanup + validate）
  ✅ 数据验证: 通过（格式 + 覆盖率 + 关联关系）

请审核：
  1. ✅ 确认 → 进入 Step 5: API 测试
  2. 🔄 重新选择环境/企业 → 返回 4.1
  3. 📊 补充测试数据 → 返回 4.5
  4. ❌ 暂不继续 → 保留当前状态
```

---

### Step 4.12: 更新运行状态

审核通过后，更新 `workflow/{REQ-ID}/{REQ-ID}-run-state.yaml`：

```yaml
environment:
  selected: "{env_key}"
  previous: null
  confirmed_at: "{当前时间}"

test_data:
  prepared_at: "{当前时间}"
  last_validated_at: "{当前时间}"
  data_dir: "workflow/{REQ-ID}/{REQ-ID}-test-data/"
  integrity_check: "passed"

step_completion:
  step4:
    status: completed
    completed_at: "{当前时间}"
```

---

## 产出物

| 产物 | 路径 | 说明 |
|------|------|------|
| 环境选择脚本 | [scripts/env_selector.py](../scripts/env_selector.py) | 交互式环境选择（支持 --env / --list） |
| 环境标记文件 | `workflow/{REQ-ID}/.current_env` | 当前选中的环境+企业标识（含时间戳和来源） |
| 浏览器登录态 | `workflow/{REQ-ID}/.auth_state.json` | Playwright storage_state（cookies + localStorage），UI 自动化跳过登录 |
| 环境注册表（数据源） | `environments/{key}.yaml` | 每个环境一个独立文件 |
| 测试环境配置 | `workflow/{REQ-ID}/{REQ-ID}-test-config.yaml` | 多环境配置（从 environments/ 加载） |
| 健康检查脚本 | [scripts/health_check.py](../scripts/health_check.py) | 支持 --env 参数，动态发现环境 |
| 环境健康检查报告 | `workflow/{REQ-ID}/{REQ-ID}-env-health-check.md` | 含可选环境表和检查结果 |
| 测试数据文档 | `workflow/{REQ-ID}/{REQ-ID}-test-data.md` | 数据说明文档 |
| 基础数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/base/` | JSON 格式基础数据 |
| 参数化数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/params/` | CSV/JSON 参数化数据 |
| 边界数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/boundary/` | 边界值数据 |
| 配置数据 | `workflow/{REQ-ID}/{REQ-ID}-test-data/config/` | YAML 配置数据 |
| 数据工厂 | `workflow/{REQ-ID}/{REQ-ID}-test-data/factory/` | 自动化数据生成脚本 |

> 📌 所有产出物均为本地文件，不上传知识库。

---

## 完成标志

### 环境搭建
- [ ] **第一阶段**：执行环境已通过交互式选择（或命令行指定）
- [ ] **第二阶段**：目标企业已选择（或已确认跳过 — 客户环境）
- [ ] **第三阶段**：总体环境确认已通过用户明确确认（✅ 确认无误）
- [ ] 环境标记文件 `.current_env` 已写入（含 env + enterprise + selected_at）
- [ ] 所有 `environments/*.yaml` 环境配置文件存在且完整
- [ ] 环境配置已生成（test-config.yaml）
- [ ] 凭证就绪度检查已完成（缺失项已登记）
- [ ] **API Token 已通过 Playwright 自动提取**（`SIT_TOKEN` / `SIT_USER_ID` / `SIT_TENANT_ID` 已写入 `.env`）
- [ ] **浏览器登录态已保存**（`SIT_STORAGE_STATE` → `.auth_state.json`，供 Step 6 UI 自动化跳过登录）
- [ ] Token JWT payload 已验证（tenantId / userName 与目标企业匹配）
- [ ] 健康检查脚本支持 --env 参数，动态发现可用环境
- [ ] 已对默认环境执行健康检查
- [ ] 所有阻塞检查通过（或阻塞项已记录待处理）
- [ ] pytest 插件完整性检查通过
- [ ] Python 编码环境确认为 UTF-8
- [ ] requirements-dev.txt 依赖已安装
- [ ] 预执行烟雾测试通过（API 连通 + 页面可访问 + Token 获取）

### 测试数据
- [ ] 测试数据需求已分析（从测试用例提取）
- [ ] 数据模型已设计（字段、类型、约束）
- [ ] 基础数据集已创建
- [ ] 参数化数据集已创建（CSV/JSON/YAML）
- [ ] 边界数据集已创建
- [ ] 数据工厂脚本已编写
- [ ] 数据清理脚本已编写
- [ ] 数据验证已通过
- [ ] 测试数据文档已生成

### 审核与状态
- [ ] 已执行统一审核请求（Step 4.11），用户已明确确认"通过"
- [ ] run-state.yaml 已更新（step_completion.step4 = completed + test_data 节点）

---

## 注意事项

### 环境相关
1. **环境选择策略**: 默认使用 sit，除非需求明确要求其他环境
2. **客户环境谨慎**: 客户模拟生产环境数据不可重置，操作前务必确认
3. **凭证安全**: 环境变量中存储凭证，不在文档中暴露明文

### 数据相关
1. **数据隔离**: 测试数据必须与生产数据严格隔离
2. **数据可重复**: 测试数据应支持重复创建和清理
3. **数据独立性**: 每个测试用例的数据应相互独立
4. **数据安全**: 测试数据中不得包含真实敏感信息
5. **数据版本**: 数据文件应纳入版本控制

---

## 异常处理

### 环境服务不可用

```
以下服务不可用：
  • {服务名}: {地址}

请确认：
  1. 服务是否启动
  2. 网络连接是否正常
  3. 防火墙是否阻止访问
  4. 联系运维工程师检查
```

### 登录凭证未配置

```
环境变量未设置：{VAR_NAME}

设置方法：
  ! export {VAR_NAME}='你的账号'
  ! export {VAR_NAME}='你的密码'

然后重新执行：
  python scripts/health_check.py --env {env_name}
```

### Token 提取失败

```
Token 提取失败：{错误信息}

常见原因及处理：
  1. 页面加载超时 → 增加 wait_for_timeout 等待时间
  2. 企业选择器变化 → 检查 .ant-select-selector 是否存在
  3. 企业位置偏移 → 查看 sysTenant/list API 确认当前列表顺序
  4. 虚拟列表未渲染 → 增加滚动步数或等待时间
  5. 登录按钮不可点击 → 确认用户名密码是否填写成功

排查命令：
  # 查看当前企业列表
  curl -H "Authorization: Bearer {手动获取的Token}" \
       http://test.fj.dtsimple.pro/api/sysTenant/list

然后重新执行：
  python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env {enterprise_index}
```

### Token 过期（测试执行中）

```
API 返回 401 Unauthorized — Token 已过期

处理：
  # 重新提取 Token
  python scripts/ims_token_extractor.py workflow/{REQ-ID}/.env

  # 验证新 Token
  python -c "
  import os, base64, json
  from pathlib import Path
  for line in open('workflow/{REQ-ID}/.env'):
      if line.startswith('SIT_TOKEN='):
          tok = line.split('=',1)[1].strip().split(' ')[1]
          payload = json.loads(base64.b64decode(tok.split('.')[1] + '=='))
          print(f'tenantId={payload.get(\"tenantId\")}, user={payload.get(\"userName\")}')
  "
```

### 数据库连接失败

```
数据库连接失败：{host}:{port}

请确认：
  1. 数据库服务是否启动
  2. 连接凭证是否正确
  3. 网络是否可达
```

### 数据初始化失败

```
基础数据初始化失败：
  • {错误信息}

处理：
  1. 检查数据格式是否正确
  2. 检查数据库表结构是否匹配
  3. 检查是否有唯一约束冲突
```

---

→ **Step 4 已完成** → 进入 [Step 5: API 测试](step5-api-test.md)
