# Phase: 增量同步 workflow 和 templates

> 返回主控: [../master.md](../master.md)
> 适用命令: `/init-harness` 和 `/update-harness` 均执行本阶段

---

## 目标

将 fuly-harness 仓库中的 `workflow/` 和 `templates/` 同步到目标项目的 `.claude/workflow/` 和 `.claude/templates/`，**只更新有真实内容变化的文件**，避免因换行符差异导致的不必要变更。

---

## 同步规则（重要）

### ⛔ 最高优先级：禁止格式调整

> **核心原则：只改内容，不改格式。格式稳定性的优先级高于模板一致性。**

以下操作 **绝对禁止**：

- ❌ 重新对齐 Markdown 表格列
- ❌ 拆分或合并 `>` 引用块行
- ❌ 增删空行
- ❌ 转换换行符（CRLF ↔ LF）
- ❌ 改动 Markdown 转义字符
- ❌ 重新格式化任何 Markdown 语法

**唯一的合法变更是内容本身的增删改，格式必须与目标项目现有文件完全一致。**

### 操作禁令

1. **必须 bash diff 对比，禁止 Read 后脑内对比** — Claude 读取 Markdown 后重写会按自己的格式偏好排版
2. **必须 cp 复制，禁止 Read+Write** — Write 工具会重新格式化 Markdown
3. **sed 只作用于已复制的文件，禁止全量 glob** — 用 `$COPIED_FILES` 而非 `*.md`

### 核心原则：只更新有真实变化的文件

在复制每个文件前，**必须对比源文件和目标文件的内容**：

1. **读取源文件**：从 fuly-harness 仓库读取 `{role}/workflow/{filename}` 或 `{role}/templates/{filename}`
2. **读取目标文件**：从目标项目读取 `.claude/workflow/{filename}` 或 `.claude/templates/{filename}`（如果存在）
3. **对比内容**：
   - 如果目标文件不存在 → 直接复制
   - 如果目标文件存在 → 对比内容（**忽略换行符差异**）
   - 如果内容相同（忽略换行符） → **跳过，不覆盖**
   - 如果内容不同（忽略换行符后仍有差异） → 覆盖为目标文件

### 对比方法

使用以下方式对比文件内容：

```bash
# 方法 1: 使用 diff --ignore-all-space（推荐）
diff --ignore-all-space {source_file} {target_file}

# 方法 2: 使用 git diff --ignore-all-space
git diff --ignore-all-space --no-index {source_file} {target_file}
```

如果 diff 返回空（无输出），说明内容相同（忽略换行符），**不要覆盖**。

### 换行符处理

- **保持目标项目原有的换行符格式**
- 如果目标项目使用 LF，新文件也使用 LF
- 如果目标项目使用 CRLF，新文件也使用 CRLF
- 可以通过 `file` 命令或读取目标文件的前几行来判断换行符格式

```bash
# 检查目标文件的换行符格式
file .claude/workflow/step1-requirement-and-gap-analysis.md
# 输出包含 "LF" 或 "CRLF"
```

---

## 执行步骤

### Step 0: 同步 KNOWLEDGE.md

在同步 workflow/ 之前，确保 KNOWLEDGE.md 与 fuly-harness 仓库的最新版本一致。

```bash
# 检查是否存在
ls .claude/KNOWLEDGE.md 2>/dev/null

# 对比内容（忽略换行符差异）
diff --ignore-all-space {FULY_HARNESS_ROOT}/KNOWLEDGE.md .claude/KNOWLEDGE.md
```

- **文件不存在** → 直接复制
- **内容相同**（diff 无输出） → 跳过
- **内容不同** → 覆盖为最新版本

```bash
cp {FULY_HARNESS_ROOT}/KNOWLEDGE.md .claude/KNOWLEDGE.md
```

> 该文件是 workflow 文件中 `[统一上传规则](../KNOWLEDGE.md#...)` 等链接的目标，必须存在于 `.claude/` 目录下。

### Step 1: 确定文件列表

列出需要同步的文件：

**workflow/ 目录**（所有 step 文件）:
- step1-requirement-and-gap-analysis.md
- step2-tech-doc.md
- step3-task-breakdown.md
- step4-coding.md
- step5-unit-test.md
- step6-code-review.md
- step7-submit-mr.md
- step8-requirement-complete.md

**templates/ 目录**（所有模板文件）:
- gap-analysis-back-end.md
- tech-doc-back-end.md
- task-breakdown-back-end.md
- code-review-back-end.md
- execution-trace-back-end.md
- evaluation-back-end.md
- pr-template.md（如有）

### Step 2: 逐个文件对比并同步

对于每个文件：

1. **读取源文件**：从 fuly-harness 仓库读取
2. **检查目标文件是否存在**：
   ```bash
   ls .claude/workflow/{filename} 2>/dev/null
   ```
3. **如果不存在** → 直接复制源文件到目标，记录到 `$COPIED_FILES`
4. **如果存在** → 对比内容：
   ```bash
   # ⚠️ 初始化 COPIED_FILES 变量（首次执行时）
   COPIED_FILES="${COPIED_FILES:-}"

   # 对比内容（忽略换行符和格式差异）
   if diff --ignore-all-space --ignore-blank-lines \
     <(sed -e 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' \
         -e 's/-\{4,\}/---/g' -e 's/[\\]//g' {source}) \
     <(sed -e 's/-\{4,\}/---/g' -e 's/[\\]//g' {target}) > /dev/null 2>&1; then
       echo "✓ {filename} 内容相同，跳过"
   else
       echo "✎ {filename} 内容有变化，更新"
       # 使用 cp 原样复制（绝对禁止 Read 后 Write！）
       cp {source} {target}
       # 记录已复制的文件（供 Step 3 使用）
       COPIED_FILES="$COPIED_FILES {target}"
   fi
   ```

> ⚠️ **执行纪律**：必须用 bash 命令对比，不允许 Read 后脑内对比。必须用 `cp` 复制，不允许 Read+Write。

### Step 3: 修复已复制文件中的 KNOWLEDGE.md 引用路径

workflow 源文件中使用 `../../KNOWLEDGE.md`（在 fuly-harness 仓库内正确），但复制到目标项目 `.claude/workflow/` 后，相对路径需要调整为 `../KNOWLEDGE.md`。

> ⚠️ **只能对 Step 2 中实际被 `cp` 复制的文件执行 sed！绝对禁止对 `.claude/workflow/*.md` 全部文件运行 sed！**

```bash
# ✅ 正确方式：只对已复制的文件修复路径
for f in $COPIED_FILES; do
    if [[ "$f" == *".claude/workflow/"* ]]; then
        sed -i 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' "$f"
    fi
done

# ❌ 禁止方式：对所有文件运行 sed（会修改被跳过的文件，产生噪音！）
# sed -i 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' .claude/workflow/*.md
```

### Step 3.5: 跳过 commands 同步

> ⚠️ **不需要同步 commands 文件**。
>
> `.claude/commands/update-harness.md` 等命令文件由 `bin/fuly-harness` 脚本在初始化时生成，
> 内容是静态的命令存根（指向 master.md），不会因 harness 模板更新而改变。
> 跳过此步骤以避免不必要的文件读写操作（Read+Write 是产生格式噪音的常见来源）。

### Step 4: 输出同步报告

```
═══════════════════════════════════════════════════════
  workflow/ 和 templates/ 同步完成
═══════════════════════════════════════════════════════

同步结果:
  ✓ step1-requirement-and-gap-analysis.md — 内容相同，跳过
  ✓ step2-tech-doc.md — 内容相同，跳过
  ✎ step7-submit-mr.md — 内容有变化，已更新
  + step9-new-step.md — 新文件，已添加

总计: {updated_count} 个文件更新，{skipped_count} 个文件跳过，{added_count} 个新文件

═══════════════════════════════════════════════════════
```

---

## 最终验证（必须执行）

### Step 5: 自动检测并撤销格式噪音

> ⚠️ **此步骤是防止格式噪音的最终兜底，必须执行！**
>
> 即使前面的步骤都正确执行，仍可能因边缘情况产生格式噪音（表格分隔符缩短、空行增删、Markdown 转义字符变化等）。
> 本步骤通过对比 git 中的原始版本与当前工作树版本，自动检测并撤销只有格式变化的文件。

```bash
# ═══ Step 5: 自动检测并撤销格式噪音 ═══

echo "═══ 检查 .claude/ 下是否有格式噪音 ═══"
git diff --name-only .claude/

FORMAT_NOISE_COUNT=0
REAL_CHANGE_COUNT=0

for f in $(git diff --name-only .claude/); do
  # git diff --ignore-all-space 忽略所有空白差异（空格、制表符、换行符数量）
  # 如果忽略空白后无差异，说明变更只是空白/格式噪音
  if git diff --ignore-all-space -- "$f" | grep -q '^[+-][^+-]'; then
    echo "  ✅ $f — 有真实内容变化，保留"
    REAL_CHANGE_COUNT=$((REAL_CHANGE_COUNT + 1))
  else
    echo "  🔄 $f — 仅格式变化，自动撤销"
    git checkout -- "$f"
    FORMAT_NOISE_COUNT=$((FORMAT_NOISE_COUNT + 1))
  fi
done

echo ""
echo "结果: 保留 $REAL_CHANGE_COUNT 个文件，撤销 $FORMAT_NOISE_COUNT 个格式噪音文件"

# 最终确认
echo ""
echo "═══ 最终变更列表 ═══"
git diff --stat .claude/
# 预期：只保留有真实内容变化的文件
```

> ⚠️ **判断逻辑说明**：
> - `git diff --ignore-all-space` 会忽略所有空白差异（空格、制表符、换行符数量）
> - 如果 `grep '^[+-][^+-]'` 无输出（没有以 `+` 或 `-` 开头且非 `---`/`+++` 的行），说明差异只是空白/换行/格式
> - 此步骤是**兜底机制**：如果前面的对比和复制逻辑正确，此步骤不应撤销任何文件
> - 如果此步骤撤销了文件，说明前面的步骤有缺陷，需要排查原因

### Step 6: 最终确认

```bash
cd {target_project}

echo "═══ 变更文件统计 ═══"
git diff --stat .claude/

echo ""
echo "═══ 忽略格式差异后的变更统计 ═══"
git diff --ignore-all-space --stat .claude/

echo ""
echo "═══ 变更文件列表 vs COPIED_FILES 对比 ═══"
git diff --name-only .claude/
# 预期：所有文件都在 $COPIED_FILES 中
```

**检查标准**：

- ✅ `git diff --stat` 结果应只有真正有内容变化的文件（通常 0-3 个文件）
- ✅ `git diff --stat` 和 `git diff --ignore-all-space --stat` 结果应一致
- ✅ `git diff --name-only` 输出的文件集合 ⊆ `$COPIED_FILES`
- ❌ 如果出现大量文件变更（>3 个），说明引入了格式噪音

---

## 注意事项

1. **不要批量覆盖**：不要使用 `cp -r` 或 `rsync` 批量复制整个目录，必须逐个文件对比
2. **保持换行符**：复制文件时保持目标项目原有的换行符格式
3. **保留用户修改**：如果目标文件有用户手动修改的内容（不在源文件中），需要询问用户是否覆盖
4. **新增文件**：如果源目录有新文件（目标目录不存在），直接复制

---

## 完成标志

- [ ] 所有 workflow/ 文件已用 bash diff 命令对比（不是视觉对比）
- [ ] 所有 templates/ 文件已用 bash diff 命令对比（不是视觉对比）
- [ ] 更新的文件使用 `cp` 命令复制（不是 Read+Write）
- [ ] sed 路径修正**只对 `$COPIED_FILES` 中的文件执行**（不用 `*.md` glob）
- [ ] commands 文件未触碰（静态存根，不需要同步）
- [ ] 同步报告已输出
- [ ] **Step 5 已执行**：`git diff --name-only .claude/` 中的所有文件都有真实内容变化（无格式噪音）
- [ ] **最终验证通过**：`git diff --stat` 和 `git diff --ignore-all-space --stat` 结果一致
- [ ] **范围验证通过**：`git diff --name-only` 输出的文件集合 ⊆ `$COPIED_FILES`（没有意外修改的文件）
