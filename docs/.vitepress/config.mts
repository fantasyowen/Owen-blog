import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig, type DefaultTheme } from 'vitepress'

const docsDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')

const folderLabels: Record<string, string> = {
  'getting-started': '建站与写作'
}

function getMarkdownTitle(filePath: string, fallback: string): string {
  const content = fs.readFileSync(filePath, 'utf-8')
  const match = content.match(/^#\s+(.+)$/m)
  return match ? match[1].trim() : fallback
}

function getMarkdownDate(filePath: string): string {
  const content = fs.readFileSync(filePath, 'utf-8')
  const frontmatter = content.match(/^---\n([\s\S]*?)\n---/)
  if (!frontmatter) return ''
  const dateMatch = frontmatter[1].match(/^date:\s*['"]?(\d{4}-\d{2}-\d{2})['"]?/m)
  return dateMatch ? dateMatch[1] : ''
}

function buildBlogSidebar(): DefaultTheme.SidebarItem[] {
  const blogDir = path.join(docsDir, 'blog')
  const items: Array<{ text: string; link: string; date: string }> = []

  if (fs.existsSync(blogDir)) {
    for (const entry of fs.readdirSync(blogDir, { withFileTypes: true })) {
      if (!entry.isFile() || !entry.name.endsWith('.md') || entry.name === 'index.md') continue
      const slug = entry.name.slice(0, -3)
      const fullPath = path.join(blogDir, entry.name)
      items.push({
        text: getMarkdownTitle(fullPath, slug),
        link: `/blog/${slug}`,
        date: getMarkdownDate(fullPath)
      })
    }
  }

  items.sort((a, b) => b.date.localeCompare(a.date) || a.text.localeCompare(b.text, 'zh-CN'))

  return [
    {
      text: '博客文章',
      items: [
        { text: '文章目录', link: '/blog/' },
        ...items.map(({ text, link }) => ({ text, link }))
      ]
    }
  ]
}

function buildNotesSidebar(): DefaultTheme.SidebarItem[] {
  const notesDir = path.join(docsDir, 'notes')
  const groups: DefaultTheme.SidebarItem[] = [
    {
      text: '知识库总览',
      items: [{ text: '索引', link: '/notes/' }]
    }
  ]

  if (!fs.existsSync(notesDir)) return groups

  const rootItems: DefaultTheme.SidebarItem[] = []
  const entries = fs.readdirSync(notesDir, { withFileTypes: true })
    .sort((a, b) => a.name.localeCompare(b.name, 'zh-CN'))

  for (const entry of entries) {
    if (entry.name.startsWith('.') || entry.name === 'assets' || entry.name === 'images') continue
    const fullPath = path.join(notesDir, entry.name)

    if (entry.isFile() && entry.name.endsWith('.md') && entry.name !== 'index.md') {
      const slug = entry.name.slice(0, -3)
      rootItems.push({
        text: getMarkdownTitle(fullPath, slug),
        link: `/notes/${slug}`
      })
    } else if (entry.isDirectory()) {
      const subItems: DefaultTheme.SidebarItem[] = []
      const subFiles = fs.readdirSync(fullPath, { withFileTypes: true })
        .filter((f) => f.isFile() && f.name.endsWith('.md'))
        .sort((a, b) => a.name.localeCompare(b.name, 'zh-CN'))

      for (const f of subFiles) {
        const subSlug = f.name.slice(0, -3)
        const subFullPath = path.join(fullPath, f.name)
        const link = subSlug === 'index' ? `/notes/${entry.name}/` : `/notes/${entry.name}/${subSlug}`
        subItems.push({
          text: getMarkdownTitle(subFullPath, subSlug === 'index' ? entry.name : subSlug),
          link
        })
      }

      if (subItems.length > 0) {
        groups.push({
          text: folderLabels[entry.name] ?? entry.name,
          collapsed: false,
          items: subItems
        })
      }
    }
  }

  if (rootItems.length > 0) {
    groups.push({
      text: '未分类笔记',
      collapsed: false,
      items: rootItems
    })
  }

  return groups
}

export default defineConfig({
  lang: 'zh-CN',
  title: 'Owen的Blog',
  description: '个人博客与知识库 — 记录思考、技术与生活',
  cleanUrls: true,
  lastUpdated: true,

  head: [
    ['meta', { name: 'author', content: 'Owen' }],
    ['meta', { property: 'og:title', content: 'Owen的Blog' }],
    ['meta', { property: 'og:description', content: '个人博客与知识库 — owenwang.cv' }]
  ],

  themeConfig: {
    siteTitle: 'Owen的Blog',

    nav: [
      { text: '首页', link: '/' },
      { text: '博客', link: '/blog/', activeMatch: '^/blog/' },
      { text: '知识库', link: '/notes/', activeMatch: '^/notes/' },
      { text: '关于', link: '/about' }
    ],

    sidebar: {
      '/blog/': buildBlogSidebar(),
      '/notes/': buildNotesSidebar()
    },

    search: {
      provider: 'local',
      options: {
        translations: {
          button: {
            buttonText: '搜索文档',
            buttonAriaLabel: '搜索文档'
          },
          modal: {
            noResultsText: '无法找到相关结果',
            resetButtonTitle: '清除查询条件',
            footer: {
              selectText: '选择',
              navigateText: '切换',
              closeText: '关闭'
            }
          }
        }
      }
    },

    outline: {
      level: [2, 3],
      label: '页面导航'
    },

    docFooter: {
      prev: '上一篇',
      next: '下一篇'
    },

    lastUpdated: {
      text: '最后更新于',
      formatOptions: {
        dateStyle: 'short',
        timeStyle: 'short'
      }
    },

    returnToTopLabel: '回到顶部',
    sidebarMenuLabel: '菜单',
    darkModeSwitchLabel: '主题',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式',

    footer: {
      message: '基于 VitePress 构建 · 托管于 Cloudflare Pages',
      copyright: 'Copyright © 2026 Owen · owenwang.cv'
    }
  }
})
