# QA Harness 快速上手指南

> 面向 IMS 平台测试人员的简明操作手册 | 预计阅读 15 分钟 | 上手 30 分钟

---

## 目录

1. [环境准备](#1-环境准备)
2. [首次初始化](#2-首次初始化)
3. [日常工作流](#3-日常工作流)
4. [IMS 专属能力](#4-ims-专属能力)
5. [常见问题](#5-常见问题)

---

## 1. 环境准备

### 1.1 安装 Claude Code

```bash
# 安装 Claude Code CLI
npm install -g @anthropic-ai/claude-code

# 验证安装
claude --version
```

### 1.2 克隆 fuly-harness 仓库

```bash
# 克隆中央仓库（只需一次）
git clone http://git.dtsimple.pro/ai-project/fuly-harness.git ~/.fuly-harness

# 或更新到最新版本
cd ~/.fuly-harness
git pull origin main
```

### 1.3 准备 IMS 项目

```bash
# 克隆你要测试的 IMS 项目
git clone <ims-project-url>
cd <ims-project>
```

---

## 2. 首次初始化

### 2.1 启动 Claude Code

```bash
# 在 IMS 项目目录下启动
cd <ims-project>
claude
```

### 2.2 执行初始化命令

在 Claude Code 对话中输入：

```
/init-harness
```

### 2.3 按提示完成初始化

初始化分为 4 个阶段，按提示操作即可：

| 阶段 | 操作 | 说明 |
|------|------|------|
| **前置 P2: 禅道凭证** | 输入禅道账号密码 | 用于自动拉取需求 |
| **岗位 P1: 模板生成** | 确认项目 → 扫描 → 生成模板 | 自动检测项目信息、分析技术栈，生成测试模板到 `.claude/templates/` |
| **岗位 P2: 技能规范同步** | 等待同步完成 | 同步 13 个测试规范与共享配置 |
| **后置 P1: 收尾清理** | 等待清理完成 | 清理临时文件，输出完成报告 |

### 2.4 初始化完成标志

看到以下输出表示初始化成功：

```
═══ 初始化完成 ═══

✓ 禅道凭证已配置
✓ 项目信息已确认
✓ 项目扫描已完成
✓ Harness 模板已生成
✓ 技能规范已同步
✓ 收尾清理已完成

下一步：
  1. 查看生成的模板：.claude/templates/
  2. 开始承接需求：输入需求编号或描述
```

---

## 3. 日常工作流

### 3.1 承接新需求

初始化完成后，直接告诉 Claude 你要测试的需求：

```
测试需求 3908：销售订单新增发票功能
```

或从禅道拉取：

```
测试禅道需求 123
```

### 3.2 工作流 9 步骤

Claude 会自动引导你完成以下 9 个步骤：

| Step | 做什么 | 产出物 | 上传知识库 |
|------|--------|--------|:---:|
| 1 | 读PRD → 分析测试范围/重点/风险 | 需求分析文档 | ✅ |
| 2 | 按规范设计测试用例 | 测试用例文档 | ✅ |
| 3 | 拆解测试任务 + 工作量评估 | 任务清单 | ❌ |
| 4 | 选环境 → 配置 → 健康检查 → 准备数据 + 数据工厂 | 环境配置 + 测试数据 | ❌ |
| 5 | 写API测试脚本 → 执行 | API测试报告 | ❌ |
| 6 | 写E2E自动化脚本 → 执行 → 脚本上传知识库 | 自动化脚本文件夹 | ✅ |
| 7 | 执行测试 → 提Bug到禅道 → 回归验证 → 关闭Bug | 缺陷报告 | ❌ |
| 8 | 汇总质量指标 → 给出发布建议 | 质量报告 | ✅ |
| 9 | 确认完成 → 输出总结 | 完成报告 | ❌ |

### 3.3 核心规则

> ⚠️ **审核门禁**：每个步骤完成后，Claude 会请求你审核确认，输入"通过"才会进入下一步。
>
> ⚠️ **知识库上传**：Step 1/2/6/8 的产出物需审核后上传知识库定稿，Claude 会自动处理命名和上传。
>
> ⚠️ **阻断规则**：Step 1/2 输入文件（PRD等）不存在会阻断流程，必须解决后才能继续。
>
> ⚠️ **回退机制**：如果发现问题，可以回退到之前的步骤重新执行。

### 3.4 复杂度自适应

工作流会根据用例数量自动匹配执行模式：

| 用例数 | 模式 | 特点 |
|:------:|------|------|
| < 10 | 🟢 简化 | 跳过Subagent编排，串行执行 |
| 10-30 | 🟡 标准 | 标识并行任务组 |
| > 30 | 🔴 完整 | 完整编排（token预算+回退策略） |

---

## 4. IMS 专属能力

### 4.1 需求分析（Step 1）

针对 IMS 平台的专项能力：

- **需求分类**：自动识别新增/变更/存量需求，匹配不同测试策略
- **文档审计**：检查 PRD 中的 API/枚举/结构问题
- **状态机分析**：每个状态转换自动生成测试用例
- **测试数据编目**：识别用户/物料/客户/仓库等实体数据

### 4.2 测试用例设计（Step 2）

- **优先级框架**：P0/P1/P2/P3 定义与阻塞条件
- **用例前缀系统**：F-/C-/U-/X-/V-/L-/D-/A-/P-/N-/T-
- **安全测试**：认证/授权/输入/数据/会话安全

### 4.3 API 测试（Step 5）

- **REST/MCP 混合测试**：支持 IMS 的混合接口模式
- **核心规则**：MCP 不绕过 API contract、参数先 validate、凭据 secret reference
- **报告区分**：测试框架缺陷/服务端观察/契约漂移/产品缺陷

### 4.4 自动化测试（Step 6）

- **数据驱动框架**：六组件架构
- **Flaky Test 策略**：--reruns 2 --reruns-delay 5
- **Test Data Lifecycle**：setup → test → cleanup 三步流水线
- **IMS UI 注意事项**：Ant Design 表格、按钮选择器、DatePicker 等

### 4.5 测试执行（Step 7）

- **执行环境顺序**：SIT → 客户验证 → 上线
- **通过标准**：各阶段 P0/P1/P2/P3 通过率要求
- **缺陷趋势可视化**：matplotlib 趋势图

### 4.6 质量报告（Step 8）

- **趋势分析**：Improving/Watch/Action 解读
- **质量仪表盘可视化**：matplotlib 仪表盘
- **行业基准对比**：用例通过率/缺陷密度/自动化实现率
- **自动化三段指标**：可自动化数/已实现数/已执行数（统一口径）

---

## 5. 常见问题

### Q1: 如何配置测试账号？

IMS 平台有五类账号：**PAC**（管理后台）、**PC**（业务终端）、**PDA**（手持）、**平板**（产线）、**M2M**（外部系统）。

**配置文件**: `.claude/config/accounts.yaml` 定义了各账号类型在不同环境下使用的环境变量名。

**设置方法**:
```bash
# 示例：设置 SIT 环境的 PC 终端账号
export SIT_USERNAME='your_account'
export SIT_PASSWORD='your_password'

# 设置 PAC 管理后台账号
export PAC_SIT_USERNAME='your_admin_account'
export PAC_SIT_PASSWORD='your_admin_password'

# 设置 PDA 手持终端账号
export PDA_SIT_USERNAME='your_pda_account'
export PDA_SIT_PASSWORD='your_pda_password'
```

**验证配置**:
```python
from claude_tests import get_config
config = get_config()
username, password = config.get_credential("pc")
print(f"PC 账号: {username} (已配置: {bool(username)})")
```

> 📌 密码绝不写入配置文件，仅通过环境变量注入。详见 `.claude/config/accounts.yaml` 中的完整账号注册表。

### Q2: 初始化时提示"无法访问 git.dtsimple.pro"

**解决**：
1. 检查网络连接，确保能访问公司内网
2. 如需 VPN，先连接 VPN 再重试
3. 如仍无法访问，联系 IT 确认网络权限

### Q3: 禅道凭证配置失败

**解决**：
1. 确认禅道账号密码正确
2. 确认禅道地址：http://zentao.dtsimple.pro/zentao
3. 如忘记密码，在禅道系统重置

### Q4: 环境健康检查失败

**解决**：
1. 检查 VPN 是否已连接
2. 确认环境 URL 是否正确
3. 检查账号环境变量是否已配置（参考 Q1）

### Q5: 技能规范同步失败

**解决**：
1. 确认有 git.dtsimple.pro 的访问权限
2. 如提示权限不足，联系仓库管理员申请
3. 可暂时跳过，使用各规范文件中内置的默认规范

### Q6: 工作流执行到一半中断了

**解决**：
1. 重新启动 Claude Code
2. 告诉 Claude "继续需求REQ-xxx"
3. Claude 会自动检测进度并从断点继续

### Q7: Step被阻断无法继续

**解决**：
1. 返回前置步骤，确认审核已通过
2. 确认知识库已上传定稿
3. 对于 Step 1/2，确认输入文件（PRD等）已就位

### Q8: 客户环境数据不可重置

**解决**：
1. 优先选择 SIT 环境进行测试
2. 客户环境仅做最终验证
3. 如需在客户环境测试，提前与客户沟通数据恢复方案

### Q9: 如何更新到最新版本的 Harness？

**解决**：
```bash
# 1. 更新 fuly-harness 仓库
cd ~/.fuly-harness
git pull origin main

# 2. 在项目中执行更新命令
cd <ims-project>
claude
/update-harness
```

### Q10: 测试产出物在哪里？

**位置**：
- 工作流产出物：`<项目根>/workflow/`
- 测试模板：`.claude/templates/`
- 内部规范：`skills/`
- 项目信息：`.claude/project-info/`

### Q11: 如何查看已上传到知识库的文档？

**方法**：
1. 访问知识库 Git 仓库：http://git.dtsimple.pro/ai-project/fuly-knowledge-library
2. 或使用 Claude 命令：`knowledge_list_requirements(iteration="v1.0")`

### Q12: 多个需求可以并行测试吗？

**建议**：
- 每个需求使用独立的 Claude Code 会话
- 需求之间通过知识库的 REQ-ID 关联
- 避免在同一会话中混合多个需求

---

## 附录：快速命令参考

| 场景 | 命令 |
|------|------|
| 首次初始化 | `/init-harness` |
| 更新 Harness | `/update-harness` |
| 测试知识库需求 | `测试需求 REQ001` |
| 查看工作流进度 | `当前进度` |
| 回退到上一步 | `回退` |

---

## 获取帮助

- **文档**：查看 [README.md](README.md) 了解完整工作流
- **IMS 测试指南**：查看 [IMS_TESTING_GUIDE.md](IMS_TESTING_GUIDE.md) 了解各模块测试重点
- **问题反馈**：在 fuly-harness 仓库提交 Issue

---

> **提示**：首次使用建议先在演示项目上练习，熟悉流程后再用于正式项目。
