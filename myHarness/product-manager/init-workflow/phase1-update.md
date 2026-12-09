# Phase: 增量同步 workflow 和 templates

> 返回主控: [../master.md](../master.md)
> 适用命令: `/init-harness` 和 `/update-harness` 均执行本阶段

---

## 目标

将 fuly-harness 仓库中的 `workflow/` 和 `templates/` 同步到目标项目的 `.claude/workflow/` 和 `.claude/templates/`，**只更新有真实内容变化的文件**，避免因换行符差异导致的不必要变更。

---

## ⚠️ 禁止格式调整（最高优先级）

> **绝对禁止对目标项目的 `.claude/` 文件做任何格式调整！**
>
> 以下操作全部视为违规，会产生无意义的 git diff，浪费代码审查时间：
>
> - ❌ **重新对齐 Markdown 表格列**（如将 `| 原则           | 说明     |` 改为 `| 原则 | 说明 |`）
> - ❌ **拆分或合并引用块行**（如将一行 `>` 拆成多行，或合并多行为一行）
> - ❌ **删除或添加空行**（如删除列表项之间、标题后的空行）
> - ❌ **转换换行符**（如将 CRLF 改为 LF，或反之）
> - ❌ **重新格式化任何 Markdown 语法**（加粗、缩进、列表符号等）
>
> **唯一的合法变更是内容本身的增删改**，格式必须与目标项目现有文件完全一致。

---

## 同步规则（重要）

### 核心原则：只更新有真实内容变化的文件

在复制每个文件前，**必须使用 bash 命令对比源文件和目标文件的内容**：

1. **读取源文件**：从 fuly-harness 仓库读取 `{role}/workflow/{filename}` 或 `{role}/templates/{filename}`
2. **读取目标文件**：从目标项目读取 `.claude/workflow/{filename}` 或 `.claude/templates/{filename}`（如果存在）
3. **对比内容**：
   - 如果目标文件不存在 → 直接复制
   - 如果目标文件存在 → 对比内容（**忽略换行符差异**）
   - 如果内容相同（忽略换行符） → **跳过，不覆盖**
   - 如果内容不同（忽略换行符后仍有差异） → 覆盖为目标文件

### 对比方法（强制使用 bash 命令，含预处理）

> ⚠️ **必须执行 bash 命令进行对比，不允许通过 Read 工具读取文件后在脑中对比！**
>
> 原因：人类视觉对比会忽略格式差异（如表格对齐、空行），但 Claude 读取后重写时会按自己的格式偏好输出，导致大量格式噪音。

**对比前必须预处理**：消除格式差异（表格分隔符长度、Markdown 转义字符、路径差异），只检测真正的内容变化。

使用以下方式对比文件内容（**必须执行，不可跳过**）：

```bash
# 预处理对比函数：
# 1. 修复 KNOWLEDGE.md 路径差异（../../KNOWLEDGE.md → ../KNOWLEDGE.md）
# 2. 统一表格分隔符（将 4+ 个连续 - 统一为 ---）
# 3. 移除 Markdown 转义字符（\* → *, \_ → _）
# 4. 忽略所有空白差异
normalize_and_diff() {
  local src="$1" tgt="$2"
  diff --ignore-all-space --ignore-blank-lines \
    <(sed -e 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' \
        -e 's/-\{4,\}/---/g' \
        -e 's/[\\]//g' "$src") \
    <(sed -e 's/-\{4,\}/---/g' \
        -e 's/[\\]//g' "$tgt")
}

# 使用：
normalize_and_diff {source_file} {target_file}
```

**判断规则**：
- diff 返回空（无输出） → 内容相同（忽略格式差异），**绝对不覆盖**
- diff 有输出 → 有真实内容差异，**用 `cp` 命令复制**（见下方复制规则）

### 复制规则（强制使用 cp 命令）

> ⚠️ **必须使用 `cp` 命令复制文件，绝对禁止 Read 源文件后用 Write 工具写入目标！**
>
> 原因：Claude 读取 Markdown 后再写入时，会按自己的格式偏好重新排版（表格对齐、引用块换行、空行处理等），导致目标文件格式被改变。

```bash
# ✅ 正确方式：使用 cp 命令原样复制
cp {source_file} {target_file}

# ❌ 禁止方式：Read 源文件 → Write 到目标（会导致格式变化）
```

### 换行符处理（关键！Windows 项目必须使用 CRLF）

- **保持目标项目原有的换行符格式，这是最常见的格式噪音来源**
- Windows 项目（如使用 Git Bash、VS Code 默认配置的）通常使用 CRLF
- Linux/Mac 项目通常使用 LF
- **如果新文件的换行符与目标项目不一致，会导致 git diff 显示"每行都变了"**

```bash
# Step A: 检查目标项目现有文件的换行符格式（在复制前执行一次即可）
file .claude/workflow/step1-prd-draft-and-gap-analysis.md
# 输出包含 "CRLF" → 目标项目使用 CRLF
# 输出包含 "LF" (不含 "CRLF") → 目标项目使用 LF

# Step B: 如果用 cp 复制了文件，且目标项目使用 CRLF，转换新文件
# （fuly-harness 源文件使用 LF，复制到 CRLF 项目后需要转换）
# ⚠️ 必须先 strip CR 再 add CR，防止 CRCRLF
sed -i 's/\r$//' {target_file}   # 先清除已有 CR
sed -i 's/$/\r/' {target_file}   # 再添加 CR → CRLF

# Step C: 验证换行符是否正确
file {target_file}
# 确认输出与 Step A 一致
```

> ⚠️ **特别注意**：如果目标项目 `git status` 显示大量 "LF will be replaced by CRLF" 警告，说明换行符未正确处理，必须修复。

---

## 执行步骤

### Step 0: 同步 KNOWLEDGE.md

在同步 workflow/ 之前，确保 KNOWLEDGE.md 与 fuly-harness 仓库的最新版本一致。

```bash
# Step A: 检测目标项目的换行符格式（整个同步过程只需执行一次）
TARGET_EOL="LF"  # 默认值
if [ -f ".claude/KNOWLEDGE.md" ]; then
    if file .claude/KNOWLEDGE.md | grep -q "CRLF"; then
        TARGET_EOL="CRLF"
    fi
fi
echo "目标项目换行符格式: $TARGET_EOL"

# Step B: 初始化 COPIED_FILES 变量
COPIED_FILES=""

# Step C: 对比并同步 KNOWLEDGE.md
if [ ! -f ".claude/KNOWLEDGE.md" ]; then
    echo "+ KNOWLEDGE.md 不存在，复制"
    cp {FULY_HARNESS_ROOT}/KNOWLEDGE.md .claude/KNOWLEDGE.md
    COPIED_FILES=".claude/KNOWLEDGE.md"
    # CRLF 转换
    if [ "$TARGET_EOL" = "CRLF" ]; then
        sed -i 's/\r$//' .claude/KNOWLEDGE.md
        sed -i 's/$/\r/' .claude/KNOWLEDGE.md
    fi
elif diff --ignore-all-space --ignore-blank-lines \
    <(sed -e 's/-\{4,\}/---/g' -e 's/[\\]//g' {FULY_HARNESS_ROOT}/KNOWLEDGE.md) \
    <(sed -e 's/-\{4,\}/---/g' -e 's/[\\]//g' .claude/KNOWLEDGE.md) > /dev/null 2>&1; then
    echo "✓ KNOWLEDGE.md 内容相同（忽略格式差异），跳过"
else
    echo "✎ KNOWLEDGE.md 内容有真实变化，更新"
    cp {FULY_HARNESS_ROOT}/KNOWLEDGE.md .claude/KNOWLEDGE.md
    COPIED_FILES=".claude/KNOWLEDGE.md"
    # CRLF 转换
    if [ "$TARGET_EOL" = "CRLF" ]; then
        sed -i 's/\r$//' .claude/KNOWLEDGE.md
        sed -i 's/$/\r/' .claude/KNOWLEDGE.md
    fi
fi
```

> 该文件是 workflow 文件中 `[统一上传规则](../KNOWLEDGE.md#...)` 等链接的目标，必须存在于 `.claude/` 目录下。

### Step 1: 确定文件列表

列出需要同步的文件：

**workflow/ 目录**:
- step1-prd-draft-and-gap-analysis.md
- step2-prd-output.md

**templates/ 目录**:
- gap-analysis-product-manager.md
- prd-product-manager.md

### Step 2: 逐个文件对比并同步（必须使用 bash 命令）

对于每个文件，**必须按以下步骤执行 bash 命令**（不允许跳过 bash 命令直接用 Read/Write）：

**前置**：Step 0 已检测目标项目换行符格式，变量 `TARGET_EOL` 已设置（`CRLF` 或 `LF`）。

1. **检查目标文件是否存在**：
   ```bash
   ls .claude/workflow/{filename} 2>/dev/null
   ```
2. **如果不存在** → 直接用 `cp` 复制源文件到目标，记录到 `$COPIED_FILES`，然后如果 `TARGET_EOL=CRLF` 则执行 CRLF 转换
3. **如果存在** → **必须执行预处理对比命令**：
   ```bash
   # 预处理对比（消除格式差异，只检测真正的内容变化）
   # 必须执行此命令，不允许用 Read 工具读取后在脑中对比！
   if diff --ignore-all-space --ignore-blank-lines \
     <(sed -e 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' -e 's/-\{4,\}/---/g' -e 's/[\\]//g' {source}) \
     <(sed -e 's/-\{4,\}/---/g' -e 's/[\\]//g' {target}) > /dev/null 2>&1; then
       echo "✓ {filename} 内容相同（忽略格式差异），跳过"
   else
       echo "✎ {filename} 内容有真实变化，更新"
       # 使用 cp 原样复制（绝对禁止 Read 后 Write！）
       cp {source} {target}
       # 记录已复制的文件（供 Step 3 和验证使用）
       COPIED_FILES="$COPIED_FILES {target}"
       # ⚠️ 复制后立即转换 CRLF（如果目标项目使用 CRLF）
       if [ "$TARGET_EOL" = "CRLF" ]; then
           sed -i 's/\r$//' {target}   # 先清除已有 CR（防止 CRCRLF）
           sed -i 's/$/\r/' {target}   # 再添加 CR → CRLF
       fi
   fi
   ```

> ⚠️ **执行纪律**：每处理一个文件，必须在 Bash 工具中执行上述命令。不允许 Read 两个文件后自行判断是否相同。
>
> **重要**：记录所有被 `cp` 复制的文件路径到 `COPIED_FILES` 变量，Step 3 只对这些文件执行路径修复。
>
> **CRLF 处理**：每个文件复制后立即转换（`TARGET_EOL` 判断在 cp 之后执行），**不再使用全量 glob 统一转换**（那是之前反复产生噪音的根源）。

### Step 3: 修复已复制文件中的 KNOWLEDGE.md 引用路径

workflow 源文件中使用 `../../KNOWLEDGE.md`（在 fuly-harness 仓库内正确），但复制到目标项目 `.claude/workflow/` 后，相对路径需要调整为 `../KNOWLEDGE.md`。

> ⚠️ **只能对 Step 2 中实际被 `cp` 复制的文件执行 sed！绝对禁止对 `.claude/workflow/*.md` 全部文件运行 sed！**
>
> 原因：对未复制的文件运行 sed 虽然只改路径文本，但可能触发其他格式变化（如 sed 在不同系统上对换行符的处理不同），导致 git diff 产生不必要的变更。

```bash
# ✅ 正确方式：只对已复制的文件修复路径
for f in $COPIED_FILES; do
    # 只对 workflow 目录下的文件修复路径
    if [[ "$f" == *".claude/workflow/"* ]]; then
        sed -i 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' "$f"
    fi
done

# ❌ 禁止方式：对所有文件运行 sed
# sed -i 's|\.\./\.\./KNOWLEDGE\.md|../KNOWLEDGE.md|g' .claude/workflow/*.md
```

> ⚠️ **此步骤必须在 Step 2 完成后、Step 4 报告前执行。** `COPIED_FILES` 变量在 Step 2 中累积。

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

参考文档:
  ✓ KNOWLEDGE.md — 内容相同，跳过

workflow/:
  ✓ step1-prd-draft-and-gap-analysis.md — 内容相同，跳过
  ✎ step2-prd-output.md — 内容有变化，已更新

templates/:
  ✓ gap-analysis-product-manager.md — 内容相同，跳过

总计: {updated_count} 个文件更新，{skipped_count} 个文件跳过，{added_count} 个新文件

═══════════════════════════════════════════════════════
```

### Step 4.5: 向 CLAUDE.md 写入项目结构说明

在目标项目的 CLAUDE.md 中注入 `<!-- fuly-harness:project-structure -->` 块，为后续使用提供导航。

**写入内容**：

```markdown
<!-- fuly-harness:project-structure -->
## 产品经理 Harness 配置

本项目已配置产品经理 Harness，包含以下部分：

### 1. 工作流（`.claude/workflow/`）

日常 PRD 工作流程，所有项目统一标准：

| 阶段 | 文件 | 说明 |
|------|------|------|
| Step 1 | [PRD 初稿与 Gap 分析](.claude/workflow/step1-prd-draft-and-gap-analysis.md) | PRD 初稿输入与 Gap 分析（产出上传知识库） |
| Step 2 | [PRD 输出](.claude/workflow/step2-prd-output.md) | PRD 输出（产出上传知识库） |

### 2. 规范模板（`.claude/templates/`）

| 模板 | 用途 | 使用阶段 |
|------|------|---------|
| [gap-analysis-product-manager.md](.claude/templates/gap-analysis-product-manager.md) | PRD 初稿与 projects Gap 分析报告模板 | Step 1 |
| [prd-product-manager.md](.claude/templates/prd-product-manager.md) | PRD 输出模板 | Step 2 |
<!-- /fuly-harness:project-structure -->
```

**写入规则**：

1. **检查是否已有 `<!-- fuly-harness:project-structure -->` 块**：
   - 如果已有 → 替换其中的内容（保留标记）
   - 如果没有 → 追加到 CLAUDE.md 末尾
2. **保持 CLAUDE.md 其他内容不变**（特别是 workflow 触发块，由 phase5-cleanup.md 处理）
3. **⚠️ 使用 Edit 工具修改 CLAUDE.md**，禁止 Read+Write 整个文件（会产生格式噪音）

---

## 注意事项

1. **不要批量覆盖**：不要使用 `cp -r` 或 `rsync` 批量复制整个目录，必须逐个文件对比
2. **保持换行符**：复制文件后，必须检查并保持目标项目原有的换行符格式（CRLF 或 LF）
3. **保留用户修改**：如果目标文件有用户手动修改的内容（不在源文件中），需要询问用户是否覆盖
4. **新增文件**：如果源目录有新文件（目标目录不存在），直接 `cp` 复制
5. **禁止格式调整**：绝对不允许对目标文件做任何格式修改（表格对齐、引用块换行、空行增删等），格式必须与目标项目现有文件完全一致
6. **禁止 Read+Write 模式**：同步文件时必须使用 `cp` 命令，不允许 Read 源文件后用 Write 工具写入目标文件（Write 会重新格式化 Markdown）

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
# 预期：只有真正有内容变化的文件出现（通常 0-3 个文件）

echo ""
echo "═══ 忽略格式差异后的变更统计 ═══"
git diff --ignore-all-space --stat .claude/
# 预期：与上面的 git diff --stat 结果一致

echo ""
echo "═══ 变更文件列表 ═══"
git diff --name-only .claude/
# 预期：所有文件都在 $COPIED_FILES 中
```

> ⚠️ **最重要的验证**：`git diff --name-only` 输出的文件列表，必须全部在本次 `$COPIED_FILES` 中。
> 如果出现不在 `$COPIED_FILES` 中的文件，说明该文件被意外修改，必须立即 `git checkout` 撤销。

---

## 完成标志

- [ ] 所有 workflow/ 文件已用 bash diff 命令对比（不是视觉对比）
- [ ] 所有 templates/ 文件已用 bash diff 命令对比（不是视觉对比）
- [ ] 更新的文件使用 `cp` 命令复制（不是 Read+Write）
- [ ] CRLF 转换**只对 `$COPIED_FILES` 中的文件执行**（不碰被跳过的文件）
- [ ] sed 路径修正**只对 `$COPIED_FILES` 中的文件执行**（不用 `*.md` glob）
- [ ] commands 文件未触碰（静态存根，不需要同步）
- [ ] 同步报告已输出
- [ ] CLAUDE.md 已写入 `<!-- fuly-harness:project-structure -->` 块（使用 Edit 工具，非 Read+Write）
- [ ] **Step 5 已执行**：`git diff --name-only .claude/` 中的所有文件都有真实内容变化（无格式噪音）
- [ ] **最终验证通过**：`git diff --stat` 和 `git diff --ignore-all-space --stat` 结果一致
- [ ] **范围验证通过**：`git diff --name-only` 输出的文件集合 ⊆ `$COPIED_FILES`（没有意外修改的文件）
