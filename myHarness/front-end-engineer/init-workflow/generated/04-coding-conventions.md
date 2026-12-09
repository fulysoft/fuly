# 04 - 编码约定

> 返回主入口: [CLAUDE.md](../CLAUDE.md)

---

## 组件代码模板

### 基础 UI 组件

```tsx
import { memo } from 'react';
import styles from './{ComponentName}.module.css';

interface {ComponentName}Props {
  /** 属性说明 */
  title: string;
  /** 可选属性说明 */
  size?: 'small' | 'medium' | 'large';
  /** 点击回调 */
  onClick?: () => void;
}

/**
 * {组件说明}
 */
export const {ComponentName} = memo(function {ComponentName}({
  title,
  size = 'medium',
  onClick,
}: {ComponentName}Props) {
  return (
    <div className={styles.container} onClick={onClick}>
      <span className={styles.title}>{title}</span>
    </div>
  );
});
```

### 业务组件

```tsx
import { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { userService } from '@/services/user';
import type { User } from '@/types/user';

interface {ComponentName}Props {
  userId: string;
  onAction?: (user: User) => void;
}

/**
 * {业务组件说明}
 */
export function {ComponentName}({ userId, onAction }: {ComponentName}Props) {
  // 数据获取
  const { data: user, isLoading } = useQuery({
    queryKey: ['user', userId],
    queryFn: () => userService.getById(userId),
  });

  // 本地状态
  const [isEditing, setIsEditing] = useState(false);

  // 事件处理
  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleSave = async (values: UserFormValues) => {
    await userService.update(userId, values);
    setIsEditing(false);
    onAction?.(values as User);
  };

  if (isLoading) return <Loading />;
  if (!user) return <Empty />;

  return (
    <div className={styles.container}>
      {/* 组件内容 */}
    </div>
  );
}
```

### 页面组件

```tsx
import { useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';
import { Header } from '@/components/business/Header';
import styles from './{PageName}.module.css';

/**
 * {页面说明}
 */
export default function {PageName}Page() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user, isLoading } = useAuth();

  // 权限检查
  useEffect(() => {
    if (!isLoading && !user) {
      navigate('/login');
    }
  }, [user, isLoading, navigate]);

  if (isLoading) {
    return <PageLoading />;
  }

  return (
    <div className={styles.page}>
      <Header title="{页面标题}" />
      <main className={styles.content}>
        {/* 页面内容 */}
      </main>
    </div>
  );
}
```

---

## Hook 代码模板

```tsx
import { useState, useCallback, useEffect } from 'react';

interface Use{HookName}Options {
  /** 选项说明 */
  initial?: string;
  /** 是否启用 */
  enabled?: boolean;
}

interface Use{HookName}Return {
  /** 返回值说明 */
  value: string;
  /** 方法说明 */
  setValue: (value: string) => void;
  /** 重置 */
  reset: () => void;
}

/**
 * {Hook 说明}
 *
 * @example
 * const { value, setValue } = use{HookName}({ initial: '' });
 */
export function use{HookName}(
  options: Use{HookName}Options = {}
): Use{HookName}Return {
  const { initial = '', enabled = true } = options;
  const [value, setValue] = useState(initial);

  const reset = useCallback(() => {
    setValue(initial);
  }, [initial]);

  // 副作用处理
  useEffect(() => {
    if (!enabled) return;
    // ...
  }, [enabled]);

  return { value, setValue, reset };
}
```

---

## Service 层模板

```typescript
import { request } from '@/utils/request';
import type { {EntityName}, {EntityName}ListParams, {EntityName}ListResponse } from '@/types/{entity}';

/**
 * {实体名称}相关 API
 */
export const {entity}Service = {
  /**
   * 获取列表
   */
  getList: (params: {EntityName}ListParams) =>
    request.get<{EntityName}ListResponse>('/{entity}s', { params }),

  /**
   * 获取详情
   */
  getById: (id: string) =>
    request.get<{EntityName}>(`/{entity}s/${id}`),

  /**
   * 创建
   */
  create: (data: Partial<{EntityName}>) =>
    request.post<{EntityName}>('/{entity}s', data),

  /**
   * 更新
   */
  update: (id: string, data: Partial<{EntityName}>) =>
    request.put<{EntityName}>(`/{entity}s/${id}`, data),

  /**
   * 删除
   */
  delete: (id: string) =>
    request.delete(`/{entity}s/${id}`),
};
```

---

## 类型定义模板

```typescript
/**
 * {实体名称}类型定义
 */

/** 列表查询参数 */
export interface {EntityName}ListParams {
  page?: number;
  pageSize?: number;
  keyword?: string;
  status?: string;
}

/** 列表响应 */
export interface {EntityName}ListResponse {
  list: {EntityName}[];
  total: number;
}

/** {实体名称}实体 */
export interface {EntityName} {
  id: string;
  /** 名称 */
  name: string;
  /** 状态 */
  status: '{EntityName}Status';
  /** 创建时间 */
  createdAt: string;
  /** 更新时间 */
  updatedAt: string;
}

/** 状态枚举 */
export type {EntityName}Status = 'active' | 'inactive' | 'pending';
```

---

## 硬性规则

### 必须做 ✅

| 规则 | 说明 |
|------|------|
| 组件使用函数式组件 | 不使用 Class 组件 |
| Props 定义使用 interface | 不用 type（便于扩展） |
| 导出组件使用命名导出 | `export const` 而非 `export default`（页面组件除外） |
| 异步操作处理 loading/error | 给用户反馈 |
| 类型导入使用 `import type` | 减少打包体积 |
| 组件文件导出前命名 | 便于 React DevTools 显示 |

### 禁止做 ❌

| 规则 | 说明 |
|------|------|
| 禁止在渲染中创建函数 | 使用 `useCallback` 或提取到外部 |
| 禁止直接修改 Props | Props 是只读的 |
| 禁止 useEffect 无依赖数组 | 会导致无限循环 |
| 禁止使用 `any` 类型 | 必须定义具体类型 |
| 禁止在组件内直接操作 DOM | 使用 ref |
| 禁止硬编码字符串 | 使用常量或国际化 |

---

## 新增页面/组件 Checklist

### 新增页面

- [ ] 在 `pages/` 创建页面组件
- [ ] 在路由配置中添加路由
- [ ] 创建对应的样式文件
- [ ] 添加页面标题和 SEO 信息
- [ ] 处理权限控制（如需要）
- [ ] 添加加载状态和错误处理

### 新增组件

- [ ] 确定组件层级（UI / Business）
- [ ] 定义 Props 接口（含注释）
- [ ] 创建对应的样式文件
- [ ] 导出组件（命名导出）
- [ ] 添加使用示例（JSDoc）
- [ ] 编写单元测试（如需要）

### 新增 Hook

- [ ] 文件命名 `use{Name}.ts`
- [ ] 定义 Options 接口
- [ ] 定义 Return 接口
- [ ] 添加 JSDoc 注释和使用示例
- [ ] 处理清理逻辑（useEffect return）
