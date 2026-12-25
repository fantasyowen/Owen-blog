import { defineConfig } from 'vitepress'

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
      '/blog/': [
        {
          text: '博客文章',
          items: [
            { text: '文章目录', link: '/blog/' },
            { text: '你好，世界！我的博客上线了', link: '/blog/hello-world' }
          ]
        }
      ],
      '/notes/': [
        {
          text: '知识库总览',
          items: [
            { text: '索引', link: '/notes/' }
          ]
        },
        {
          text: '建站与写作',
          collapsed: false,
          items: [
            { text: 'Markdown 写作速查', link: '/notes/getting-started/markdown-guide' }
          ]
        }
      ]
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
