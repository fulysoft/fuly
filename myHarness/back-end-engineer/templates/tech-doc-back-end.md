# 技术文档模板

> 使用说明: 基于 Gap 分析报告填写本模板。所有章节必填，缺失项标注 `{待确认}` 并在 Step 4 重点讨论。
>
> ⚠️ 数据访问层必须使用 MyBatis + XML，禁止使用 `LambdaQueryWrapper` 及直接调用基类内置方法。

---

## 基本信息

| 字段 | 内容 |
|------|------|
| 需求名称 | ____ |
| 作者 | {知识库作者} |
| 文档作者 | ____ |
| 编写时间 | YYYY-MM-DD |
| 关联需求 | ____ |
| 关联 Gap 分析 | ____ |
| 文档版本 | 按版本升级规则递增（首次 `v1.0`，后续递增） |
| 审核状态 | 未审核 / 第N轮审核中 / 已通过 \| 审核时间: YYYY-MM-DD |

---

## 1. 方案概述

### 1.1 一句话描述

> 用一句话概括技术方案的核心

____

### 1.2 架构图

> 描述整体架构，必要时使用 ASCII 图或贴图

```
[Client] → [Controller] → [Service] → [Mapper/XML] → [DB]
```

### 1.3 关键技术选型

| 选型点 | 选择方案 | 备选方案 | 选择理由 |
|--------|---------|---------|---------|
| ____ | ____ | ____ | ____ |

### 1-附. Gap → 方案决策映射表

> 📌 逐条回应 Gap 分析结果，确保技术方案覆盖所有 Gap 项（纳入或显式排除）。

| Gap 编号 | Gap 描述 | 纳入方案？ | 决策理由 |
|----------|---------|-----------|---------|
| G-01 | {从 gap-analysis 复制} | ✅ 纳入 / ❌ 排除 | {理由} |

---

## 2. 数据库变更

### 2.1 表结构变更

#### 新增表

```sql
CREATE TABLE `t_xxx` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `xxx` varchar(64) NOT NULL COMMENT 'xxx',
  `status` tinyint NOT NULL DEFAULT 0 COMMENT '状态：0-xxx, 1-xxx',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_xxx` (`xxx`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='xxx表';
```

#### 修改表

```sql
ALTER TABLE `t_xxx` ADD COLUMN `xxx` varchar(64) DEFAULT NULL COMMENT 'xxx';
```

### 2.2 Migration 文件

- 文件路径: `____`
- 执行命令: `____`

### 2.3 回滚 SQL

```sql
-- 回滚脚本
DROP TABLE IF EXISTS `t_xxx`;
```

### 2.4 数据迁移

> 如需历史数据转换，提供刷数脚本

```sql
-- 数据迁移脚本
UPDATE t_xxx SET xxx = ___ WHERE ___;
```

---

## 3. API 设计

### 3.1 API 清单

| # | 方法 | 路径 | Gateway 路由 | 说明 | 鉴权 |
|---|------|------|-------------|------|------|
| 1 | POST | `/api/v1/xxx` | {application-name} | ____ | 需要 / 不需要 |

### 3.2 API 详情

#### API #1: ____

**请求**

```
POST {application-name}/api/v1/xxx
Content-Type: application/json
Authorization: Bearer {token}
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `xxx` | string | 是 | ____ |

**请求示例**

```json
{
  "xxx": "value"
}
```

**响应**

| 字段 | 类型 | 说明 |
|------|------|------|
| `code` | int | 业务状态码 |
| `message` | string | 提示信息 |
| `data` | object | 业务数据 |

**响应示例**

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

**错误码**

| 错误码 | 说明 | 处理建议 |
|--------|------|---------|
| `10001` | ____ | ____ |

> ⚠️ 新增错误码前，必须先检查项目已有的错误码段分配（查阅 `.claude/project-info/` 中的相关文档或项目错误码注册表）。新分配的错误码段必须记录在本文档中，供后续需求参考。

> 📌 **第一轮审核点**：本章（API 设计）和「第 2 章 数据库变更」是第一轮审核的范围。审核通过后将首次上传知识库，前端工程师可并行开工。第 4~9 章可暂标 `{待补充}`，留待第二轮审核前补全。

---

## 4. 数据访问设计（MyBatis + XML）

> ⚠️ 本章节必须使用 MyBatis + XML 写法，禁止使用 `LambdaQueryWrapper` 及直接调用基类内置方法

### 4.1 Mapper 接口

```java
@Mapper
public interface XxxMapper {
    List<XxxDO> selectByCondition(@Param("condition") XxxQueryDTO condition);
    int insert(XxxDO record);
    int updateStatus(@Param("id") Long id, @Param("status") Integer status);
}
```

### 4.2 XML Mapper

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.mapper.XxxMapper">

    <resultMap id="BaseResultMap" type="com.example.entity.XxxDO">
        <id column="id" property="id"/>
        <result column="xxx" property="xxx"/>
        <result column="status" property="status"/>
        <result column="create_time" property="createTime"/>
    </resultMap>

    <sql id="Base_Column_List">
        id, xxx, status, create_time
    </sql>

    <select id="selectByCondition" resultMap="BaseResultMap">
        SELECT <include refid="Base_Column_List"/>
        FROM t_xxx
        <where>
            <if test="condition.xxx != null and condition.xxx != ''">
                AND xxx = #{condition.xxx}
            </if>
            <if test="condition.status != null">
                AND status = #{condition.status}
            </if>
        </where>
        ORDER BY create_time DESC
    </select>

    <insert id="insert" useGeneratedKeys="true" keyProperty="id">
        INSERT INTO t_xxx (xxx, status)
        VALUES (#{xxx}, #{status})
    </insert>

    <update id="updateStatus">
        UPDATE t_xxx
        SET status = #{status}
        WHERE id = #{id}
    </update>

</mapper>
```

---

## 5. 核心逻辑

### 5.1 业务流程

> 复杂业务流程用时序图或流程图表达

```
用户 → Controller → Service → Mapper → DB
                  ↓
              [校验逻辑]
                  ↓
            [业务处理]
                  ↓
            [返回结果]
```

### 5.2 状态机（如适用）

```
[初始] --事件A--> [处理中] --事件B--> [完成]
                    |
                    +--事件C--> [失败]
```

### 5.3 并发控制

> 幂等、分布式锁、事务边界等

- 幂等方案: ____
- 锁方案: ____
- 事务范围: ____

---

## 6. 依赖变更

### 6.1 新增依赖

| groupId | artifactId | version | 用途 | 替代方案评估 |
|---------|-----------|---------|------|-------------|
| ____ | ____ | ____ | ____ | ____ |

### 6.2 升级依赖

| 依赖 | 当前版本 | 目标版本 | 兼容性风险 |
|------|---------|---------|-----------|
| ____ | ____ | ____ | ____ |

---

## 7. 非功能考量

### 7.1 性能

- 缓存策略: ____
- 批处理: ____
- 异步化: ____

### 7.2 安全

- 敏感数据处理: ____
- 权限校验: ____
- 审计日志: ____

### 7.3 监控

- 关键指标: ____
- 告警规则: ____
- 日志规范: ____

---

## 8. 上线步骤

| 顺序 | 步骤 | 负责人 | 验证方法 |
|------|------|--------|---------|
| 1 | 执行数据库 migration | DBA / 运维 | ____ |
| 2 | 更新配置 | 运维 | ____ |
| 3 | 发布代码 | 后端工程师 | ____ |
| 4 | 验证功能 | 测试 / 产品 | ____ |

---

## 9. 回滚方案

### 9.1 代码回滚

```bash
git revert <commit-hash>
```

### 9.2 数据库回滚

```sql
-- 回滚脚本
____
```

### 9.3 配置回滚

____

---

## 10. 待确认项

- [ ] ____
- [ ] ____

---

## 11. 审核记录

> 📌 审核信息已合并至文档头部「审核状态」字段。技术文档分两轮审核：第一轮审 API 设计（首次上传），第二轮审后端实现（定稿上传）。每轮审核通过后更新头部审核状态。

### 最终确认

- [ ] 第一轮审核（API 设计）已通过，已上传知识库
- [ ] 所有必含章节已完整填写（无 `{待补充}`）
- [ ] 每个 Gap 都有对应的设计方案
- [ ] 数据访问设计符合 MyBatis + XML 强制规范
- [ ] 待确认项已集中列出
- [ ] 第二轮审核（完整文档）已通过，用户已明确确认"通过"

---

## 12. 上传记录

> 📌 上传成功后在此记录关键信息。遵循**单一版本原则**：每次上传会删除同类型旧版本文件。

| 轮次 | 知识库路径 | 版本 | 上传时间 | 上传状态 |
|------|-----------|------|---------|---------|
| 第一轮（API 设计） | {knowledge_path} | {version} | {datetime} | 成功 / 失败 |
| 第二轮（完整文档） | {knowledge_path} | {version} | {datetime} | 成功 / 失败 |

---

## 变更记录

| 版本 | 时间 | 作者 | 变更内容 |
|------|------|------|---------|
| {version} | YYYY-MM-DD | ____ | API 设计定稿（第一轮审核） |
| {version} | YYYY-MM-DD | ____ | 完整文档定稿（第二轮审核） |
