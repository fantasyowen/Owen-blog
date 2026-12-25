# Markdown 写作速查

VitePress 内置了增强的 Markdown 语法，非常适合用来写技术笔记和知识库。

## 提示框容器

::: tip 提示
这是一个普通提示框，适合写小技巧或补充说明。
:::

::: warning 注意
这是一个警告框，适合提醒容易踩坑的地方。
:::

::: danger 危险
这是一个重要警示框，用于不可逆操作等场景。
:::

## 代码块高亮

```ts
function greet(name: string): string {
  return `你好，${name}！欢迎来到 Owen的Blog`
}

console.log(greet('Owen'))
```

## 表格示例

| 目录 | 用途 | 示例路径 |
| --- | --- | --- |
| `docs/blog/` | 博客文章 / 随笔 | `docs/blog/hello-world.md` |
| `docs/notes/` | 体系化知识库 | `docs/notes/getting-started/markdown-guide.md` |
| `docs/.vitepress/` | 站点配置 | `docs/.vitepress/config.mts` |
