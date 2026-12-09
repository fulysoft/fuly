# Phase 2: 技能规范与共享配置同步

> 返回主控: [master.md](master.md)
> 前置: Phase 1 完成（Harness 模板已生成）

---

## 前置确认

在开始同步前，确认以下信息：

```bash
# 确认当前项目目录
pwd

# 确认 .claude/templates/ 已存在（Phase 1 产出）
ls .claude/templates/
```

如果 `.claude/templates/` 不存在，请先完成 Phase 1（模板生成）。

---

## 目标

将技能规范（skills/）、共享配置（config/）和 Python 模块（claude_tests/）同步到目标项目，为日常工作流提供完整的规范参考和统一工具。测试规范已内部化为 skills/ 目录下的独立文档，不再依赖外部 Git 仓库。

---

## 执行步骤

### Step 2.1: 同步共享配置和 Python 模块

将 Harness 模板仓库中的共享配置和 Python 模块复制到目标项目：

```bash
# 确保目标目录存在
mkdir -p {target_dir}/.claude/config
mkdir -p {target_dir}/.claude/claude_tests

# 复制共享配置 YAML（如本地有修改，先提示用户）
cp -n {harness_root}/quality-assurance-engineer/config/*.yaml {target_dir}/.claude/config/ 2>/dev/null || echo "部分文件已存在，跳过"

# 复制 Python 共享模块
cp {harness_root}/quality-assurance-engineer/tests/*.py {target_dir}/.claude/claude_tests/
```

**预期内容**:

| 文件 | 用途 |
|------|------|
| `.claude/config/accounts.yaml` | 账号注册表（PAC/PC/PDA/Tablet/M2M） |
| `.claude/config/api-conventions.yaml` | API 调用规约（固定Header/参数/认证/性能基线） |
| `.claude/config/global-config.yaml` | 全局配置（超时/重试/开关/日志/测试数据标识） |
| `.claude/config/archive-rules.yaml` | 测试产出物归档规则 |
| `.claude/config/debug-playbook.yaml` | 调试与排障手册 |
| `.claude/config/escalation-rules.yaml` | 问题升级规则 |
| `.claude/claude_tests/__init__.py` | 统一导出（get_config, BaseAPIClient, auth_manager） |
| `.claude/claude_tests/config_loader.py` | 五层优先级配置加载器 |
| `.claude/claude_tests/api_client.py` | API 客户端基类（自动注入固定Header/参数/超时） |
| `.claude/claude_tests/auth_manager.py` | 多账号类型 Token 缓存与自动刷新 |

**冲突处理**:

```
检测到 .claude/config/ 或 .claude/claude_tests/ 中已有本地修改：

请选择：
  1. 保留本地修改（不覆盖）
  2. 覆盖本地文件（使用模板最新版本）
  3. 逐个文件确认
```

> 📌 **说明**: 这些文件是 IMS 测试的基础设施。`config/` 定义了什么账号、怎么调接口、超时多久；`claude_tests/` 提供了自动应用这些规约的 Python 类。详见 [配置抽离方案](../references/config-extraction-plan.md)。

---

### Step 2.2: 同步 Harness 内部文档到 `.claude/`

> ⚠️ 本步骤同步 `quality-assurance-engineer/` 下的 **workflow / templates / skills / references / environments** 五个目录到目标项目的 `.claude/` 下。这是工作流步骤文件、模板、技能规范、参考文档和环境配置的来源。

**同步清单**：

| 源目录（harness） | 目标路径（项目） | 内容 |
|---|---|---|
| `quality-assurance-engineer/workflow/` | `.claude/workflow/` | 9 个 step 步骤定义 |
| `quality-assurance-engineer/templates/` | `.claude/templates/` | 9 个产出物模板 |
| `quality-assurance-engineer/skills/` | `.claude/skills/` | 13 个技能规范 |
| `quality-assurance-engineer/references/` | `.claude/references/` | 内部参考文档 |
| `quality-assurance-engineer/environments/` | `.claude/environments/` | 7 个环境定义 YAML |

#### 真实内容变更判断（强制）

> 禁止仅因"文件被重新生成 / 格式化工具跑过 / 行尾 CRLF 变化"就覆盖目标项目。必须先 diff 确认有**真实内容变更**再覆盖。

```bash
for DIR in workflow templates skills references environments; do
  SRC={harness_root}/quality-assurance-engineer/$DIR
  DST={target_dir}/.claude/$DIR
  [ ! -d "$SRC" ] && continue

  if [ ! -d "$DST" ]; then
    cp -r "$SRC" "$DST"
    echo "✓ $DIR/ 首次安装"
    continue
  fi

  REAL_DIFF=$(diff -r --strip-trailing-cr \
    -I '^[[:space:]]*$' \
    -x '.DS_Store' -x '*.bak' \
    "$SRC" "$DST" | head -n 20)

  if [ -z "$REAL_DIFF" ]; then
    echo "• $DIR/ 无真实变更，跳过"
  else
    echo "✓ $DIR/ 真实变更，覆盖"
    rm -rf "$DST"
    cp -r "$SRC" "$DST"
  fi
done
```

#### `/update-harness` 时的特殊处理

`/update-harness` 场景下，用户可能在 `.claude/workflow/` 下**本地修改了某些 step**。覆盖前必须确认：

```bash
cd {target_dir}/.claude/workflow
git log --oneline -n 5 2>/dev/null
```

> ⚠️ **默认行为**：若检测到 `.claude/workflow/` 有本地 git 历史，**先询问用户**再覆盖。`.claude/templates/`、`.claude/skills/`、`.claude/references/`、`.claude/environments/` 同理。

---

### Step 2.3: 验证同步结果

```bash
# 检查所有规范目录和共享模块
ls -la {target_dir}/.claude/references/
ls -la {target_dir}/.claude/config/
ls -la {target_dir}/.claude/claude_tests/

# 检查 Step 2.2 同步的 5 个 harness 内部目录
ls -la {target_dir}/.claude/workflow/
ls -la {target_dir}/.claude/templates/
ls -la {target_dir}/.claude/skills/
ls -la {target_dir}/.claude/environments/

# 检查关键文件是否存在
ls {target_dir}/.claude/config/accounts.yaml
ls {target_dir}/.claude/config/api-conventions.yaml
ls {target_dir}/.claude/config/global-config.yaml
ls {target_dir}/.claude/claude_tests/__init__.py
ls {target_dir}/.claude/claude_tests/config_loader.py
ls {target_dir}/.claude/claude_tests/api_client.py
ls {target_dir}/.claude/claude_tests/auth_manager.py

# harness 内部文档
ls {target_dir}/.claude/workflow/step1-requirement-analysis.md
ls {target_dir}/.claude/workflow/step8-quality-report.md
ls {target_dir}/.claude/templates/01-test-requirement-analysis.md
ls {target_dir}/.claude/templates/03-test-cases.md
ls {target_dir}/.claude/skills/test-case-design-spec.md
ls {target_dir}/.claude/skills/api-test-spec.md
ls {target_dir}/.claude/references/test-architecture.md
ls {target_dir}/.claude/references/template-mapping.md
ls {target_dir}/.claude/environments/sit.yaml
```

**验证清单**:

| 检查项 | 状态 |
|--------|------|
| accounts.yaml 已就位 | ✅/❌ |
| api-conventions.yaml 已就位 | ✅/❌ |
| global-config.yaml 已就位 | ✅/❌ |
| claude_tests 模块已就位 | ✅/❌ |
| `.claude/workflow/` 9 个 step 文件已就位 | ✅/❌ |
| `.claude/templates/` 9 个产出物模板已就位 | ✅/❌ |
| `.claude/skills/` 13 个技能规范已就位 | ✅/❌ |
| `.claude/references/` 内部参考文档已就位 | ✅/❌ |
| `.claude/environments/` 7 个环境 YAML 已就位 | ✅/❌ |
| 关键文件存在 | ✅/❌ |

---

### Step 2.4: 注入 CLAUDE.md 引用

在目标项目 CLAUDE.md 中添加规范引用：

```markdown
<!-- fuly-harness:references -->
## 技能规范参考

| 规范 | 路径 | 使用阶段 |
|------|------|---------|
| 测试用例设计规范 | .claude/skills/test-case-design-spec.md | Step 2: 测试用例设计 |
| API 测试规范 | .claude/skills/api-test-spec.md | Step 5: API 测试 |
| 自动化测试规范 | .claude/skills/automation-test-spec.md | Step 6: 自动化测试 |
| 测试执行规范 | .claude/skills/test-execution-spec.md | Step 7: 测试执行与缺陷 |
| 质量报告规范 | .claude/skills/quality-report-spec.md | Step 8: 质量报告 |

## 共享配置与工具模块

| 文件 | 路径 | 用途 |
|------|------|------|
| 账号注册表 | .claude/config/accounts.yaml | PAC/PC/PDA 等账号体系 |
| API 调用规约 | .claude/config/api-conventions.yaml | 固定Header/参数/认证/性能基线 |
| 全局配置 | .claude/config/global-config.yaml | 超时/重试/开关/日志 |
| Python 共享模块 | .claude/claude_tests/ | 配置加载器/API客户端/认证管理器 |
<!-- /fuly-harness:references -->
```

---

## 同步报告

```
═══ 技能规范与共享配置同步完成 ═══

同步结果:
  ✓ 共享配置 → .claude/config/
  ✓ Python 模块 → .claude/claude_tests/
  ✓ workflow/ → .claude/workflow/   (真实变更: ✓/跳过)
  ✓ templates/ → .claude/templates/ (真实变更: ✓/跳过)
  ✓ skills/ → .claude/skills/       (真实变更: ✓/跳过)
  ✓ references/ → .claude/references/ (真实变更: ✓/跳过)
  ✓ environments/ → .claude/environments/ (真实变更: ✓/跳过)

文件统计:
  • 共享配置: 6 个 YAML 文件
  • Python 模块: 4 个 .py 文件
  • workflow: 9 个 step 文件
  • templates: 9 个产出物模板
  • skills: 13 个技能规范
  • references: 10 个内部参考文档
  • environments: 7 个环境 YAML

CLAUDE.md:
  ✓ 已添加技能规范引用
  ✓ 已添加共享配置引用

下一步:
  1. 执行日常工作流时，各步骤会自动读取对应技能规范
  2. 测试脚本通过 `from claude_tests import get_config, BaseAPIClient` 使用共享模块
  3. 如需更新规范，运行 /update-harness 重新同步
```

---

## 异常处理

### 规范文件缺失

```
关键文件缺失：
  • {缺失文件1}
  • {缺失文件2}

处理：
  1. 检查 Harness 模板仓库是否完整
  2. 重新拉取 Harness 仓库最新版本
  3. 如持续缺失，联系 Harness 维护者
```

---

## 注意事项

1. **Harness 版本**: 确保 Harness 模板仓库已拉取最新版本
2. **增量更新**: 使用 `/update-harness` 时可增量更新规范文件
3. **本地修改**: 如本地有修改，同步时会提示冲突处理
4. **规范版本**: 建议定期更新规范文件，保持与团队一致
