import { createContentLoader } from 'vitepress'

export interface BlogPost {
  title: string
  url: string
  date: string
}

declare const data: BlogPost[]
export { data }

export default createContentLoader('blog/*.md', {
  includeSrc: true,
  transform(raw): BlogPost[] {
    return raw
      .filter((page) => page.url !== '/blog/' && page.url !== '/blog/index')
      .map((page) => {
        const titleMatch = page.src?.match(/^#\s+(.+)$/m)
        const rawDate = page.frontmatter?.date
        const date = rawDate instanceof Date
          ? rawDate.toISOString().slice(0, 10)
          : typeof rawDate === 'string'
            ? rawDate.slice(0, 10)
            : ''
        return {
          title: titleMatch ? titleMatch[1].trim() : page.url.replace(/^\/blog\//, ''),
          url: page.url,
          date
        }
      })
      .sort((a, b) => b.date.localeCompare(a.date) || a.title.localeCompare(b.title, 'zh-CN'))
  }
})
