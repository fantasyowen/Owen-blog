---
outline: false
---

<script setup>
import { computed } from 'vue'
import { data as posts } from './posts.data.mts'

const grouped = computed(() => {
  const map = new Map()
  for (const post of posts) {
    const year = post.date ? post.date.slice(0, 4) : '未标注年份'
    if (!map.has(year)) map.set(year, [])
    map.get(year).push(post)
  }
  return Array.from(map.entries())
})
</script>

# 博客文章

这里按时间记录随笔、技术文章与项目复盘。

<div v-for="[year, list] in grouped" :key="year">
  <h2>{{ year === '未标注年份' ? year : `${year} 年` }}</h2>
  <ul>
    <li v-for="post in list" :key="post.url">
      <strong v-if="post.date">{{ post.date }}</strong>
      <span v-if="post.date"> · </span>
      <a :href="post.url">{{ post.title }}</a>
    </li>
  </ul>
</div>
